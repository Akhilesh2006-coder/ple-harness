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

"""A finish needs measured results, not claimed ones.

serve.py imports this only when VERIFY is on. At the first finish the model is
asked for a check that opens the final files and prints MEASURED lines. Proof
watches the commands that follow and says what is still missing.
"""

import os
import re
import shlex

import taskbridge

KINDS = (".zip", ".xlsx", ".docx", ".pptx", ".pdf", ".csv", ".ifc", ".dxf",
         ".md", ".json", ".txt")
MARKER = "/tmp/.ple_measured"
LINE = re.compile(r"^\s*MEASURED\b.*$", re.M)
FAILED = re.compile(r"\bFAIL(?:ED|S)?\b\W*$", re.I)
SCRIPT = re.compile(r"[\w./~-]+\.(?:py|sh|js|rb|pl)\b")

TEXT = (
    "Before you finish, prove your work. A plan, a constant in your script or a"
    " clean file format proves nothing about the result. Write and run a check"
    " that opens each final deliverable at its final path (if it is a script,"
    " run it and open what it writes) and reads the values back out of it."
    " Print one line for every hard limit the task or its codes set, and for"
    " every key result you report:\n"
    "MEASURED | what | value read from the file | limit or value from the"
    " source | PASS or FAIL\n"
    "Include overall sizes, units and totals compared with the source, which"
    " shows an error of a factor of 10 or 1000, and count violations over all"
    " elements or rows, not a sample. If a line fails, correct the deliverable"
    " and run the check again; a design that breaks one hard limit is worse"
    " than a conservative one. After any later change, run it again. Then reply"
    " with your full summary: every deliverable, where it is, the key results,"
    " and the measured values. Write \"not checked\" for anything you did not"
    " measure, never pass.")


class Proof:
  """What the commands since the first finish have shown."""

  def __init__(self, session):
    self.session = session
    self.names = []  # base names of the files this run made
    self.lines = []  # MEASURED lines of the last check that counts
    self.blind = False  # a check printed lines but opened no deliverable
    self.asked = False

  def ask(self, made):
    self.asked = True
    self.expect(made)

  def expect(self, made):
    self.names = [os.path.basename(p) for p in made or []
                  if p.lower().endswith(KINDS)]

  async def _text(self, command):
    """A command with the text of the scripts it runs."""
    text = command
    for path in list(dict.fromkeys(SCRIPT.findall(command)))[:3]:
      at = os.path.normpath(os.path.join(self.session.workdir, path))
      try:
        text += (await self.session.read_file(at)).decode("utf-8", "replace")
      except (taskbridge.TaskError, ValueError, OSError):
        pass  # not there: the command changed folder, or it is part of a name
    return text

  async def _opens(self, command):
    """Whether a command, or a script it runs, refers to a deliverable."""
    self.source = text = await self._text(command)
    ends = {os.path.splitext(n)[1].lower() for n in self.names}
    return not self.names or any(n in text for n in self.names) or any(
        re.search(re.escape(e) + r"\b", text.lower()) for e in ends)

  async def observe(self, command, result):
    """Looks at one bash call after the first finish."""
    if not self.asked or not result.startswith("exit code 0"):
      return
    lines = [x.strip() for x in LINE.findall(result) if re.search(r"\d", x)]
    bare = re.sub(r"'[^']*'|\"[^\"]*\"", "", command)
    if not lines or re.match(r"\s*(echo|printf|cat)\b[^|;&\n]*$", bare):
      return
    if not await self._opens(command):
      self.blind = True
      return
    self.lines, self.blind = lines, False
    await self.session.exec(f"touch {MARKER}")

  async def missing(self, roots):
    """One sentence on what is not proven, or an empty string."""
    if not self.lines:
      return ("The check you ran does not open any final deliverable, so its"
              " results prove nothing." if self.blind else
              "No command has printed MEASURED lines read from the final"
              " deliverables.")
    failed = [x for x in self.lines if FAILED.search(x)]
    if failed:
      return "Your own check still fails:\n" + "\n".join(
          x[:200] for x in failed[:6]) + "\n"
    kinds = " -o ".join(f"-name '*{k}'" for k in KINDS)
    got = await self.session.exec(
        f"test -e {MARKER} || exit 9; find {roots} -newer {MARKER} -type f"
        f" \\( {kinds} \\) -not -path '*/.*' 2>/dev/null | head -200")
    if got.get("exit_code") == 9:
      return ""
    late = [os.path.basename(p) for p in got.get("output", "").splitlines()
            if os.path.basename(p) in self.names]
    if late:
      return ("Changed after your last check: "
              + ", ".join(shlex.quote(n) for n in late[:6]) + ".")
    return ""
