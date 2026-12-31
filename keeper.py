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

"""What a task must deliver, and the best version of it made so far.

STOP_GUARD asks Outputs.gaps() what is still missing or broken when the model
says it is done. KEEPER calls after_turn() and at_exit(), which put a good
version back when a later turn damages it and pack a required zip that was never
made. FORMATS alone uses unreadable(). serve.py imports
this only when one of the three is on.
"""

import asyncio
import fnmatch
import hashlib
import importlib
import io
import os
import re
import shlex
import shutil
import tempfile
import warnings
import zipfile

import filecheck

NAME = re.compile(
    r"[\w./\-<>{}*~]*[\w>}*]\.(?:zip|xlsx|docx|pptx|pdf|csv|ifc|dxf|md|json|txt|py|idf)\b")
QUOTED = re.compile(r"[`\"']([^`\"'\n]{3,200})[`\"']")
DOCS = (".zip", ".xlsx", ".docx", ".pptx", ".pdf", ".csv", ".ifc", ".dxf",
        ".md", ".json", ".txt")
PLACEHOLDER = re.compile(r"<[^>]*>|\{[^}]*\}|(?<=[_-])(?:[A-Z]|XX+|NN+)(?=[_.-])")
SKIP = re.compile(r"/\.|/node_modules/|/__pycache__/|/mcp_servers/|/venv/")
KEEP_SHARE = 0.5  # a version with less than this share of the content is worse
MAX_BYTES = 10_000_000  # one read or write
MAX_LISTED = 3000
START = "/tmp/.ple_start"


def measure(name, data):
  """(errors, amount of content, names inside a zip) for one file."""
  bad = filecheck.problems(name, data)
  ext = os.path.splitext(name)[1].lower()
  members, amount = [], 0
  if bad and ext != ".zip" or not data.strip():
    return bad or [(name, "it is empty")], 0, []
  try:
    with warnings.catch_warnings():
      warnings.simplefilter("ignore")
      if ext == ".zip":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
          for i in z.infolist():
            if not i.is_dir():
              members.append(i.filename)
              if i.file_size <= MAX_BYTES:
                amount += measure(i.filename, z.read(i))[1]
      elif ext == ".docx":
        doc = importlib.import_module("docx").Document(io.BytesIO(data))
        amount = sum(len(p.text) for p in doc.paragraphs) + sum(
            len(c.text) for t in doc.tables for r in t.rows for c in r.cells)
      elif ext == ".xlsx":
        book = importlib.import_module("openpyxl").load_workbook(
            io.BytesIO(data), read_only=True)
        amount = sum(len(str(v)) for s in book for r in s.iter_rows(
            values_only=True) for v in r if v is not None)
      elif ext == ".pdf":
        pages = importlib.import_module("pypdf").PdfReader(io.BytesIO(data)).pages
        amount = sum(len(p.extract_text() or "") + 100 for p in pages)
      else:
        amount = len(data)
  except Exception:  # pylint: disable=broad-except
    amount = amount or len(data)  # it opened; only the counting failed
  return bad, amount, members


def wildcard(name):
  """`CT_CALC_<P>.xlsx` and `CT_CALC_P.xlsx` as a pattern, or the name itself."""
  return PLACEHOLDER.sub("*", name)


def named(text):
  """File names and paths in a task text, in order; quoted ones may hold spaces."""
  found = []
  for q in QUOTED.findall(text):
    if NAME.search(q) and " " in q and "/" in q and NAME.search(q).end() == len(q):
      if q.startswith("/") or not re.search(r"[;,:|&]|\s[-a-z]+\s", q):
        found.append(q)
  spaced = " ".join(found)
  for m in NAME.finditer(text):
    n = m.group(0).strip("~")
    at = text[max(0, m.start() - 3):m.start()]
    if re.search(r"\bdefaults?( to)?[\s:=`'\"(]*$", text[:m.start()][-20:]):
      continue  # what a script falls back to, not something to hand in
    if re.search(r"\boptional(ly)?\b(?:(?!\n\n)[^.])*$|\b(may|can) (also )?(write|add|include)\b"
                 r"[^.]*$", text[max(0, m.start() - 200):m.start()], re.I):
      continue
    if at.endswith("://") or "//" in n or (n in spaced and n not in found):
      continue
    found.append(n)
  return list(dict.fromkeys(found))


