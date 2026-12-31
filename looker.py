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

"""The view_image tool: looking at a page of a drawing or an image.

serve.py imports this only when VISION is on; finder.py uses Worker and fetch. An image is at the
end of the next request, stays there until the model has written down what it
shows (MAX_SHOWS requests at most), and is never part of the conversation.
"""

import asyncio
import base64
import json
import os
import shlex
import shutil
import sys
import tempfile

import docwork

MAX_IMAGES = int(os.environ.get("MAX_IMAGES", "20"))  # per run
VIEW_EDGE = int(os.environ.get("VIEW_EDGE", "1568"))  # px, longest side
PER_TURN = 6  # images in one request
MAX_SHOWS = 3  # requests that carry the same image
NOTE_CHARS = 60  # shorter text after an image is not a note
SAME = 0.6  # overlap (intersection over union) that makes a view a repeat
RENDER_SEC = 60

READ_PART = 9_000_000  # the evaluator returns at most 10 MB a read
MAX_FILE = 60_000_000

VIEW_TOOL = {
    "type": "function",
    "function": {
        "name": "view_image",
        "description": (
            "Look at a PDF page or an image file. Use it for drawings, plans,"
            " details, charts and scans, whose content text extraction loses."
            " View the whole sheet once, then zoom into regions of a third of it"
            " or less to read small text. Images do not stay in the"
            " conversation: write down what you read, as text or in notes."
            f" At most {MAX_IMAGES} images per task, {PER_TURN}"
            " at a time."),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "page": {"type": "integer", "description": "from 1"},
                "region": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": ("[left, top, right, bottom] as fractions"
                                    " 0 to 1 of the page; omit for all of it"),
                },
                "notes": {
                    "type": "string",
                    "description": (
                        "every value, label and dimension you need from the"
                        " images shown before this call, with their sheet"),
                },
            },
            "required": ["path"],
        },
    },
}


class Worker:
  """One docwork.py process, restarted after a crash or a timeout."""

  def __init__(self):
    self.proc = None
    self.lock = asyncio.Lock()

  async def ask(self, seconds, **request):
    """Sends one request; raises ValueError with the reason when it fails."""
    async with self.lock:
      if self.proc is None or self.proc.returncode is not None:
        self.proc = await asyncio.create_subprocess_exec(
            sys.executable, os.path.abspath(docwork.__file__),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL)
      try:
        self.proc.stdin.write(json.dumps(request).encode() + b"\n")
        await self.proc.stdin.drain()
        line = await asyncio.wait_for(self.proc.stdout.readline(), seconds)
        if not line:
          raise ValueError("the reader crashed on this file")
        reply = json.loads(line)
      except asyncio.TimeoutError:
        await self._kill()
        raise ValueError(f"reading it took over {seconds} s") from None
      except BaseException:  # also a cancel: its answer must not reach another
        await self._kill()
        raise
    if not reply.pop("ok"):
      raise ValueError(reply["error"])
    return reply

  async def _kill(self):
    proc, self.proc = self.proc, None
    if proc is not None and proc.returncode is None:
      try:
        proc.kill()
      except ProcessLookupError:
        pass
      await proc.wait()

  async def close(self):
    await self._kill()


async def fetch(session, path, to):
  """Copies a task file to `to` here, in parts when it is over 10 MB."""
  got = await session.read_result(path)
  if not got.get("ok"):
    raise ValueError(got.get("error") or "cannot be read")
  size = int(got.get("size") or 0)
  if not got.get("truncated"):
    with open(to, "wb") as f:
      f.write(base64.b64decode(got["content_b64"]))
    return
  if size > MAX_FILE:
    raise ValueError(f"over {MAX_FILE // 1_000_000} MB")
  part = f"/tmp/.ple_part_{os.path.basename(to)}"
  try:
    with open(to, "wb") as f:
      for n in range((size + READ_PART - 1) // READ_PART):
        done = await session.exec(
            f"tail -c +{n * READ_PART + 1} -- {shlex.quote(path)}"
            f" | head -c {READ_PART} > {shlex.quote(part)}")
        if done.get("exit_code") not in (0, 141):
          raise ValueError("cannot be read in parts")
        f.write(await session.read_file(part))
      if f.tell() != size:
        raise ValueError("changed while it was read")
  finally:
    await session.exec(f"rm -f {shlex.quote(part)}")


def overlap(a, b):
  """Intersection over union of two regions; None is the whole page."""
  a, b = a or [0, 0, 1, 1], b or [0, 0, 1, 1]
  area = lambda r: max(0, r[2] - r[0]) * max(0, r[3] - r[1])
  both = area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])
  return both / (area(a) + area(b) - both)


