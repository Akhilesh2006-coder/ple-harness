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
"""Does a scored list of requirements cover the documents that govern?

serve.py imports this only when REGISTER is on, and uses it only when the task
asks for such a list as a file. No model call: the clauses of the task's own
documents are compared with the rows of the list by document and clause.
"""

import base64
import bisect
import csv
import hashlib
import importlib
import io
import os
import re
import time
import zipfile

ASKED = re.compile(
    r"[\w./<>{}-]*(?:register|compliance_?matrix|criteria_?log"
    r"|requirements?_?(?:log|matrix|list))[\w<>{}-]*\.(?:xlsx|csv)\b", re.I)
BIG = 80_000  # characters; a longer document is a general standard
LISTED = 110  # clauses named in the message; the rest are in FULL
KEEP_BYTES = 600_000  # a larger package does not fit in the log that is kept
FULL = "/tmp/uncovered_requirements.txt"
EARLIER = "/tmp/earlier_rows.txt"
SHOWN = 40  # earlier rows of each kind in the message; the rest in EARLIER
SPARE_SEC = 60  # less time than this is not enough to put rows back
ASIDE = re.compile(r"licen[cs]e|readme|^task\.md$|template", re.I)
OLD = re.compile(r"supersed(?!es|ing)|cancell?ed|withdrawn|obsolete", re.I)
HEAD = re.compile(
    r"^\W*(?:((?i:section|clause|article|sec|table|para(?:graph)?))\.?\s*)?"
    r"((?:[A-Z]{1,2}-?)?[1-9]\d?(?:[.\-]\d{1,2}){0,4}(?:\.?[A-Z])?)([.):]?)\s+"
    r"(?=[A-Z(])")
BARE = re.compile(r"^\W*(?:(section|clause|article)\s+)?([1-9]\d?(?:\.\d{1,2}){1,4})([.):]?)\s*$", re.I)
MUST = re.compile(
    r"\b(shall|must|not (?:to )?exceed|at (?:least|most)|(?:no|not) (?:less|more"
    r"|fewer|greater) than|minimum|maximum|required|limited to|prohibited"
    r"|governs?)\b", re.I)
NUMBER = re.compile(r"(?<![\w.\-])(?:[A-Z]{1,2}-?)?\d{1,3}(?:[.\-]\d{1,3})*(?:\.?[A-Z])?(?![\w])")
FILLER = re.compile(r"\b(part|rev(ision)?|section|excerpt|the)\b", re.I)

TEXT = (
    "The task scores a list of requirements ({name}), and yours has {rows}"
    " row(s). These come from comparing it with the text of the task's"
    " documents; the harness cannot judge which clauses apply. Keep the rows you"
    " have: load the file and add to it, do not write the list anew from the"
    " clauses below. Change or remove a row only if it is wrong. Go through them:"
    " add a row for each one your work had to meet or took a value, a method or"
    " a definition from, with the exact document,"
    " clause and value, and make sure the work does meet it. Leave out what"
    " does not apply, keep within any row limit the task sets, and never cite a"
    " superseded document as governing: a wrong row costs more than a missing"
    " one. The line shown is one sentence of the clause: read the clause in the"
    " document before you cite a value from it. A clause that sets several"
    " separate requirements can have a row for each. Afterwards write the file again where the task wants it.\n")

GONE = (
    "{name} had {had} rows before that comparison and now has {rows}. Some"
    " earlier rows are no longer there (all of these in {file}). If you left one"
    " out on purpose, because it is wrong or does not apply, leave it out. Put"
    " the others back next to the rows you have now, without removing any,"
    " within any row limit the task sets, and write the file again where the"
    " task wants it.\n")
LOST = "Without a counterpart by document and clause:"
MERGED = ("Merged into a row that several earlier rows share; separate again those"
          " that set a requirement of their own:")


