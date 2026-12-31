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

"""Draws a page of a task file as a PNG (render), or reads its text (extract).

Runs as its own process, `python docwork.py`, one JSON request per line on stdin
and one JSON answer per line on stdout, so a file that hangs or crashes a parser
costs one request and never the harness.
"""

import csv
import email
import email.policy
import io
import json
import os
import re
import sys
import warnings

IMAGES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif", ".webp")
VIEWABLE = (".pdf",) + IMAGES
TEXTS = (".txt", ".md", ".csv", ".eml")
INDEXABLE = (".pdf", ".docx", ".xlsx", ".xlsm", ".dxf") + TEXTS
MAX_ZOOM = 600 / 72  # a PDF region is drawn at no more than 600 dpi
MAX_PNG = 1_500_000  # bytes
MAX_PIXELS = 300_000_000
CHUNK_CHARS = 1500
TABLE_CHARS = 300_000  # text kept from one spreadsheet or CSV: mostly numbers
FILE_CHARS = 5_000_000
LEADER = " .... "
SHEET_PT = 1100  # a page longer than this is a drawing sheet (over 11 x 15 in)


def _png(img, edge):
  """PNG bytes of `img`, at most `edge` px a side and about MAX_PNG bytes."""
  from PIL import Image  # pylint: disable=g-import-not-at-top
  if max(img.size) > edge:
    img.thumbnail((edge, edge), Image.Resampling.LANCZOS)
  if img.mode != "RGB":
    if "A" in img.getbands() or "transparency" in img.info:
      img = img.convert("RGBA")
      white = Image.new("RGBA", img.size, "white")
      img = Image.alpha_composite(white, img)
    img = img.convert("RGB")
  while True:
    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    if out.tell() > MAX_PNG:  # a photo or a scan: 256 colours are plenty
      out = io.BytesIO()
      img.quantize(256).save(out, "PNG", optimize=True)
    if out.tell() <= MAX_PNG or max(img.size) <= 512:
      return out.getvalue(), img.size
    img = img.resize([max(1, int(s * 0.8)) for s in img.size],
                     Image.Resampling.LANCZOS)


def render(path, name, page=1, region=None, edge=1568):
  """Draws one page, or a region of it.

  Args:
    path: The file on this machine.
    name: Its name in the task; the extension picks the reader.
    page: 1-based page of a PDF, or frame of a multi-page TIFF.
    region: [left, top, right, bottom] as fractions of the page, or None.
    edge: Longest side of the result in pixels.

  Returns:
    (PNG bytes, {"pages", "size", "px"}).
  """
  from PIL import Image  # pylint: disable=g-import-not-at-top
  Image.MAX_IMAGE_PIXELS = MAX_PIXELS
  ext = os.path.splitext(name)[1].lower()
  x0, y0, x1, y1 = region or (0, 0, 1, 1)
  if ext == ".pdf":
    import pymupdf  # pylint: disable=g-import-not-at-top
    with pymupdf.open(path, filetype="pdf") as doc:
      if doc.needs_pass:
        raise ValueError("the PDF is password protected")
      if not 1 <= page <= len(doc):
        raise ValueError(f"page {page} is not in 1..{len(doc)}")
      pg = doc[page - 1]
      r = pg.rect
      clip = pymupdf.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height,
                          r.x0 + x1 * r.width, r.y0 + y1 * r.height)
      zoom = min(MAX_ZOOM, edge / max(clip.width, clip.height))
      pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip,
                          alpha=False, colorspace=pymupdf.csRGB)
      img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
      if max(img.size) > edge:  # rounding out can add a pixel
        img = img.crop((0, 0, min(img.width, edge), min(img.height, edge)))
      info = {"pages": len(doc),
              "size": f"{r.width / 72:.1f} x {r.height / 72:.1f} in"}
  elif ext in IMAGES:
    with Image.open(path) as src:
      frames = getattr(src, "n_frames", 1)
      if not 1 <= page <= frames:
        raise ValueError(f"page {page} is not in 1..{frames}")
      src.seek(page - 1)
      w, h = src.size
      if w * h > MAX_PIXELS:
        raise ValueError(f"the image is too large ({w} x {h} px)")
      box = (int(x0 * w), int(y0 * h), max(int(x0 * w) + 1, round(x1 * w)),
             max(int(y0 * h) + 1, round(y1 * h)))
      img = src.crop(box)
    info = {"pages": frames, "size": f"{w} x {h} px"}
  else:
    raise ValueError(f"cannot draw a {ext or 'nameless'} file")
  data, px = _png(img, edge)
  return data, {**info, "px": list(px)}


