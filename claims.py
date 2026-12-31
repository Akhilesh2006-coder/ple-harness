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
"""A PASS has to follow from its own numbers, and required examples must be run.

serve.py imports this only when CLAIMS is on. It adds to verify.Proof: lines
whose numbers contradict their PASS, lines that were typed rather than computed,
sentences such as "0.63 in <= 0.55 in (OK)" in the deliverables, and
verification examples the task's documents publish.
"""

import asyncio
import os
import re
import zipfile
import io

import filecheck
import register
import verify

TEXT = verify.TEXT.replace(
    "limit or value from the source | PASS or FAIL\n",
    "limit from the source with its sign, such as <= 1.40 | PASS or FAIL\n"
).replace(
    " If a line fails,",
    " Recompute each demand from the sizes, products and quantities written in"
    " the final files with the method the source prescribes, not with a number"
    " your earlier script stored or a value you typed. Let the check decide PASS"
    " by comparing the two numbers. If the source prescribes an analysis you did"
    " not run, run it now, or say plainly in the deliverable and the summary"
    " that it was not run. If a line fails,")
EXAMPLES = (
    " The task's documents publish an example to test an implementation with:\n"
    "{list}\nRun the code behind your final results on that example's inputs and"
    " print one line for each published result:\n"
    "EXAMPLE | quantity | your result | published result | PASS or FAIL\n"
    "If it does not agree, correct the code, redo the results and update the"
    " deliverables.")
SAID = re.compile(
    r"\b(?:verification|validation|benchmark)\s+(?:example|problem|case)s?\b"
    r"|\b(?:must|shall|is to)\s+reproduce\s+(?:the\s+following|this|these)\b", re.I)
NUMBER = r"[-+]?(?:\d+(?:,\d{3})+|\d+)(?:\.\d+)?|[-+]?\.\d+"
UNIT = r"[A-Za-z%\"'/²³°]{0,10}"
CLAIM = re.compile(
    rf"(?<![\w.,^/*+\-(=<>≤≥])({NUMBER})[ \t]*({UNIT})[ \t]*(<=|>=|≤|≥|<|>)[ \t]*\$?"
    rf"({NUMBER})[ \t]*({UNIT})(?!\w*[ \t]*[\^*/])")
LIMIT = re.compile(rf"^\W{{0,2}}(<=|>=|≤|≥|<|>)\s*\$?\s*({NUMBER})\s*({UNIT})")
UNITS = set(
    "in ft mm cm m km kip kips lb lbs lbf n kn mn plf klf psf ksf psi ksi pa kpa"
    " mpa a ka v kv kva mva kw mw w hp gpm cfm fpm fps mph s sec min hr h days %"
    " f c k deg ° \" ' ft/s m/s kips/ft kip-ft usd".split())
ADMITS = re.compile(r"\b(?:fail\w*|ng|n\.g\.|not|no|exceed\w*|violat\w*|false)\b", re.I)
OPENED = 5_000_000  # bytes of the largest file whose text is read
EXAMPLE = re.compile(r"^\s*EXAMPLE\s*\|.*$", re.M)
SHOWN = 6


def number(text):
  return float(text.replace(",", ""))


def holds(a, sign, b):
  """Whether a <= b and so on; equal after rounding is fine."""
  return a <= b if sign in ("<=", "<", "≤") else a >= b


def false_claims(text):
  """Sentences that state an inequality their own numbers contradict."""
  out = []
  for m in CLAIM.finditer(text):
    a, ua, sign, b, ub = m.groups()
    ua, ub = ua.lower(), ub.lower()
    if re.search(r"[/*+^×·<>≤≥-]\s*$", text[max(0, m.start() - 4):m.start()]):
      continue  # the end of a formula
    if ua and ua != ub and (ua not in UNITS or ub in UNITS):
      continue  # a name, or other units
    if holds(number(a), sign, number(b)) or ADMITS.search(
        text[m.end():m.end() + 40]):
      continue
    start = text.rfind("\n", 0, m.start()) + 1
    out.append(re.sub(r"\s+", " ", text[max(start, m.start() - 90):m.end() + 25]
                      ).strip())
  return out


def contradiction(line):
  """Whether a MEASURED line says PASS and its value breaks its limit."""
  cells = [c.strip() for c in line.split("|")]
  if len(cells) < 5 or not re.match(r"PASS\b", cells[-1], re.I):
    return False
  # "869.4/1039.5 = 0.836" states 0.836; an unfinished formula states nothing
  value = re.fullmatch(rf"\W{{0,2}}({NUMBER})\s*({UNIT})(?:\W.*)?",
                       cells[-3].rpartition("=")[2].strip())
  if value and re.match(r"\s*[-+*/^×·]\s*[\d(]",
                        cells[-3].rpartition("=")[2].strip()[
                            value.end(1) - value.start():]):
    return False
  limit = LIMIT.match(cells[-2])
  if not value or not limit:
    return False
  ua, ub = value[2].lower(), limit[3].lower()
  if ua and ub and ua != ub:
    return False
  return not holds(number(value[1]), limit[1], number(limit[2]))