def wanted(task):
  """Base name of the requirement list the task asks for, or None."""
  if not re.search(r"\bclause", task, re.I):
    return None
  names = [os.path.basename(m.group(0)) for m in ASKED.finditer(task)
           if "template" not in m.group(0).lower()]
  # one that says what it lists comes before a plain register
  names.sort(key=lambda n: not re.search(r"constraint|require|complian|criteria",
                                         n, re.I))
  return names[0] if names else None


class Row(str):
  """A row as text, with its document and clause cells where these are known."""
  document = clause = value = ""


def rows_of(name, data):
  """The rows of one list, each a `Row`."""
  if name.lower().endswith(".csv"):
    lines = data.decode("utf-8-sig", "replace").splitlines()
    # line by line, so that a stray quote cannot swallow the rows after it
    sheets = [[(x, next(csv.reader([x]), [])) for x in lines if x.strip(", ")]]
  else:
    book = importlib.import_module("openpyxl").load_workbook(
        io.BytesIO(data), read_only=True, data_only=True)
    sheets = []
    for sheet in book:
      table = [["" if v is None else re.sub(r"\s+", " ", str(v)) for v in row]
               for row in sheet.iter_rows(values_only=True)]
      got = [(" | ".join(v for v in row if v), row) for row in table]
      sheets.append([x for x in got if x[0].count("|") > 1])
  out = []
  for got in sheets:
    head = got[0][1] if got else []
    clause = column(head, "clause", "section|article|paragraph")
    document = column(head, "document", "source", "standard|code")
    value = column(head, "^value", "limit")
    for text, cells in got[1:]:
      row = Row(text)
      if None not in (clause, document) and clause != document and max(
          clause, document) < len(cells):
        row.document, row.clause = cells[document], cells[clause]
        if value is not None and value < len(cells):
          row.value = cells[value]
      out.append(row)
  return out


def column(head, *words):
  """Place of the first heading with one of `words`, tried in order."""
  for word in words:
    for n, cell in enumerate(head):
      if re.search(word, cell, re.I):
        return n
  return None


async def find_rows(session, name, made):
  """Rows of the list called `name` among the finished files, or None."""
  base = re.escape(name)
  base = re.sub(r"<[^>]*>|\\\{.*?\\\}", ".*", base)
  same = re.compile(base + "$", re.I)
  for p in made:
    if same.search(p) or p.lower().endswith(".zip"):
      data = await session.read_file(p)
      if not p.lower().endswith(".zip"):
        return rows_of(p, data)
      with zipfile.ZipFile(io.BytesIO(data)) as z:
        for i in z.infolist():
          if same.search(i.filename):
            return rows_of(i.filename, z.read(i))
  return None


def norm(text):
  return re.sub(r"[\W_]+", "", FILLER.sub("", text.replace("_", " "))).upper()


def codes(path):
  """Forms in which a row may name this document, from its file name."""
  words = [w for w in re.split(r"[_\s]+", os.path.splitext(
      os.path.basename(path))[0]) if w and not FILLER.fullmatch(w)]
  out = set()
  for size in (1, 2, 3):
    for n in range(len(words) - size + 1):
      piece = words[n:n + size]
      code = norm(" ".join(piece))
      if (re.search(r"\d", code) and len(code) >= 4
          and not re.fullmatch(r"(19|20)\d\d", code)
          and not re.fullmatch(r"\D*(19|20)\d\d", code)):
        out.add(code)
  return out


