# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""A second reader: one model call that sees the records and the draft only.

serve.py imports this only when REVIEWER is on. The reader has none of the
run's conversation, so it does not inherit its conclusions. Desk builds the
request from the indexed task files and the finished deliverables, and checks
that what the reader quotes is really in a record.
"""

import asyncio
import io
import json
import math
import os
import re
import tempfile
import zipfile

import docwork
import looker

RECORD_CHARS = 150_000  # of the task files, best ones first
FILE_CHARS = 14_000  # of one task file
DRAFT_CHARS = 60_000
TASK_CHARS = 30_000
MESSAGE_CHARS = 8000  # of the draft's closing message
MAX_FINDINGS = 6
MIN_SEC, MAX_SEC = 90, 400  # time the call needs, and may take
MAX_OUTPUT = int(os.environ.get("REVIEW_OUTPUT", "24000"))  # thinking included
EFFORTS = (os.environ.get("REVIEW_EFFORT", "medium"), "low")  # first and second try
SCOPE = re.compile(r"out(?:side)?(?: of)?(?: the)? (?:its |this |memo'?s? )?scope"
                   r"|\bexclud|separate(?:ly)? (?:under )?review|not for this"
                   r"|boundar|someone else's|other (?:group|department)", re.I)
NAMES = re.compile(r"[A-Z][\w&'-]{2,}|\w*\d[\w.\-/]*\w")

SYSTEM = (
    "You are the senior engineer who checks work before it is signed. Someone"
    " else did this task. You see the task, the records it rests on and the"
    " draft, not how it was made. Assume the draft reads well and still misses"
    " something that changes its answer; find that.\n"
    "Work through these on the records themselves, not on the draft's account"
    " of them:\n"
    "1. Dependence. For whatever is approved, sized, built or put in service,"
    " go through its states in order: before, at the first start, in normal"
    " use, when a supply or a part is lost. In each state, trace what every"
    " needed item (power, signal, water, access, support, approval) comes from"
    " and whether that source is there in that state.\n"
    "2. What is absent. Compare like items in the schedules, drawings and"
    " lists. What is given for the others and not for one of them? A record"
    " that is silent is not a record that is satisfied.\n"
    "3. Demand against capacity. Recompute the governing case from the records:"
    " largest demand, least capacity, units. Documents that agree with each"
    " other do not show that the thing works.\n"
    "4. The answer. Is every question of the task answered, once and plainly,"
    " and in line with the records? Does a condition or a hedge avoid the"
    " question? Does the draft decide something the task leaves to others?\n"
    "5. Support. Which statement of fact in the draft is in no record?\n"
    "A draft that names an obstacle or a failure is wrong only if a record shows"
    " that the obstacle is not there. That everything else is in order, or that"
    " the matter lies near something the task leaves to others, does not remove"
    " it: a fact in the records counts whoever looks after the equipment.\n"
    "Report only what would change a conclusion, a value or a required action,"
    " the most serious first, at most " + str(MAX_FINDINGS) + ". Style, layout"
    " and more detail are not findings. If a point is only possible, say so."
    " Write each one exactly like this:\n"
    "FINDING: what is wrong or missing, in one or two sentences\n"
    "RECORD: file name | \"words copied exactly from that file\", the ones that"
    " prove the point; for something absent, the entry where it should stand\n"
    "WHY: the steps from the record to the finding, with the numbers\n"
    "CHANGE: what the deliverable must say or do instead\n"
    "BASIS: record, if the quoted fact shows it; scope, if it rests on what the"
    " task includes or leaves out\n"
    "REVERSES: yes or no, whether the draft's main answer would become the"
    " opposite\n"
    "You have no tools: do not call any. Think briefly and write only the"
    " findings, none of your working. If nothing would change, reply only:"
    " NO FINDINGS")

INTRO = (
    "A second engineer who saw only the task, the records and your draft wrote"
    " the points below. They can be wrong. Open the record named in each, work"
    " it through yourself, and then either correct the deliverable or, in your"
    " summary, say in one sentence why the record does not support the point."
    " Do not add a caveat in place of a decision.\n")

TURNS = (
    "\n(This would reverse your main answer. Set the records for and against"
    " side by side first. Change the answer only if the quoted fact forces it;"
    " if your own reason still stands in the records, keep it.)")


def flat(text):
  """Letters and digits only, to compare a quote with a record."""
  return re.sub(r"[\W_]+", "", text).lower()


def names_in(text):
  """The words of a task that tell its records apart: names, numbers, codes."""
  return {w.lower() for w in NAMES.findall(text) if len(w) > 2}


def choose(files, task, opened, room=RECORD_CHARS):
  """The records to show, best first: [(path, text)].

  Args:
    files: {path: [(place, text)]} of the task files.
    task: The task text.
    opened: Text with the names of the files the run opened or cites.
    room: Characters to fill.
  """
  words = names_in(task)
  low = {p: (os.path.basename(p) + "\n" + "\n".join(t for _, t in c)).lower()
         for p, c in files.items()}
  weight = {}
  for w in words:
    n = sum(w in t for t in low.values())
    if n:
      weight[w] = math.log((len(low) + 1) / n)
  # A task also points to records in plain words, "the master drainage study";
  # those are looked for in paths only, where few files share them.
  plain = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", task)}
  parts = {p: set(re.findall(r"[a-z]{4,}", p.lower())) for p in files}
  common = {w: sum(w in x for x in parts.values()) for w in plain}
  score = {}
  for p, text in low.items():
    name = os.path.basename(p).lower()
    score[p] = sum(v * (3 if w in name else 1) for w, v in weight.items()
                   if w in text)
    score[p] += sum(4 * math.log((len(files) + 1) / common[w])
                    for w in plain & parts[p])
    if os.path.basename(p) in opened:
      score[p] *= 1.5
    if re.search(r"supersed|cancel", p, re.I):
      score[p] *= 0.3
  out = []
  for p in sorted(files, key=lambda p: (-score[p], p)):
    if not files[p]:
      continue
    text = excerpt(files[p], weight, min(FILE_CHARS, room))
    if len(text) < 200 <= sum(len(t) for _, t in files[p]):
      break  # no room left
    out.append((p, text))
    room -= len(text)
    if room < 200:
      break
  return out


def excerpt(chunks, weight, room):
  """The whole file, or its start and the passages with the most known names."""
  whole = [f"[{loc}] {t}" for loc, t in chunks]
  if sum(map(len, whole)) <= room:
    return "\n".join(whole)
  rank = lambda n: -sum(v for w, v in weight.items() if w in whole[n].lower())
  kept, left = set(), room - 40
  for n in [0] + sorted(range(1, len(whole)), key=rank):
    if len(whole[n]) <= left:
      kept.add(n)
      left -= len(whole[n]) + 1
  return "\n".join(whole[n] for n in sorted(kept)) + "\n[parts left out]"


def middle_out(text, room):
  if len(text) <= room:
    return text
  return text[:room * 2 // 3] + "\n[... cut]\n" + text[-room // 3:]


async def read_made(session, paths):
  """{name: [(place, text)]} of finished files, looking inside zip files."""
  worker, out = looker.Worker(), {}
  with tempfile.TemporaryDirectory(prefix="made_") as d:
    here, text = os.path.join(d, "file"), os.path.join(d, "text")

    async def take(name):
      await worker.ask(60, op="extract", path=here, name=name, out=text)
      with open(text, encoding="utf-8") as f:
        out[name] = json.load(f)

    try:
      for p in paths:
        ext = os.path.splitext(p)[1].lower()
        try:
          if ext in docwork.INDEXABLE:
            await looker.fetch(session, p, here)
            await take(p)
          elif ext == ".zip":
            await looker.fetch(session, p, here)
            with open(here, "rb") as f:
              z = zipfile.ZipFile(io.BytesIO(f.read()))
            for i in z.infolist()[:60]:
              if (os.path.splitext(i.filename)[1].lower() in docwork.INDEXABLE
                  and i.file_size < 20_000_000):
                with open(here, "wb") as f:
                  f.write(z.read(i))
                await take(f"{os.path.basename(p)} > {i.filename}")
        except Exception as exc:  # pylint: disable=broad-except
          if type(exc).__name__ == "Cancelled":
            raise
          continue  # STOP_GUARD and FORMATS deal with files that do not open
    finally:
      await worker.close()
  return out


class Desk:
  """The second reader's one look at a session."""

  def __init__(self, session, library):
    self.session, self.library = session, library
    self.done = False
    self.records = ""

  async def request(self, made, message, opened):
    """The messages for the reader, or None when there is nothing to read."""
    files = await self.library.files()
    draft = await read_made(self.session, made)
    # what the run wrote is not a record, also where it replaced a task file
    records = choose({p: c for p, c in files.items() if p not in made},
                     self.session.instruction, "\n".join(
                         [opened, message] + [t for c in draft.values() for _, t in c]))
    if not draft or not records:
      return None
    self.records = flat("\n".join(t for _, t in records))
    share = DRAFT_CHARS // len(draft)
    short = sum(max(0, share - sum(len(t) for _, t in c)) for c in draft.values())
    share += short // len(draft)
    left_out = len(files) - len(records)
    body = [
        "# TASK\n" + middle_out(self.session.instruction, TASK_CHARS),
        "# RECORDS\n" + "\n\n".join(f"## {p}\n{t}" for p, t in records)
        + (f"\n\n({left_out} less related file(s) are not shown.)"
           if left_out > 0 else ""),
        "# DRAFT\n" + "\n\n".join(
            f"## {n}\n" + middle_out("\n".join(t for _, t in c), share)
            for n, c in draft.items()),
        "# CLOSING MESSAGE OF THE DRAFT\n" + middle_out(message, MESSAGE_CHARS)]
    text = "\n\n".join(body)
    await self.session.log(f"reviewer: {len(records)} of {len(files)} records,"
                           f" {len(draft)} draft file(s), {len(text)} characters")
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": text}]

  def points(self, reply, complete):
    """Splits a reply into the findings to pass on and those to drop.

    Args:
      reply: The reader's text.
      complete: False when it was cut off, so its last finding may be too.

    Returns:
      ([(finding, whether it reverses the draft's answer)], [why one was left
      out])
    """
    parts = re.split(r"(?m)^\W*FINDING\W*:?\W*(?=\w)", reply or "")[1:]
    good, dropped = [], []
    for n, part in enumerate(parts, 1):
      text = part.strip()
      what = re.split(r"(?m)^\W*(?:RECORD|WHY)\b", text)[0].strip()
      record = field(text, "RECORD")
      why = field(text, "WHY")
      cut = not complete and n == len(parts) and not field(text, "CHANGE")
      if cut and len(why) < 200:
        dropped.append(f"{n}: cut off")
        continue
      quotes = re.findall(r"[\"“]([^\"”]{12,})[\"”]", record)
      if not any(self.quoted(q) for q in quotes):
        dropped.append(f"{n}: its quote is not in the records")
        continue
      turns = not re.match(r"\W*no\b", field(text, "REVERSES"), re.I)
      if turns and (re.match(r"\W*scope", field(text, "BASIS"), re.I)
                    or SCOPE.search(what)):
        dropped.append(f"{n}: reverses the answer on scope alone")
        continue
      text = re.sub(r"(?m)^\W*(?:BASIS|REVERSES)\W*:.*\n?", "", text).strip()
      good.append((text[:2500] + ("\n[cut off here]" if cut else ""), turns))
    return good[:MAX_FINDINGS], dropped

  def quoted(self, quote):
    """Whether every part of a quote stands in the records as written."""
    bits = [flat(b) for b in re.split(r"\.{3,}|…", quote)]
    bits = [b for b in bits if len(b) >= 8]
    return bool(bits) and all(b in self.records for b in bits)

  def report(self, good):
    """The message for the model."""
    if not good:
      return ""
    return INTRO + "\n\n".join(
        f"{n}. {text}" + (TURNS if turns else "")
        for n, (text, turns) in enumerate(good, 1))

  async def consult(self, ask, create, model, clock, afford, spent, tries=2):
    """Asks the reader; an answer that did not arrive is never taken for a pass.

    Args:
      ask: The messages from request().
      create: The endpoint's chat completion call.
      model: The model's name.
      clock: Returns the seconds a call may take now.
      afford: Returns whether the token budget has room for one more call.
      spent: Called with the usage of each call, or None when it is unknown.
      tries: Calls at most. The second thinks less, to leave room to answer.

    Returns:
      The message for the model; empty when there is nothing to pass on.
    """
    log = self.session.log
    for effort in EFFORTS[:tries]:
      seconds = min(clock(), MAX_SEC)
      if seconds < MIN_SEC:
        await log(f"reviewer: {seconds:.0f} s left, no call")
        break
      if not afford():
        await log("reviewer: too few tokens left, no call")
        break
      usage = None
      try:
        got = await asyncio.wait_for(create(
            model=model, messages=ask, reasoning_effort=effort,
            max_completion_tokens=MAX_OUTPUT), seconds)
        usage = got.usage
      finally:
        await spent(usage)  # a call that failed may be charged all the same
      reply = got.choices[0].message.content or ""
      end = got.choices[0].finish_reason
      good, dropped = self.points(reply, end == "stop")
      await log(f"reviewer ({effort}, ended by {end}): {len(good)} point(s),"
                f" left out {dropped}: {reply[:3000]}")
      if good:
        return self.report(good)
      if end == "stop" and (dropped or re.search(r"\bNO FINDINGS\b", reply)):
        await log("reviewer: read the draft, nothing to pass on")
        return ""
    await log("reviewer: NO ANSWER, the draft was not reviewed")
    return ""


def field(text, name):
  """One labelled part of a finding."""
  m = re.search(rf"(?ms)^\W*{name}\W*:(.*?)(?=^\W*(?:RECORD|WHY|CHANGE|BASIS"
                r"|REVERSES)\W*:|\Z)", text)
  return m.group(1).strip() if m else ""