def words(name, data, depth=0):
  """[(file, its text)] of a deliverable, looking inside zips."""
  ext = os.path.splitext(name)[1].lower()
  try:
    if ext == ".zip" and depth < filecheck.MAX_DEPTH:
      with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(i.file_size for i in z.infolist()) > filecheck.MAX_UNPACKED:
          return []
        return [x for i in z.infolist()
                if not i.is_dir() and i.file_size <= OPENED
                for x in words(i.filename, z.read(i), depth + 1)]
    if ext in filecheck.FILLABLE and len(data) <= OPENED:
      return [(os.path.basename(name), filecheck._words(ext, data))]  # pylint: disable=protected-access
  except Exception:  # pylint: disable=broad-except
    pass  # another check reports files that do not open
  return []


def published(files):
  """[(document, sentence)] naming an example an implementation is tested on."""
  out = []
  for path, chunks in files.items():
    text = re.sub(r"\s+", " ", " ".join(t for _, t in chunks))
    if len(text) > register.BIG or register.superseded(path, text):
      continue
    for m in SAID.finditer(text):
      out.append((os.path.basename(path),
                  text[max(0, m.start() - 60):m.end() + 160].strip(), path))
      break  # one place of a document is enough to find it
  return out


class Claims(verify.Proof):
  """verify.Proof that also reads the numbers."""

  def __init__(self, session, library):
    super().__init__(session)
    self.library, self.examples, self.shown = library, None, []
    self.made, self.typed, self.figures = [], [], set()

  def expect(self, made):
    super().expect(made)
    self.made = list(made or [])

  async def _examples(self):
    if self.examples is None:
      self.examples = []
      if self.library:
        files = {p: c for p, c in (await self.library.files()).items()
                 if p not in self.made}
        self.examples = published(files)
        # the numbers a published result can be
        self.figures = {v for _, _, p in self.examples for v in
                        register.figures(" ".join(t for _, t in files[p]))}
        await self.session.log(f"claims: {len(self.examples)} documents with a"
                               " verification example")
    return self.examples

  async def _false(self, final):
    """Statements in the files and the reply that contradict themselves."""
    out = [("your reply", x) for x in false_claims(final or "")]
    for path in self.made[:40]:
      if os.path.splitext(path)[1].lower() in filecheck.FILLABLE + (".zip",):
        got = await self.session.read_file(path)
        for name, text in await asyncio.to_thread(words, path, got):
          out += [(name, x) for x in false_claims(text)]
    return list({x[1]: x for x in out}.values())

  async def _guard(self, part, empty):
    try:
      return await part
    except Exception as exc:  # pylint: disable=broad-except
      if type(exc).__name__ == "Cancelled":
        raise
      await self.session.log(f"claims: {type(exc).__name__}: {exc}"[:300])
      return empty

  @staticmethod
  def _wrong(found):
    return ("These statements contradict their own numbers; correct the design"
            " or the calculation, not the wording:\n- " + "\n- ".join(
                f"{n}: {x[:220]}" for n, x in found[:SHOWN]) + "\n")

  async def request(self, made, final):
    """What to ask for at the first finish."""
    self.ask(made)
    text = TEXT
    examples = await self._guard(self._examples(), [])
    if examples:
      text += EXAMPLES.format(list="\n".join(
          f"- {n}: ...{s}..." for n, s, _ in examples[:4]))
    found = await self._guard(self._false(final), [])
    return text + ("\n" + self._wrong(found) if found else "")

  async def observe(self, command, result):
    before = self.lines
    await super().observe(command, result)
    if self.lines is not before:
      flat = re.sub(r"\s+", " ", self.source)
      self.typed = [x for x in self.lines if re.sub(r"\s+", " ", x) in flat]
    if self.asked and result.startswith("exit code 0"):
      lines = [x.strip() for x in EXAMPLE.findall(result)]
      if lines:
        source = re.sub(r"\s+", " ", await self._text(command))
        lines = [x for x in lines if re.sub(r"\s+", " ", x) not in source]
        self.shown = lines or self.shown

  def _example_gaps(self):
    if not self.examples:
      return ""
    if not self.shown:
      return ("No command has printed EXAMPLE lines for the verification example"
              f" in {', '.join(n for n, _, _ in self.examples[:4])}, so nothing"
              " shows that the required method was run.")
    bad, tested = [], 0
    for line in self.shown:
      cells = [c.strip() for c in line.split("|")]
      got = [re.search(NUMBER, c) for c in cells[2:4]]
      if len(got) < 2 or not all(got):
        continue
      mine, theirs = number(got[0][0]), number(got[1][0])
      tested += 1
      if abs(theirs) not in self.figures:
        bad.append(line[:200] + "  <- this published result is not in the document")
      elif abs(mine - theirs) > 0.02 * max(abs(theirs), 1e-9) or (
          verify.FAILED.search(line)):
        bad.append(line[:200])
    if bad:
      return "The verification example is not reproduced:\n- " + "\n- ".join(
          bad[:SHOWN]) + "\n"
    return "" if tested else "The EXAMPLE lines hold no two numbers to compare."

  async def missing(self, roots, final=""):
    """Everything that is not proven, in one text."""
    out = [await super().missing(roots)]
    wrong = [x for x in self.lines if contradiction(x)]
    if wrong:
      out.append("These lines say PASS although the value breaks the limit:\n- "
                 + "\n- ".join(x[:200] for x in wrong[:SHOWN]) + "\n")
    if self.typed:
      out.append("These lines are written out in your command, not computed:\n- "
                 + "\n- ".join(x[:200] for x in self.typed[:SHOWN]) + "\n")
    out.append(self._example_gaps())
    found = await self._guard(self._false(final), [])
    if found:
      out.append(self._wrong(found))
    return " ".join(x for x in out if x)