def headings(lines):
  """[(line, clause, key)] of the lines that open a numbered clause.

  Values and table cells also open lines with a number, so only the longest
  series that runs upwards counts; of two (contents and body) the later one.
  """
  found = []
  for n, line in enumerate(lines):
    m = HEAD.match(line)
    if not m and BARE.match(line) and n + 1 < len(lines) and re.match(
        r"\s*[A-Z(]", lines[n + 1]):
      m = BARE.match(line)  # the number stands on a line of its own
    if not m:
      continue
    word, number, mark = m.group(1), m.group(2).rstrip("."), m.group(3)
    if not (word or mark or re.search(r"[.\-]\d", number) or len(line) < 70):
      continue
    key = tuple((x.isalpha(), int(x) if x.isdigit() else 0, x)
                for x in re.findall(r"\d+|[A-Z]+", number.upper()))
    found.append((n, number, key, m.end()))
  tops, ends, back = [], [], []
  for i, (_, _, key, _) in enumerate(found):
    at = bisect.bisect_left(tops, key)
    back.append(ends[at - 1] if at else None)
    tops[at:at + 1], ends[at:at + 1] = [key], [i]
  out, i = [], ends[-1] if ends else None
  while i is not None:
    out.append(found[i])
    i = back[i]
  return out[::-1]


def clauses(text):
  """{clause: the sentence in it that says most} of one document."""
  lines = text.split("\n")
  heads, out = headings(lines), {}
  for i, (n, number, key, end) in enumerate(heads):
    after = heads[i + 1] if i + 1 < len(heads) else None
    if after and after[2][:len(key)] == key:
      continue  # a section with clauses of its own
    # sentences run over line ends
    body = [lines[n][end:]] + lines[n + 1:after[0] if after else n + 40]
    body = re.sub(r"\s+", " ", " ".join(body)).strip()
    if len(body) < 40 and not re.search(r"\d", body):
      continue  # a title
    parts = re.split(r"(?<=[.;])\s+(?=[A-Z(])", body[:3000])
    out[number] = max(parts[:12], key=lambda x: 2 * bool(MUST.search(x))
                      + bool(re.search(r"\d", x)))
  return out


def covers(cited, clause):
  """Whether a cited number is the clause, part of it, or its close parent."""
  if cited == clause or re.match(re.escape(clause) + r"[.\-]?[A-Z\d]", cited):
    return True
  return bool(re.search(r"[.\-]", cited)) and bool(
      re.match(re.escape(cited) + r"[.\-(]", clause))


def superseded(path, text):
  return bool(OLD.search(path) or re.search(
      r"\b(SUPERSEDED|CANCELLED|VOID)\b", text[:400]))


def compare(files, rows):
  """What the rows leave out and what looks wrong in them.

  Args:
    files: {path: [(place, text)]} of the task's documents.
    rows: The rows of the list, as text.

  Returns:
    ([(document, its rows, [(clause, text)])], [lines on doubtful rows])
  """
  text = {p: "\n".join(t for _, t in c) for p, c in files.items() if c}
  names = {p: codes(p) for p in text}
  old = {p for p in text if superseded(p, text[p])}
  owner = {p: [] for p in text}
  doubt = []
  for n, row in enumerate(rows, 1):
    flat = norm(row)
    fit = {p: max((len(c) for c in names[p] if c in flat), default=0)
           for p in text}
    best = max(fit.values(), default=0)
    if not best:
      continue
    mine = [p for p in fit if fit[p] == best]
    live = [p for p in mine if p not in old]
    for p in mine:
      owner[p].append(row)
    if not live:
      if not OLD.search(row):
        doubt.append(f"row {n} cites {os.path.basename(mine[0])}, which is"
                     f" marked superseded or cancelled: {row[:110]}")
      continue
    ids = "|".join(sorted((re.escape(w) for p in live for w in re.split(
        r"[_\s]+", os.path.splitext(os.path.basename(p))[0])
                           if re.search(r"\d", w)), key=len, reverse=True))
    cell = re.sub(ids, " ", row) if ids else row
    for m in re.finditer(r"(?:section|clause|article|sec\.|§|para\.?|paragraph)"
                         r"\s*((?:[A-Z]-?)?\d{1,3}(?:[.\-]\d{1,3})+)", cell, re.I):
      if not any(m.group(1) in text[p] for p in live):
        doubt.append(f"row {n}: {m.group(1)} does not occur in the text of"
                     f" {os.path.basename(live[0])}: {row[:110]}")
        break
  project = "\n".join(t for p, t in text.items() if len(t) <= BIG)
  passages = project.split("\n")
  said = {p: norm(t) for p, t in text.items() if len(t) <= BIG}
  out = []
  for p, t in text.items():
    if p in old:
      continue
    if len(t) <= BIG and not owner[p] and not any(
        c in x for q, x in said.items() if q != p for c in names[p]):
      continue  # background: neither a row nor another document names it
    found = clauses(t)
    if len(t) > BIG:
      # of a general standard, only clauses the project's own papers point to
      # (without the number of the paragraph that does the pointing)
      near = [HEAD.sub("", x) for x in passages
              if any(c in norm(x) for c in names[p])]
      found = {c: s for c, s in found.items() if re.search(r"[.\-]", c) and any(
          re.search(r"(?<![\w.\-])" + re.escape(c) + r"(?![\w\-]|\.\d)", x)
          for x in near)}
    cited = {c for r in owner[p] for c in NUMBER.findall(r)}
    lack = [(c, s) for c, s in found.items()
            if not any(covers(x, c) for x in cited)]
    if lack:
      out.append((p, len(owner[p]), lack))
  # a document that is cited at all is one the work rests on; then short ones
  out.sort(key=lambda x: (len(text[x[0]]) > BIG, x[1] == 0, x[0]))
  return out, doubt