class Outputs:
  """The deliverables of one session."""

  def __init__(self, session, roots, keep=True, fill=False):
    self.session, self.roots, self.keep = session, roots, keep
    self.dir = tempfile.mkdtemp(prefix="keep_")
    self.names = []  # what the task asks for: paths and bare file names
    self.members = []  # names that belong inside a required zip
    self.known = {}  # path: (size, mtime) at the last look
    self.good = {}  # path: {"file", "amount", "members", "turn"}
    self.refused = {}  # path: hash of a smaller version that was put back
    self.bad = {}  # path: errors of the version there now
    self.fill = fill  # also look for placeholders nobody filled in
    self.blanks = {}  # path: placeholders in the version there now
    self.turn = 0
    self.ready = False
    self.notes = []  # what at_exit() did

  # --- looking -------------------------------------------------------------

  async def _list(self, newer):
    """{path: (size, mtime)} of files under the roots."""
    new = f"-newer {START} " if newer else ""
    cmd = (f"find {self.roots} \\( -name node_modules -o -name .venv -o -name venv"
           " -o -name .git -o -name __pycache__ -o -name mcp_servers"
           " -o -name .cache -o -name .apps_data -o -name site-packages"
           " -o -path /app/tools -o -path /app/lib \\) -prune"
           f" -o -type f {new}-printf '%s\\t%T@\\t%p\\n' 2>/dev/null"
           f" | head -{MAX_LISTED}")
    got = await self.session.exec(cmd)
    if got.get("truncated"):  # over 100 kB of names
      await self.session.exec(cmd + " > /tmp/.ple_list")
      text = (await self.session.read_file("/tmp/.ple_list")).decode(
          "utf-8", "replace")
    else:
      text = got.get("output", "")
    out = {}
    for line in text.splitlines():
      part = line.split("\t", 2)
      if len(part) == 3 and part[0].isdigit():
        out[part[2]] = (int(part[0]), part[1])
    return out

  async def start(self):
    """Works out the required files; call before the model does anything."""
    there = await self._list(newer=False)
    bases = {os.path.basename(p) for p in there}
    text, extra = self.session.instruction, ""
    wanted = named(text)
    for n in wanted:  # a task.md the instruction points to
      if n.lower().endswith(".md"):
        for p in there:
          if p.endswith("/" + n.lstrip("./")) and there[p][0] < 200_000:
            extra += (await self.session.read_file(p)).decode("utf-8", "replace")
            break
    is_new = lambda n: (os.path.basename(n) not in bases
                        and os.path.splitext(n)[1].lower() in DOCS)
    wanted = [n for n in wanted if is_new(n)]
    # a full path and its own tail (output/submission.zip) are one file
    self.names = [n for n in wanted if not any(
        o != n and o.endswith("/" + n.lstrip("./")) for o in wanted)]
    if any(n.endswith(".zip") for n in self.names):
      # with a zip to hand in, the other new names are what goes into it
      self.members = [n for n in self.names if not n.endswith(".zip")
                      and not n.startswith("/")]
      self.names = [n for n in self.names if n not in self.members]
      self.members += [n for n in named(extra) if is_new(n) and "*" not in n
                       and not n.endswith(".zip") and n not in self.members]
    elif any(n.startswith("/") for n in self.names):
      # the task gives a full path; a bare name beside it is a mention
      self.names = [n for n in self.names if "/" in n]
    self.ready = True
    await self.session.log(f"required: {self.names}"
                           + (f" holding {self.members}" if self.members else ""))

  def path_of(self, name, made):
    """Where the required `name` is, or should go; None when it can be anywhere."""
    if name.startswith("/"):
      return os.path.normpath(name)
    pattern = "*/" + wildcard(name.lstrip("./"))
    for p in made:
      if fnmatch.fnmatchcase(p, pattern):
        return p
    if "/" in name and "*" not in wildcard(name):
      return os.path.normpath(os.path.join(self.session.workdir, name))
    return None

  async def _look(self):
    """Reads what changed since the last look and keeps what is good."""
    made = await self._list(newer=True)
    made = {p: s for p, s in made.items()
            if p.lower().endswith(DOCS) and not SKIP.search(p)}
    for p, stat in made.items():
      if self.known.get(p) == stat:
        continue
      self.known[p] = stat
      if stat[0] > MAX_BYTES:
        self.bad.pop(p, None)
        continue
      try:
        data = await self.session.read_file(p)
        bad, amount, members = await asyncio.wait_for(
            asyncio.to_thread(measure, p, data), 120)
        self.blanks.pop(p, None)
        if self.fill:
          left = await asyncio.wait_for(
              asyncio.to_thread(filecheck.unfilled, p, data), 120)
          if left:
            self.blanks[p] = left
      except Exception as exc:  # pylint: disable=broad-except
        if type(exc).__name__ == "Cancelled":
          raise
        self.bad.pop(p, None)  # gone or slow: not known to be bad
        continue
      self.bad.pop(p, None)
      if bad:
        self.bad[p] = bad
        continue
      best = self.good.get(p)
      digest = hashlib.sha256(data).hexdigest()
      if self.keep and best and (amount < KEEP_SHARE * best["amount"]
                   or set(best["members"]) - set(members)):
        lost = sorted(set(best["members"]) - set(members))
        if self.refused.get(p) != digest:
          self.refused[p] = digest
          self.bad[p] = [(p, "it lost " + (", ".join(lost[:6]) if lost else
                                           "more than half of its content"))]
          continue
        # written again after it was put back: the smaller version is meant
      self._keep(p, data, amount, members)
    for p in set(self.known) - set(made):
      del self.known[p]
      self.bad.pop(p, None)
    return made

  def _keep(self, path, data, amount, members):
    at = os.path.join(self.dir, hashlib.sha256(path.encode()).hexdigest())
    with open(at, "wb") as f:
      f.write(data)
    self.good[path] = {"file": at, "amount": amount, "members": members,
                       "turn": self.turn}

  def _data(self, path):
    with open(self.good[path]["file"], "rb") as f:
      return f.read()

  # --- STOP_GUARD ----------------------------------------------------------

  def _broken(self, made):
    return [f"{n}: {e}" if e.startswith("it ") else f"{n}: does not open ({e})"
            for p, errors in self.bad.items() if made.get(p, (0,))[0]
            for n, e in errors[:4]] + self._unfilled(made)

  def _unfilled(self, made):
    """One line for each file whose text still holds placeholders."""
    by = {}
    for p, left in self.blanks.items():
      if p in made and p not in self.bad:
        for n, x in left:
          by.setdefault(n, []).append(x)
    return [f"{n}: placeholders nobody filled in: {', '.join(x[:4])}"
            + (f" and {len(x) - 4} more" if len(x) > 4 else "")
            for n, x in list(by.items())[:4]]

  async def unreadable(self):
    """FORMATS alone: one line for each file of this run that does not open."""
    return self._broken(await self._look())[:12]

  async def gaps(self):
    """One line for each required file that is missing, empty or unreadable."""
    if not self.ready:
      return []
    made = await self._look()
    out, zips = [], []
    for name in self.names:
      path = self.path_of(name, made)
      if path is None:
        out.append(f"{name}: not written")
      elif path not in made:
        got = await self.session.exec(f"test -s {shlex.quote(path)} && echo OK")
        if "OK" not in got.get("output", ""):
          out.append(f"{path}: missing or empty")
      elif made[path][0] == 0:
        out.append(f"{path}: empty")
      elif path in self.good and path.endswith(".zip"):
        zips.append(path)
    out += self._broken(made)
    for path in zips:
      inside = self.good[path]["members"]
      lack = [m for m in self.members if m in named(self.session.instruction)
              and not any(fnmatch.fnmatchcase("/" + i, "*/" + wildcard(m.lstrip("./")))
                          for i in inside)]
      if lack:
        out.append(f"{path}: the task names {', '.join(lack[:8])}, not in the zip")
    return out[:12]

  # --- KEEPER --------------------------------------------------------------

  async def after_turn(self):
    """Snapshots good files, puts back damaged ones; returns lines for the model."""
    if not self.ready:
      return []
    self.turn += 1
    made = await self._look()
    said = []
    for name in self.names:
      path = self.path_of(name, made) or self._kept_as(name)
      if path not in self.good:
        continue
      best = self.good[path]
      if path not in made or not made[path][0]:
        why = "it was gone or empty"
      elif path in self.bad:
        n, e = self.bad[path][0]
        why = e if n == path else f"{n.rpartition(' > ')[2]}: {e}"
      else:
        continue
      await self._put(path, self._data(path))
      said.append(f"[{path} was damaged by the last step ({why}); the version from"
                  f" {self.turn - best['turn']} step(s) ago is back in place. Redo"
                  " your change on it"
                  + ("; if the smaller version is what you want, write it again]"
                     if why.startswith("it lost") else "]"))
    for line in said:
      await self.session.log("keeper: " + line[:300])
    return said

  def _kept_as(self, name):
    return next((p for p in self.good if fnmatch.fnmatchcase(
        p, "*/" + wildcard(name.lstrip("./")))), None)

  async def _put(self, path, data):
    await self.session.write_file(path, data)
    self.bad.pop(path, None)
    got = await self.session.exec(f"stat -c '%s %.10Y' -- {shlex.quote(path)}")
    size = got.get("output", "").split()
    self.known[path] = (int(size[0]), size[1]) if len(size) == 2 else None

  async def at_exit(self):
    """Leaves the best known version of every file, and every required zip."""
    if not self.ready:
      return self.notes
    await self.after_turn()
    made = await self._look()
    for path in list(self.bad):  # not named by the task, but broken now
      if path in self.good and path in made:
        await self._put(path, self._data(path))
        self.notes.append(f"restored the last readable version of {path}")
    for name in self.names:
      if not name.endswith(".zip"):
        continue
      path = self.path_of(name, made) or os.path.join(self.session.workdir, name)
      if path in self.good:
        continue
      if path in made and path not in self.bad:
        continue  # over the size limit: not known to be bad
      kept = await self._pack(path)
      if kept:
        self.notes.append(f"assembled {path} from {', '.join(kept)}")
    for n in self.notes:
      await self.session.log("keeper: " + n[:500])
    return self.notes

  async def _pack(self, path):
    """Builds a required zip from the best known loose files; returns names."""
    loose = {}
    for p, g in self.good.items():
      if p.endswith(".zip"):
        continue
      best = loose.get(os.path.basename(p))
      if best is None or g["turn"] >= self.good[best]["turn"]:
        loose[os.path.basename(p)] = p
    inside = {}
    if path in self.bad:  # it opens but holds broken files: keep the others
      try:
        with zipfile.ZipFile(io.BytesIO(await self.session.read_file(path))) as z:
          for i in z.infolist():
            data = z.read(i)
            if not i.is_dir() and not measure(i.filename, data)[0]:
              inside[i.filename] = data
      except Exception:  # pylint: disable=broad-except
        pass
    names = [wildcard(m.lstrip("./")) for m in self.members]
    for base, p in loose.items():
      fit = next((m for m in names if fnmatch.fnmatchcase(base, os.path.basename(m))),
                 None)
      if names and fit is None:
        continue
      folder = os.path.dirname(fit) if fit else ""
      inside.setdefault(os.path.join(folder, base), self._data(p))
    if not inside:
      return []
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
      for n in sorted(inside):
        z.writestr(n, inside[n])
    if out.tell() > MAX_BYTES:
      return []
    await self.session.write_file(path, out.getvalue())
    return sorted(inside)

  def close(self):
    shutil.rmtree(self.dir, ignore_errors=True)
