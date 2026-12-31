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

"""The clause_search tool: a full-text index of the task files.

serve.py imports this only when INDEX is on. The index is a file in a temporary
folder here; only search results reach the model. What has no searchable text is
listed in NOT_INDEXED in the task container.
"""

import asyncio
import json
import os
import re
import shutil
import sqlite3
import tempfile
import time

import docwork
import looker

MAX_FILES = 1500
MAX_TOTAL = 500_000_000
INDEX_SEC = 300  # the pass stops here; what it has stays searchable
EXTRACT_SEC = 60  # one file
SEARCH_WAIT_SEC = 20  # how long a search waits for an unfinished index
HITS = 6
WINDOW = 500  # characters shown for one hit
NOT_INDEXED = "/tmp/not_indexed.txt"
UNREAD = docwork.IMAGES + (".dwg", ".doc", ".xls", ".ppt", ".pptx", ".rtf")

SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "clause_search",
        "description": (
            "Search the text of all task files (PDF, DOCX, XLSX, DXF, TXT,"
            " CSV, e-mail) for a clause number, term or value. Returns the"
            " best passages with file and page. Pages and files without"
            f" searchable text are listed in {NOT_INDEXED}."),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "file": {"type": "string",
                         "description": "only files whose path contains this"},
            },
            "required": ["query"],
        },
    },
}


def runs(numbers):
  """[1, 2, 3, 7] as [(1, 3), (7, 7)]."""
  out = []
  for n in numbers:
    if out and out[-1][1] == n - 1:
      out[-1] = (out[-1][0], n)
    else:
      out.append((n, n))
  return out


def terms(query):
  """Search terms; `2-4.2.4` stays one phrase."""
  return re.findall(r"\w+(?:[.\-/]\w+)*", query)[:16]