def same_document(one, two):
  """Whether two document cells share a document, however it is written."""
  def marks(cell):
    words = [norm(w) for w in re.split(r"[\s_/,;()]+", cell)
             if re.search(r"\d|[A-Z]{2}", w)]
    words = [w for w in words if len(w) > 2
             and not re.fullmatch(r"(19|20)\d\d", w)]
    return [w for w in words if re.search(r"\d", w)] or words
  return any(w in norm(two) for w in marks(one)) or any(
      w in norm(one) for w in marks(two))


def dropped(before, now):
  """([earlier rows without a counterpart], [earlier rows merged into others]).

  A row is a counterpart if it cites the same document and clause, or says
  nearly the same (a corrected clause number is no lost row). Each present row
  stands for one earlier row; what is left over then has been merged.
  """
  def words(row):
    return {w.strip(".") for w in re.findall(r"[a-z]{4,}|\d[\d.,\-]*",
                                             row.lower())}
  said = [(row, words(row), NUMBER.findall(row.clause)) for row in now]
  fits = []  # for each earlier row, its counterparts, the most alike first
  for old in before:
    mine, cited, fit = words(old), NUMBER.findall(old.clause), []
    for n, (row, has, numbers) in enumerate(said):
      like = 2 if old == row else len(mine & has) / max(len(mine), 1)
      if like >= 0.7 or (any(covers(x, c) for x in numbers for c in cited)
                         and same_document(old.document, row.document)):
        fit.append((-like, n))
    fits.append(sorted(fit))
  taken = {}  # present row: the earlier row it stands for
  for _, n, i in sorted((k, n, i) for i, fit in enumerate(fits)
                        for k, n in fit):
    if n not in taken and i not in taken.values():
      taken[n] = i

  def place(i, seen):
    """Finds row i a counterpart of its own, moving others if need be."""
    for _, n in fits[i]:
      if n not in seen:
        seen.add(n)
        if n not in taken or place(taken[n], seen):
          taken[n] = i
          return True
    return False

  gone, merged = [], []
  for i, old in enumerate(before):
    if not fits[i]:
      gone.append(old)
    elif i not in taken.values() and not place(i, set()):
      merged.append(old)
  return gone, merged


FILL = ("In the value column of new rows write a number the cited clause states;"
        " if it states none, what it requires in words, never a filler such as 1.")
TABLE_LINES = 120  # above its caption, up to the caption before
COUNTS = ("zero one two three four five six seven eight nine ten eleven twelve"
          " thirteen fourteen fifteen sixteen seventeen eighteen nineteen"
          " twenty").split()