def _split(loc, text):
  """[(loc, piece)] of at most about CHUNK_CHARS, cut between lines."""
  text = re.sub(r"[ \t\u00a0]+", " ", text)
  text = re.sub(r"(?:\. ?){4,}", LEADER, text)  # dotted lines in a contents list
  text = re.sub(r"\s*\n\s*", "\n", text).strip()
  out, piece = [], ""
  for line in text.split("\n"):
    while len(line) > 2 * CHUNK_CHARS:  # one endless line
      if piece:
        out.append((loc, piece))
        piece = ""
      out.append((loc, line[:CHUNK_CHARS]))
      line = line[CHUNK_CHARS:]
    if piece and len(piece) + len(line) > CHUNK_CHARS:
      out.append((loc, piece))
      piece = ""
    piece += ("\n" if piece else "") + line
  if piece:
    out.append((loc, piece))
  return out


def _pdf(path):
  import pymupdf  # pylint: disable=g-import-not-at-top
  out, blank, sheets = [], [], []
  with pymupdf.open(path, filetype="pdf") as doc:
    if doc.needs_pass:
      raise ValueError("password protected")
    for n, page in enumerate(doc, 1):
      got = _split(f"p.{n}", page.get_text())
      out += got
      if sum(len(t) for _, t in got) < 20:
        blank.append(n)
      elif max(page.rect.width, page.rect.height) > SHEET_PT:
        sheets.append(n)
  return out, blank, sheets


def _docx(path):
  import docx  # pylint: disable=g-import-not-at-top
  out, head, body = [], "start", []
  for block in docx.Document(path).iter_inner_content():
    if hasattr(block, "rows"):
      for row in block.rows:
        cells = []
        for c in row.cells:  # a merged cell repeats
          if not cells or cells[-1] != c.text:
            cells.append(c.text)
        body.append(" | ".join(cells))
      continue
    style = (block.style.name if block.style is not None else "") or ""
    if style.startswith(("Heading", "Title")) and block.text.strip():
      out += _split(head, "\n".join(body))
      head, body = "under " + repr(block.text.strip()[:60]), []
    body.append(block.text)
  return out + _split(head, "\n".join(body)), []


def _xlsx(path):
  import openpyxl  # pylint: disable=g-import-not-at-top
  out, room = [], TABLE_CHARS
  # opened here: openpyxl refuses a path without its usual extension
  with open(path, "rb") as src:
    book = openpyxl.load_workbook(src, read_only=True, data_only=True)
    for sheet in book.worksheets:
      rows, first = [], 1
      for n, row in enumerate(sheet.iter_rows(values_only=True), 1):
        line = " | ".join(str(v) for v in row if v is not None)
        if not line:
          continue
        if rows and sum(map(len, rows)) + len(line) > CHUNK_CHARS:
          out += _split(f"sheet {sheet.title!r} from row {first}",
                        "\n".join(rows))
          rows = []
        if not rows:
          first = n
        rows.append(line)
        room -= len(line)
        if room < 0:
          break
      out += _split(f"sheet {sheet.title!r} from row {first}", "\n".join(rows))
      if room < 0:
        break
  return out, []


