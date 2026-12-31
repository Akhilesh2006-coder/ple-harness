"""TEMPLATE_CHECK: compares what was written with the templates the task supplies.

A template is a file that was there before the run and has "template" in its
path. It is matched to an output by file name. Only names and shapes are
compared, never values: JSON keys and scalar / list / object, sheet names and
column headings, CSV headings, DXF layers, Markdown headings.
"""

import csv
import importlib
import io
import json
import os
import re
import shlex
import zipfile

KINDS = (".json", ".xlsx", ".csv", ".dxf", ".md")
ROUNDS = 3  # times the model is sent back
SHOWN = 60  # lines in one message
MAX_BYTES = 10_000_000


def base(path):
  """The file name without the word template: deck_TEMPLATE.xlsx -> deck.xlsx."""
  stem, ext = os.path.splitext(os.path.basename(path).lower())
  return re.sub(r"[\W_]*template[\W_]*", "", stem) + ext


def plain(name):
  return re.sub(r"[^a-z0-9]", "", str(name).lower())


def is_any(key):
  """A key such as <case id> stands for whatever names the task uses."""
  return bool(re.fullmatch(r"\s*<.*>\s*", str(key)))


def kind(v):
  if isinstance(v, dict):
    keys = [k for k in v if not k.startswith("_")]
    return "an object" + (f" with keys {', '.join(keys[:12])}" if keys else "")
  if isinstance(v, list):
    return "a list" + (f" of items like {kind(v[0])}" if v else "")
  return "a single value"


def close(key, extra):
  """The name in `extra` that looks like a renamed `key`, or None."""
  k = plain(key)
  for test in (lambda e: plain(e) == k,
               lambda e: len(k) > 2 and (plain(e).startswith(k) or k.startswith(plain(e)))
               and len(plain(e)) > 2):
    hit = [e for e in extra if test(e)]
    if len(hit) == 1:
      return hit[0]
  return None


def compare(want, got, at=""):
  """Lines saying where the JSON value `got` departs from the template `want`."""
  here = at or "the top level"
  if isinstance(want, dict):
    if not isinstance(got, dict):
      return [f"{here}: you wrote {kind(got)} ({json.dumps(got)[:60]}); the"
              f" template shows {kind(want)}"]
    out, asked = [], [k for k in want if not k.startswith("_")]
    free = [k for k in asked if is_any(k)]
    extra = [k for k in got if k not in want]
    for k in asked:
      if k in free:
        continue
      path = f"{at}.{k}" if at else k
      if k in got:
        out += compare(want[k], got[k], path)
      else:
        near = close(k, extra)
        out.append(f"{path}: this key is missing; the template shows {kind(want[k])}"
                   + (f". You wrote {near!r}: use the name {k!r}" if near else ""))
    if free and len(free) == len(asked):
      if not got:
        out.append(f"{here}: empty; the template shows one entry per {free[0]}")
      each = [v for k, v in got.items() if not k.startswith("_")]
      out += alike(want[free[0]], each, f"{at}.{free[0]}" if at else free[0])
    return out
  if isinstance(want, list):
    if not isinstance(got, list):
      return [f"{here}: you wrote {kind(got)}; the template shows {kind(want)}"]
    return alike(want[0], got, f"{at}[]") if want else []
  if isinstance(got, (dict, list)):
    return [f"{here}: you wrote {kind(got)}; the template shows a single value"]
  return []


def alike(want, items, at):
  """compare() for items of one kind, the same finding said once."""
  seen = {}
  for item in items:
    for line in compare(want, item, at):
      # the value differs from item to item, the finding does not
      key = re.sub(r"you wrote (.*?) \(.*?\);", r"you wrote \1;", line)
      seen[key] = seen.get(key, 0) + 1
  return [k + (f" (in {n} of {len(items)} entries)" if len(items) > 1 else "")
          for k, n in seen.items()]


def headings(rows):
  """The heading row: the first of the fullest rows near the top."""
  best = []
  for r in rows[:15]:
    row = [str(c).strip() for c in r if isinstance(c, str) and c.strip()
           and not is_any(c)]
    if len(row) > len(best) and len(row) > 1:
      best = row
  return best


def lacking(want, rows):
  """Headings of `want` that no single one of the top `rows` holds."""
  best = want
  for r in rows[:25]:
    has = {plain(c) for c in r if c is not None}
    miss = [w for w in want if plain(w) not in has]
    if len(miss) < len(best):
      best = miss
  return best


def sheets(data):
  book = importlib.import_module("openpyxl").load_workbook(
      io.BytesIO(data), read_only=True, data_only=True)
  try:
    return {s.title: [list(r) for r in s.iter_rows(max_row=25, values_only=True)]
            for s in book}
  finally:
    book.close()


def layers(data):
  doc = importlib.import_module("ezdxf").read(
      io.StringIO(data.decode("utf-8", "ignore")))
  return {x.dxf.name for x in doc.layers} - {"0", "Defpoints"}