FIGURE = re.compile(r"(?<![\d.])\d[\d,]*(?:\.\d+)?|(?<![\d.])\.\d+")
VALUES = (
    "The value of these {n} row(s) does not occur in the clause they cite. Open"
    " each clause. If the row should cite another clause or document, correct"
    " that. If the clause sets a number, write that number; a result of your own"
    " belongs in the design files. If the clause sets no number, write in words"
    " what it requires, and no filler such as 1 or 1.0. Keep the rows. This"
    " comparison can miss a number in a table or in other units: leave such a"
    " row as it is.\n- {list}")


def figures(text):
  """The numbers in a text, spelled-out counts and 1/2 included."""
  out = [float(x.replace(",", "")) for x in FIGURE.findall(text)]
  out += [float(COUNTS.index(w)) for w in re.findall(r"[a-z]+", text.lower())
          if w in COUNTS]
  out += [int(a or 0) + int(b) / int(c) for a, b, c in re.findall(
      r"(?:(\d+)[\s-])?(\d)/(\d{1,2})(?!\d)", text) if int(c)]
  return out


def passage(text, clause):
  """The text of one cited clause, note or table; None when not found."""
  lines = text.split("\n")
  m = re.match(r"\W*(note|table|sheet)\s+([A-Z]?\d[\w.\-]*)", clause, re.I)
  if m:
    word, number = m.groups()
    head = re.compile(rf"\W*(?:\[sheet ')?{word}\s+(?:no\.?\s*)?{re.escape(number)}\b", re.I)
    other = re.compile(rf"\W*(?:\[sheet ')?{word}\s+[A-Z]?\d", re.I)
    at = [n for n, x in enumerate(lines) if head.match(x)]
    if not at:
      return None
    out = []
    for start in at:
      end = next((n for n in range(start + 1, len(lines))
                  if other.match(lines[n]) and not head.match(lines[n])),
                 len(lines))
      # a caption may also stand below its table, one cell to a line
      if word.lower() == "table":
        floor = next((n + 1 for n in range(start - 1, -1, -1)
                      if other.match(lines[n])), 0)
        start = max(floor, start - TABLE_LINES)
      out += lines[start:end]
    return "\n".join(out)
  m = re.fullmatch(r"\W*(?:(?:section|sec|clause|article|para(?:graph)?|item)?"
                   r"\.?\s*)?((?:[A-Z]-?)?\d+(?:[.\-]\d+)*(?:\.?[A-Z])?)\W*",
                   clause, re.I)
  if not m:
    return None
  heads = headings(lines)
  for i, (n, number, key, end) in enumerate(heads):
    if number.upper() == m[1].upper():
      stop = next((h[0] for h in heads[i + 1:] if h[2][:len(key)] != key),
                  len(lines))
      return "\n".join([lines[n][end:]] + lines[n + 1:stop])
  return None


def unsupported(files, rows):
  """[(row number, row)] of rows whose value is not in the clause they cite.

  Only where the clause was found, and only when none of the value's numbers
  is in it, as written, as a percentage or in feet for inches.
  """
  text = {p: "\n".join(t for _, t in c) for p, c in files.items() if c}
  names = {p: codes(p) for p, t in text.items()
           if len(t) <= BIG and not superseded(p, t)}
  cache, out = {}, []
  for n, row in enumerate(rows, 1):
    said = [float(x.replace(",", "")) for x in FIGURE.findall(row.value)]
    if not said or not row.clause:
      continue
    flat = norm(row.document)
    fit = {p: max((len(c) for c in names[p] if c in flat), default=0)
           for p in names}
    best = max(fit.values(), default=0)
    if not best:
      continue
    near = [p for p in fit if fit[p] == best]
    bodies, lost = [], False
    for part in re.split(r"[;,&]|\band\b", row.clause):
      if part.strip():
        for p in near:
          if (p, part) not in cache:
            cache[p, part] = passage(text[p], part.strip())
        found = [cache[p, part] for p in near if cache[p, part] is not None]
        bodies, lost = bodies + found, lost or not found
    if lost or not bodies:
      continue
    have = [v * f for v in figures(" ".join(bodies))
            for f in (1, 100, 0.01, 12, 1 / 12, 1000, 0.001)]
    plain = figures(" ".join(bodies))
    # 0 and 1 are what filler looks like: no other unit excuses them
    if not any(abs(x - v) <= 1e-6 * max(1, abs(x)) for x in said
               for v in (plain if x in (0, 1) else have)):
      out.append((n, row))
  return out