class Eyes:
  """view_image for one session."""

  def __init__(self, session):
    self.session = session
    self.dir = tempfile.mkdtemp(prefix="view_")
    self.worker = Worker()
    self.shown = 0
    self.pending = []  # image parts for the next request
    self.shows = 0  # requests that carried them
    self.views = []  # (file and stamp, page, region, image number)
    self.tokens = 0  # about what they cost, on the high side
    self.off = ""  # why no more images can be sent
    self.held = None  # (path, name here) of the last file, for zooming

  async def view(self, args):
    """Draws what the call asks for; returns the tool result text."""
    if self.off:
      return "error: " + self.off
    if self.shown >= MAX_IMAGES:
      return (f"error: the image limit for this task is reached"
              f" ({self.shown} shown); work from what you have seen")
    if self.shows:
      return ("error: the last images are still shown because you have not"
              " written down what they show; do that first, in notes or as text")
    if len(self.pending) >= 2 * PER_TURN:
      return f"error: at most {PER_TURN} images at a time; ask again next turn"
    path = os.path.normpath(
        os.path.join(self.session.workdir, str(args["path"])))
    ext = os.path.splitext(path)[1].lower()
    if ext not in docwork.VIEWABLE:
      return (f"error: view_image opens PDF and image files, not"
              f" {ext or 'this'}; convert it to PDF first, for example with"
              " soffice --headless --convert-to pdf")
    page = int(args.get("page") or 1)
    region = args.get("region") or None
    if region is not None:
      region = [float(v) for v in region]
      if (len(region) != 4 or not all(0 <= v <= 1 for v in region)
          or region[2] - region[0] < 0.005 or region[3] - region[1] < 0.005):
        return ("error: region is [left, top, right, bottom], fractions from 0"
                " to 1 with left < right and top < bottom")
    here = os.path.join(self.dir, "file")
    stamp = await self.session.exec(f"stat -c '%s %Y' -- {shlex.quote(path)}")
    key = (path, stamp.get("output"))
    for k, p, seen, n in self.views:
      if (k, p) == (key, page) and overlap(seen, region) > SAME:
        return (f"error: that is nearly the same view as image {n}; use what you"
                " wrote down from it, or zoom into a region of a third of the"
                " page or less")
    if self.held != key:
      self.held = None
      await fetch(self.session, path, here)
      self.held = key
    out = os.path.join(self.dir, "page.png")
    info = await self.worker.ask(
        RENDER_SEC, op="render", path=here, name=path, page=page,
        region=region, edge=VIEW_EDGE, out=out)
    with open(out, "rb") as f:
      png = f.read()
    self.shown += 1
    self.views.append((key, page, region, self.shown))
    self.tokens += max(1200, info["px"][0] * info["px"][1] // 750)
    what = (f"{os.path.basename(path)} page {page} of {info['pages']}"
            + (f" region {region}" if region else ""))
    self.pending += [
        {"type": "text", "text": f"Image {self.shown}: {what}"},
        {"type": "image_url", "image_url": {
            "url": "data:image/png;base64," + base64.b64encode(png).decode()}},
    ]
    return (f"image {self.shown} of at most {MAX_IMAGES}: {what};"
            f" full page {info['size']}, drawn at"
            f" {info['px'][0]} x {info['px'][1]} px")

  def message(self):
    """The user turn to add to the next request only, or None."""
    if not self.pending:
      return None
    if not self.tokens:  # refused: a note is all there is
      return {"role": "user", "content": self.pending[0]["text"]}
    return {"role": "user", "content": self.pending + [{
        "type": "text", "text": (
            ("You have not written down what these images show. " if self.shows
             else "")
            + "These images do not stay in the conversation. In your next"
            " reply, as text or in the notes of view_image, write down every"
            " value, label and dimension you need from them, with the sheet it"
            " is on, and say what you could not read.")}]}

  def answered(self, turn):
    """Settles the images after a reply: noted, given up, or shown again."""
    if not self.pending:
      return
    said = str(turn.get("content") or "")
    for c in turn.get("tool_calls") or []:
      try:
        said += str(json.loads(c["function"]["arguments"]).get("notes") or "")
      except (KeyError, TypeError, ValueError, AttributeError):
        pass
    self.shows += 1
    if (len(said.strip()) >= NOTE_CHARS or self.shows >= MAX_SHOWS
        or not self.tokens):
      self.clear()

  def clear(self):
    """Drops the images."""
    self.pending, self.tokens, self.shows = [], 0, 0

  def refuse(self, why="images cannot be sent to this model"):
    """No images from now on; the next request says so instead."""
    self.off = why + "; use text extraction"
    self.pending, self.tokens = [{
        "type": "text", "text": "The images could not be shown: " + self.off}], 0

  async def close(self):
    await self.worker.close()
    shutil.rmtree(self.dir, ignore_errors=True)