def differences(name, want, got):
  """Lines for one output against its template, both as bytes."""
  ext = os.path.splitext(name)[1].lower()
  text = lambda b: b.decode("utf-8-sig", "replace")
  if ext == ".json":
    try:
      model = json.loads(text(want))
    except ValueError:
      return []  # not a template this can read
    try:
      return compare(model, json.loads(text(got)))
    except ValueError as exc:
      return [f"it is not valid JSON ({exc})"]
  if ext == ".csv":
    head = headings([next(csv.reader(io.StringIO(text(want))), [])])
    miss = lacking(head, list(csv.reader(io.StringIO(text(got))))[:25])
    return [f"column headings missing: {', '.join(miss)}"] if miss else []
  if ext == ".xlsx":
    out, a, b = [], sheets(want), sheets(got)
    by = {plain(k): v for k, v in b.items()}
    for title, rows in a.items():
      if plain(title) not in by:
        out.append(f"sheet {title!r} is missing; the workbook has {', '.join(b)}")
        continue
      miss = lacking(headings(rows), by[plain(title)])
      if miss:
        out.append(f"sheet {title!r}: column headings missing: {', '.join(miss)}")
    return out
  if ext == ".dxf":
    miss = layers(want) - layers(got)
    return [f"layers missing: {', '.join(sorted(miss))}"] if miss else []
  if ext == ".md":
    heads = lambda b: [re.sub(r"^#+\s*", "", x).strip() for x in text(b).splitlines()
                       if x.startswith("#")]
    has = {plain(h) for h in heads(got)}
    # numbering and small wording changes are fine
    miss = [h for h in heads(want)[1:] if "<" not in h and not any(
        plain(re.sub(r"^[\d.]+", "", h)) in x for x in has)]
    return [f"headings missing: {'; '.join(miss)}"] if miss else []
  return []


class Templates:
  """The templates of one session and the rounds spent on them."""

  def __init__(self, session, roots):
    self.session, self.roots = session, roots
    self.files = {}  # base name: (path, bytes)
    self.rounds = 0
    self.found = []  # lines of each look, for the log

  async def start(self):
    """Reads the templates; call before the model does anything."""
    names = " -o ".join(f"-iname '*{k}'" for k in KINDS)
    got = await self.session.exec(
        f"find {self.roots} \\( -name node_modules -o -name .venv -o -name venv"
        " -o -name .git -o -name mcp_servers -o -name .cache -o -name .apps_data"
        " -o -name site-packages -o -path /app/tools -o -path /app/lib \\) -prune"
        f" -o -type f -ipath '*template*' \\( {names} \\) -size -5000k -print"
        " 2>/dev/null | head -40")
    many = {}
    for p in dict.fromkeys(got.get("output", "").splitlines()):  # roots overlap
      if p.startswith("/"):
        many.setdefault(base(p), []).append(p)
    for b, paths in many.items():
      if len(paths) == 1:  # two with one name: no telling which is meant
        self.files[b] = (paths[0], await self.session.read_file(paths[0]))
    if self.files:
      await self.session.log(f"templates: {sorted(p for p, _ in self.files.values())}")

  async def look(self, made):
    """Lines for everything in the files `made` that departs from its template."""
    if not self.files:
      return []
    own = {p for p, _ in self.files.values()}
    parts, zipped = {}, False
    for p in made or []:
      ext = os.path.splitext(p)[1].lower()
      if p in own or p.startswith("/tmp/") or ext not in KINDS + (".zip",):
        continue
      got = await self.session.exec(f"stat -c %s -- {shlex.quote(p)}")
      size = got.get("output", "").strip()
      if not size.isdigit() or int(size) > MAX_BYTES:
        continue
      data = await self.session.read_file(p)
      if ext == ".zip":
        try:
          with zipfile.ZipFile(io.BytesIO(data)) as z:
            for i in z.infolist():
              if base(i.filename) in self.files and i.file_size <= MAX_BYTES:
                zipped = True
                parts[f"{p} > {i.filename}"] = z.read(i)
        except (zipfile.BadZipFile, OSError):
          continue
      elif base(p) in self.files:
        parts[p] = data
    if zipped:  # what is handed in is what counts, not the loose copies
      parts = {k: v for k, v in parts.items() if " > " in k}
    out = []
    for name, data in parts.items():
      name = name.rpartition(" > ")[2]
      path, want = self.files[base(name)]
      try:
        lines = differences(name, want, data)
      except Exception as exc:  # pylint: disable=broad-except
        await self.session.log(f"templates: {name} not compared: {exc}"[:300])
        continue
      lines.sort(key=lambda x: "you wrote" not in x)  # wrong shapes first
      out += [f"{os.path.basename(name)} (template {path}): {x}" for x in lines[:1]]
      out += [f"{os.path.basename(name)}: {x}" for x in lines[1:]]
    self.found.append(out)
    await self.session.log(f"template check {len(self.found)}: {len(out)} mismatch(es)"
                           f" in {len(parts)} file(s)")
    for line in out:
      await self.session.log("template check: " + line[:300])
    return out


def message(lines):
  """What the model is told."""
  more = len(lines) - SHOWN
  return ("You are not finished. These files do not follow the templates the task"
          " supplies. The key names and shapes in a template are part of the"
          " required format:\n- " + "\n- ".join(lines[:SHOWN])
          + (f"\n- and {more} more" if more > 0 else "")
          + "\nCorrect each one now with the exact names and shapes of the template,"
          " with values from your own analysis, not invented ones. Keep any extra"
          " keys you need beside them. Write the files again, and the archive if"
          " they belong in one, then reply with your summary.")