async def keep(session, name, made):
  """Puts the package as it is now into the log: the container is not kept.

  tests/unpack_saved.py turns the log back into the file.
  """
  base = os.path.basename(name).lower()
  for p in made:
    if not p.lower().endswith((".zip", os.path.splitext(base)[1])):
      continue
    data = await session.read_file(p)
    if await find_rows(session, name, [p]) is None:
      continue
    if len(data) > KEEP_BYTES:
      await session.log(f"register: {p} not saved, {len(data)} bytes")
      continue
    text = base64.b64encode(data).decode()
    parts = [text[i:i + 6000] for i in range(0, len(text), 6000)]
    code = hashlib.sha256(data).hexdigest()
    for n, part in enumerate(parts, 1):
      await session.log(f"saved {n}/{len(parts)} {code}"
                        f" {os.path.basename(p)} {part}")
    return


class Tally:
  """What a run used, for the log: whether it was the list or the budget."""

  def __init__(self, session, budget, cap):
    self.session, self.budget, self.cap = session, budget, cap
    self.began = time.monotonic()
    self.calls = self.out = self.thought = self.cut = self.most = 0
    self.timed_out = self.asked = False

  async def call(self, usage, out, finish):
    """Notes one reply; `out` is its output with thinking."""
    self.calls += 1
    self.cut += finish == "length"
    if usage:
      self.out, self.most = self.out + out, max(self.most, out)
      self.thought += out - (usage.completion_tokens or 0)
    await self.session.log(
        f"tally: call {self.calls}, {time.monotonic() - self.began:.0f} s,"
        f" output {out} (total {self.out}), ended by {finish}")

  async def close(self, name, made):
    """The last line, with the rows the list has at the end."""
    try:
      rows = await find_rows(self.session, name, made or [])
      rows = "no list" if rows is None else len(rows)
    except Exception as exc:  # pylint: disable=broad-except
      if type(exc).__name__ == "Cancelled":
        raise
      rows = f"unreadable ({type(exc).__name__})"
    await self.session.log(
        f"tally: END rows {rows}, comparison {'made' if self.asked else 'NEVER MADE'},"
        f" {time.monotonic() - self.began:.0f} s of {self.budget}, work budget"
        f" {'REACHED' if self.timed_out else 'not reached'}, {self.calls} calls,"
        f" output {self.out} of which thinking {self.thought}, largest"
        f" {self.most} of {self.cap}, {self.cut} cut off")


