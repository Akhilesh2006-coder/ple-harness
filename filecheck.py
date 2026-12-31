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

"""Does a deliverable open in a standard reader for its format?

Runs in the harness process, not the task container: many containers lack
ezdxf or pypdf. problems() never raises; what it cannot judge it leaves out.
"""

import importlib
import io
import logging
import os
import re
import tempfile
import warnings
import zipfile

EXTENSIONS = (".docx", ".dxf", ".xlsx", ".zip", ".pdf")
logging.getLogger("pypdf").setLevel(logging.CRITICAL)  # it logs what it raises

MAX_DEPTH = 3  # zips inside zips
MAX_UNPACKED = 200 << 20  # bytes one zip may expand to before it is left alone
ERROR_CHARS = 140
SHOWN = 4  # distinct errors one message names; the rest are counted


def _dxf(data):
  ezdxf = importlib.import_module("ezdxf")
  fd, path = tempfile.mkstemp(suffix=".dxf")
  try:
    with os.fdopen(fd, "wb") as f:
      f.write(data)
    ezdxf.readfile(path)
  except OSError as exc:  # its message names our temporary file
    raise ValueError(str(exc).replace(path, "this file")) from exc
  finally:
    os.unlink(path)


def _docx(data):
  doc = importlib.import_module("docx").Document(io.BytesIO(data))
  for _ in doc.iter_inner_content():  # a missing body only shows when read
    pass


def _xlsx(data):
  book = importlib.import_module("openpyxl").load_workbook(io.BytesIO(data))
  if not book.sheetnames:
    raise ValueError("the workbook has no sheets")


def _pdf(data):
  reader = importlib.import_module("pypdf").PdfReader(io.BytesIO(data))
  if reader.is_encrypted:
    return
  if not len(reader.pages):
    raise ValueError("the PDF has no pages")
  for page in reader.pages:
    page.get_contents()


READERS = {".docx": _docx, ".dxf": _dxf, ".xlsx": _xlsx, ".pdf": _pdf}


def problems(name, data, depth=0):
  """Returns [(name, error)] for `data`, looking inside zip files.

  Args:
    name: Path of the file; its extension picks the reader.
    data: The file's bytes.
    depth: How many zips it is already inside.
  """
  ext = os.path.splitext(name)[1].lower()
  if ext not in EXTENSIONS:
    return []
  try:
    with warnings.catch_warnings():
      warnings.simplefilter("ignore")
      if ext != ".zip":
        READERS[ext](data)
        return []
      with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(i.file_size for i in z.infolist()) > MAX_UNPACKED:
          return []
        if any(i.flag_bits & 1 for i in z.infolist()):  # password protected
          return []
        corrupt = z.testzip()
        if corrupt:
          raise ValueError(f"{corrupt} is corrupt inside it")
        if not z.namelist():
          raise ValueError("the zip is empty")
        found = []
        for i in z.infolist():
          if depth < MAX_DEPTH and not i.is_dir():
            found += problems(f"{name} > {i.filename}", z.read(i), depth + 1)
        return found
  except (ImportError, MemoryError):  # our fault, not the file's
    return []
  except Exception as exc:  # pylint: disable=broad-except
    text = re.sub(r"\s+", " ", str(exc)).strip() or "unreadable"
    return [(name, f"{type(exc).__name__}: {text}"[:ERROR_CHARS])]


# What a program leaves when its own substitution did not run. LaTeX groups such
# as _{max} or \text{a} are not that: a format or a snake_case name is needed.
UNFILLED = re.compile(
    r"\$?\{[A-Za-z_][\w.\[\]'\"]*(?:![rs])?:[<>^+]?[\d,]*(?:\.\d+)?[a-z%]?(?<!:)\}"
    r"|(?<![\\^_\w}])\$?\{[a-z][a-z0-9]*(?:_[a-z0-9]+)+\}"
    r"|\{\{ ?[A-Za-z_][\w.]* ?\}\}|%\([a-z_]\w*\)[\d.]*[sdf]"
    r"|\[(?:insert|enter|your)\b[^\]\n]{2,60}\]|\blorem ipsum\b", re.I)
FILLABLE = (".docx", ".xlsx", ".pdf", ".md", ".txt", ".csv", ".html")


def _words(ext, data):
  """The text a reader of the file sees."""
  if ext == ".docx":
    doc = importlib.import_module("docx").Document(io.BytesIO(data))
    return "\n".join([p.text for p in doc.paragraphs] + [
        c.text for t in doc.tables for r in t.rows for c in r.cells])
  if ext == ".xlsx":
    book = importlib.import_module("openpyxl").load_workbook(
        io.BytesIO(data), read_only=True)
    return "\n".join(v for s in book for r in s.iter_rows(values_only=True)
                     for v in r if isinstance(v, str) and v[:1] != "=")
  if ext == ".pdf":
    pages = importlib.import_module("pypdf").PdfReader(io.BytesIO(data)).pages
    return "\n".join(p.extract_text() or "" for p in pages)
  text = data.decode("utf-8", "replace")
  # code shown as code may hold such names on purpose
  return re.sub(r"(?s)```.*?```|`[^`\n]*`", " ", text)


def unfilled(name, data, depth=0):
  """[(name, placeholder)] still standing in the text; never raises."""
  ext = os.path.splitext(name)[1].lower()
  try:
    with warnings.catch_warnings():
      warnings.simplefilter("ignore")
      if ext == ".zip" and depth < MAX_DEPTH:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
          if sum(i.file_size for i in z.infolist()) > MAX_UNPACKED:
            return []
          return [x for i in z.infolist() if not i.is_dir()
                  for x in unfilled(f"{name} > {i.filename}", z.read(i), depth + 1)]
      if ext not in FILLABLE:
        return []
      found = [m.group(0) for m in UNFILLED.finditer(_words(ext, data))]
      return [(name, x) for x in dict.fromkeys(found)]
  except Exception:  # pylint: disable=broad-except
    return []  # problems() reports what does not open


def message(bad):
  """The note for the model: each error once, with the files that have it."""
  groups = {}
  for name, error in bad:
    groups.setdefault(error, []).append(name)
  lines = []
  for error, names in list(groups.items())[:SHOWN]:
    # files of one zip share its path; say it once
    head = names[0].rpartition(" > ")[0]
    rest = [n[len(head) + 3:] if head and n.startswith(head + " > ") else n
            for n in names[1:6]]
    more = f" and {len(names) - 6} more" if len(names) > 6 else ""
    lines.append(f"- {', '.join(names[:1] + rest)}{more}: {error}")
  if len(groups) > SHOWN:
    lines.append(f"- and {len(groups) - SHOWN} other error(s)")
  return ("These files do not open in a standard reader, so nobody can use"
          " them:\n" + "\n".join(lines) + "\nFix only these, keeping your"
          " values, with the format's library (python-docx, ezdxf,"
          " openpyxl), not as text;"
          " then open each to confirm. Ignore any that is not a deliverable.\n")