def _dxf(path):
  import ezdxf  # pylint: disable=g-import-not-at-top
  from ezdxf import recover  # pylint: disable=g-import-not-at-top
  try:
    doc = ezdxf.readfile(path)
  except ezdxf.DXFError:
    doc, _ = recover.readfile(path)
  by = {}

  def take(where, e):
    kind = e.dxftype()
    if kind in ("TEXT", "ATTRIB", "ATTDEF"):
      text = e.plain_text() if kind == "TEXT" else e.dxf.get("text", "")
    elif kind == "MTEXT":
      text = e.plain_text()
    elif kind == "DIMENSION":
      text = e.dxf.get("text", "")
      text = "" if text in ("", "<>") else text
    else:
      text = ""
      for a in getattr(e, "attribs", None) or []:
        take(where, a)
    if text.strip():
      by.setdefault((where, e.dxf.get("layer", "0")), []).append(text.strip())

  for layout in doc.layouts:
    for e in layout:
      take(layout.name, e)
  for block in doc.blocks:
    if not block.name.startswith("*"):
      for e in block:
        take("block " + block.name, e)
  out = []
  for (where, layer), texts in by.items():
    out += _split(f"{where}, layer {layer}", "\n".join(texts))
  return out, []


def _decode(data):
  if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
    return data.decode("utf-16", "replace")
  try:
    return data.decode("utf-8-sig")
  except UnicodeDecodeError:
    return data.decode("cp1252", "replace")


def _text(path, ext):
  """Text, CSV or e-mail."""
  with open(path, "rb") as f:
    data = f.read(FILE_CHARS)
  if ext == ".eml":
    msg = email.message_from_bytes(data, policy=email.policy.default)
    parts = [f"{k}: {msg[k]}" for k in ("From", "To", "Cc", "Date", "Subject")
             if msg[k]]
    body = msg.get_body(("plain", "html"))
    if body is not None:
      text = body.get_content()
      if body.get_content_type() == "text/html":
        text = re.sub(r"<[^>]+>", " ", text)
      parts.append(text)
    parts += [f"attachment: {a.get_filename()}" for a in msg.iter_attachments()]
    return _split("message", "\n".join(parts)), []
  text = _decode(data)
  if ext == ".csv":
    rows = csv.reader(io.StringIO(text[:TABLE_CHARS], newline=""))
    lines = [" | ".join(c for c in r if c) for r in rows]
  else:
    lines = text.splitlines()
  out, piece, first = [], [], 1
  for n, line in enumerate(lines, 1):
    if piece and sum(map(len, piece)) + len(line) > CHUNK_CHARS:
      out += _split(f"line {first}", "\n".join(piece))
      piece = []
    if not piece:
      first = n
    piece.append(line)
  return out + _split(f"line {first}", "\n".join(piece)), []


def extract(path, name):
  """([(place, text)], [pages without text], [drawing sheets with text])."""
  ext = os.path.splitext(name)[1].lower()
  sheets = []
  with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    if ext == ".pdf":
      chunks, blank, sheets = _pdf(path)
    elif ext in TEXTS:
      chunks, blank = _text(path, ext)
    else:
      chunks, blank = {".docx": _docx, ".xlsx": _xlsx,
                       ".xlsm": _xlsx, ".dxf": _dxf}[ext](path)
  room, kept = FILE_CHARS, []
  for loc, text in chunks:
    room -= len(text)
    if room < 0:
      break
    kept.append((loc, text))
  return kept, blank, sheets


def main():
  """Answers requests until stdin closes. Results go to files, not the pipe."""
  answers = os.fdopen(os.dup(1), "w", encoding="utf-8")
  os.dup2(2, 1)  # a library that prints must not break the protocol
  for line in sys.stdin:
    req = json.loads(line)
    try:
      if req["op"] == "render":
        data, info = render(req["path"], req["name"], req["page"],
                            req["region"], req["edge"])
        with open(req["out"], "wb") as f:
          f.write(data)
        reply = {"ok": True, **info}
      else:
        chunks, blank, sheets = extract(req["path"], req["name"])
        with open(req["out"], "w", encoding="utf-8", errors="replace") as f:
          json.dump(chunks, f)
        reply = {"ok": True, "blank": blank, "sheets": sheets}
    except Exception as exc:  # pylint: disable=broad-except
      text = re.sub(r"\s+", " ", str(exc)).replace(req["path"], "the file")
      reply = {"ok": False, "error": f"{type(exc).__name__}: {text}"[:200]}
    answers.write(json.dumps(reply) + "\n")
    answers.flush()


if __name__ == "__main__":
  main()