class Roll:
  """The list through the run: compared once, then once checked for lost rows."""

  def __init__(self, name, values=False):
    self.values = values  # VALUES: is each value in the clause it cites?
    self.name, self.before, self.had, self.done = name, None, 0, False

  async def look(self, session, library, made, spare):
    """The message for the model, or an empty string.

    Args:
      session: The task session.
      library: The `finder.Index` with the text of the task files.
      made: Paths of the files this run made.
      spare: Seconds left before the wrap-up; None without a time limit.
    """
    if self.before is None:
      self.done = True  # also when a fault ends this look
      text, self.before, self.had = await check(
          session, library, self.name, made, self.values)
      self.done = not (text and self.before)
      return text
    self.done = True
    rows = await find_rows(session, self.name, made)
    if rows is None:
      return ""
    gone, merged = dropped(self.before, rows)
    await session.log(f"register: {len(self.before)} rows before the comparison"
                      f" that were not doubtful, {len(rows)} now, {len(gone)} of"
                      f" the earlier ones gone, {len(merged)} merged")
    wrong = (unsupported(await sources(library, made), rows) if self.values
             else [])
    if self.values:
      await session.log(f"register: {len(wrong)} values not in their clause")
    if not (gone or merged or wrong):
      return ""
    if spare is not None and spare < SPARE_SEC:
      await session.log("register: too little time to put rows back")
      return ""
    if not gone and not merged:
      return values_text(wrong)
    parts = [(title, found) for title, found in ((LOST, gone), (MERGED, merged))
             if found]
    await session.write_file(EARLIER, "\n".join(
        "\n".join([title] + found) for title, found in parts).encode(
            "utf-8", "replace"))
    return GONE.format(name=self.name, had=self.had, rows=len(rows),
                       file=EARLIER) + "\n".join(
        title + "\n- " + "\n- ".join(x[:300] for x in found[:SHOWN])
        + (f"\n- and {len(found) - SHOWN} more" if len(found) > SHOWN else "")
        for title, found in parts) + (
            "\n\n" + values_text(wrong) if wrong else "")


async def sources(library, made):
  """The text of the task's own documents."""
  return {p: c for p, c in (await library.files()).items()
          if p not in made and not ASIDE.search(os.path.basename(p))}


def values_text(wrong):
  """The note on the rows unsupported() found; empty when there are none."""
  if not wrong:
    return ""
  return VALUES.format(n=len(wrong), list="\n- ".join(
      f"row {n}: {row[:170]}" for n, row in wrong[:SHOWN])) + (
          f"\n- and {len(wrong) - SHOWN} more like these"
          if len(wrong) > SHOWN else "")


async def check(session, library, name, made, values=False):
  """(Message for the model or empty, rows not in doubt, number of rows)."""
  rows = await find_rows(session, name, made)
  if rows is None:
    return "", [], 0
  files = await sources(library, made)
  lack, doubt = compare(files, rows)
  bad = unsupported(files, rows) if values else []
  if values:
    await session.log(f"register: {len(bad)} values not in their clause")
  total = sum(len(x[2]) for x in lack)
  await session.log(f"register: {len(rows)} rows, {total} clauses of"
                    f" {len(lack)} documents without one, {len(doubt)} doubtful")
  if not lack and not doubt and not bad:
    return "", rows, len(rows)
  try:
    await keep(session, name, made)
  except (RuntimeError, ValueError, OSError, zipfile.BadZipFile) as exc:
    await session.log(f"register: package not saved: {exc}"[:300])
  await session.write_file(FULL, "\n".join(
      f"## {p} ({n} rows cite it)\n" + "\n".join(
          f"{c}: {s[:300]}" for c, s in found)
      for p, n, found in lack).encode("utf-8", "replace"))
  out, turn = {}, 0
  while sum(map(len, out.values())) < LISTED and any(
      len(x[2]) > turn for x in lack):  # a few of each document
    for p, _, found in lack:
      if len(found) > turn and sum(map(len, out.values())) < LISTED:
        out.setdefault(p, []).append(found[turn])
    turn += 1
  parts = [TEXT.format(name=name, rows=len(rows))]
  if doubt:
    parts.append("Rows to check:\n- " + "\n- ".join(doubt[:8]) + (
        f"\n- and {len(doubt) - 8} more like these" if len(doubt) > 8 else ""))
  if lack:
    parts.append(
        f"Numbered clauses without a row ({total}; all of them in"
        f" {FULL}):\n" + "\n".join(
            f"{os.path.basename(p)} ({n} rows cite it)\n" + "\n".join(
                f"  {c}: {s[:130]}" for c, s in out[p])
            for p, n, _ in lack if p in out))
  if values:
    parts.append(values_text(bad) or FILL)
  wrong = {int(re.match(r"row (\d+)", x).group(1)) for x in doubt}
  return "\n".join(parts), [r for n, r in enumerate(rows, 1)
                            if n not in wrong], len(rows)