class Index:
  """clause_search for one session: an SQLite full-text index on disk."""

  def __init__(self, session, roots, quiet=False):
    self.session, self.roots = session, roots
    self.quiet = quiet  # the model has no search tool: tell it nothing
    self.dir = tempfile.mkdtemp(prefix="index_")
    self.db = sqlite3.connect(os.path.join(self.dir, "index.db"))
    self.db.execute("PRAGMA journal_mode=OFF")
    self.db.execute("PRAGMA synchronous=OFF")
    self.db.execute("CREATE VIRTUAL TABLE t USING fts5(name, body, path"
                    " UNINDEXED, place UNINDEXED, tokenize='porter unicode61')")
    self.worker = looker.Worker()
    self.found = self.done = self.chunks = 0
    self.failed, self.blank, self.sheets, self.unread = [], [], [], []
    self.told = False
    self.task = None

  async def start(self):
    """Lists the files now, before the run adds its own; reads them later."""
    kinds = " -o ".join(f"-iname '*{e}'" for e in docwork.INDEXABLE + UNREAD)
    got = await self.session.exec(
        f"find {self.roots} \\( -name node_modules -o -name .venv -o -name venv"
        " -o -name .git -o -name __pycache__ -o -name mcp_servers"
        " -o -name .cache -o -name .apps_data -o -path /app/tools"
        " -o -path /app/lib -o -name site-packages \\) -prune -o -type f"
        f" \\( {kinds} \\) ! -name '~$*' -printf '%s\\t%p\\n' 2>/dev/null"
        f" | sort -n | head -{MAX_FILES}")
    files = []
    for line in got.get("output", "").splitlines():
      size, tab, path = line.partition("\t")
      if tab and size.isdigit() and path.startswith("/"):
        files.append((int(size), path))
    files = sorted(set(files))  # small ones first
    kind = lambda p: os.path.splitext(p)[1].lower()
    self.unread = [p for _, p in files if kind(p) in UNREAD]
    files = [x for x in files if kind(x[1]) not in UNREAD]
    self.found = len(files)
    await self._write("The files are still being read; look again later.\n")
    self.task = asyncio.create_task(self._read(files))

  async def _read(self, files):
    began, total = time.monotonic(), 0
    try:
      for n, (size, path) in enumerate(files):
        total += size
        if total > MAX_TOTAL or time.monotonic() - began > INDEX_SEC:
          self.failed += [(p, "not reached") for _, p in files[n:]]
          break
        here, out = (os.path.join(self.dir, x) for x in ("file", "text"))
        try:
          await looker.fetch(self.session, path, here)
          got = await self.worker.ask(
              EXTRACT_SEC, op="extract", path=here, name=path, out=out)
          with open(out, encoding="utf-8") as f:
            chunks = json.load(f)
          self.db.executemany(
              "INSERT INTO t VALUES (?, ?, ?, ?)",
              [(os.path.basename(path), t, path, loc) for loc, t in chunks])
          self.chunks += len(chunks)
          if got["blank"]:
            self.blank.append((path, got["blank"]))
          if got["sheets"]:
            self.sheets.append((path, got["sheets"]))
        except Exception as exc:  # pylint: disable=broad-except
          self.failed.append((path, str(exc)[:100] or type(exc).__name__))
        self.done += 1
      self.db.commit()
      await self._write(self.report())
      await self.session.log(
          f"index: {self.done} of {self.found} files, {self.chunks} passages,"
          f" {time.monotonic() - began:.1f} s, failed {self.failed[:5]}")
    finally:
      await self.worker.close()

  async def files(self):
    """{path: [(place, text)]} of what is read so far, in reading order."""
    if self.task and not self.task.done():
      await asyncio.wait([self.task], timeout=SEARCH_WAIT_SEC)
    out = {}
    for path, place, body in self.db.execute(
        "SELECT path, place, body FROM t ORDER BY rowid"):
      out.setdefault(path, []).append((place, body))
    return out

  async def _write(self, text):
    if self.quiet:
      return
    try:
      await self.session.write_file(NOT_INDEXED, text.encode())
    except Exception as exc:  # pylint: disable=broad-except
      if type(exc).__name__ == "Cancelled":
        raise
      await self.session.log(f"index: no {NOT_INDEXED}: {exc}")

  def report(self):
    """What clause_search cannot find, as the text of NOT_INDEXED."""
    pages = lambda ns: "p." + ",".join(
        f"{a}-{b}" if b > a else str(a) for a, b in runs(ns))
    parts = [
        ("Pages without text (scans, pictures); look at them",
         [f"{p} {pages(n)}" for p, n in self.blank]),
        ("Files with no text reader (images, CAD, old formats); look at or"
         " convert them", self.unread),
        ("Files that could not be read",
         [f"{p} ({why})" for p, why in self.failed]),
        ("Drawing sheets: their labels are searchable, what is drawn is not",
         [f"{p} {pages(n)}" for p, n in self.sheets])]
    out = []
    for head, lines in parts:
      if lines:
        out.append(f"## {head}: {len(lines)} file(s)\n" + "\n".join(lines))
    return "\n\n".join(out) + "\n" if out else "Every file is searchable.\n"

  def _hits(self, words, only, joiner):
    where = "t MATCH ?"
    values = [joiner.join('"' + w + '"' for w in words)]
    if only:
      where += " AND instr(lower(path), ?)"
      values.append(only.lower())
    got = self.db.execute(
        f"SELECT rowid, path, place, body FROM t WHERE {where}"
        f" ORDER BY bm25(t, 0.5, 1.0) LIMIT {4 * HITS}", values).fetchall()
    # contents pages repeat every heading and answer nothing: they come last
    got.sort(key=lambda h: h[3].count(docwork.LEADER.strip()) > 4)
    return got[:HITS]

  async def search(self, args):
    """Returns the best passages as text."""
    words = terms(str(args["query"]))
    only = str(args.get("file") or "").strip()
    if not words:
      return "error: give at least one word or number to search for"
    if self.task and not self.task.done():
      await asyncio.wait([self.task], timeout=SEARCH_WAIT_SEC)
    hits = self._hits(words, only, " AND ")
    if len(hits) < HITS and len(words) > 1:
      seen = {h[0] for h in hits}
      more = self._hits(words, only, " OR ")
      hits += [h for h in more if h[0] not in seen][:HITS - len(hits)]
    lines = [f"{len(hits)} passage(s) for {' '.join(words)!r}"
             + (f" in files matching {only!r}" if only else "")]
    if self.task and not self.task.done():
      lines[0] += f" (still indexing: {self.done} of {self.found} files read)"
    for n, (_, path, place, body) in enumerate(hits, 1):
      lines.append(f"[{n}] {path} {place}\n{window(body, words)}")
    if not self.told and (self.task is None or self.task.done()):
      self.told = True
      counts = [(sum(len(n) for _, n in self.blank), "page(s) without text"),
                (len(self.unread), "image or CAD file(s)"),
                (len(self.failed), "unreadable file(s)"),
                (sum(len(n) for _, n in self.sheets), "drawing sheet(s)")]
      if any(n for n, _ in counts):
        lines.append("Search does not cover " + ", ".join(
            f"{n} {what}" for n, what in counts if n)
                     + f"; they are listed in {NOT_INDEXED}.")
    return "\n".join(lines)

  async def close(self):
    if self.task and not self.task.done():
      self.task.cancel()
      await asyncio.gather(self.task, return_exceptions=True)
    await self.worker.close()
    self.db.close()
    shutil.rmtree(self.dir, ignore_errors=True)


def window(body, words):
  """The WINDOW characters of `body` that hold the most of `words`."""
  if len(body) <= WINDOW:
    return body
  low = body.lower()
  spots = []
  for w in words:
    at = low.find(w.lower())
    while at >= 0 and len(spots) < 400:
      spots.append((at, w))
      at = low.find(w.lower(), at + 1)
  if not spots:
    return body[:WINDOW] + " ..."
  best = max(spots, key=lambda s: (
      len({w for at, w in spots if s[0] <= at < s[0] + WINDOW - 100}), -s[0]))
  a = max(0, best[0] - 100)
  b = min(len(body), a + WINDOW)
  return ("... " if a else "") + body[a:b] + (" ..." if b < len(body) else "")
