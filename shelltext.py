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
"""Keeps bash from eating the text in a script the model passes to it.

serve.py imports this only when SHELL_TEXT is on. In python3 -c "...", in other
double quotes and in a heredoc with a bare EOF, bash replaces "$395,000" by
"95,000", "$0.35" by "/usr/bin/bash.35" and "$S_{DS}" by "{DS}", and the damaged
text goes into the deliverable with exit code 0. protect() puts a backslash
before such a "$" when bash has nothing to put in its place, so a real variable
still works.
"""

import re

import taskbridge

NOTE = (
    "\n[harness: put a backslash before {n} \"$\" or \"`\" in this command, such"
    " as {what}: inside double quotes or an unquoted heredoc bash would have"
    " replaced them. For text with \"$\" use <<'EOF'.]")
# interpreters whose program text has no use for the shell's variables
CODE = re.compile(r"\b(?:python[\d.]*|node|perl|ruby)\s+(?:-\w+\s+)*-(?:c|e)\s*$")
HEREDOC = re.compile(r"<<(-?)[ \t]*(\\?)(['\"]?)([A-Za-z_]\w*)\3")
SHELL = re.compile(r"\b(?:ba|z|da)?sh\b")
NAMES = re.compile(
    r"(?:^|[\s;&|(])(\w+)\+?=|\bfor\s+(\w+)|\b(?:read|local|declare|export"
    r"|typeset|readonly|mapfile|readarray|getopts)\b([^;\n|&]*)|\bprintf\s+-v\s+(\w+)")
# what bash itself sets, should the container not tell
OWN = {"_", "PATH", "HOME", "PWD", "OLDPWD", "USER", "SHELL", "LANG", "TERM",
       "TMPDIR", "HOSTNAME", "RANDOM", "SECONDS", "LINENO", "BASH", "IFS",
       "PPID", "UID", "EUID", "PIPESTATUS", "BASH_VERSION", "BASHPID",
       "SHLVL", "REPLY", "OPTARG", "OPTIND", "EPOCHSECONDS", "FUNCNAME",
       "BASH_SOURCE", "BASH_REMATCH", "DIRSTACK", "GROUPS", "HOSTTYPE"}


def _skip(text, i):
  """Index after the $(...) whose "(" is at `i`, quotes inside it respected."""
  depth, quote = 0, ""
  while i < len(text):
    c = text[i]
    if c == "\\" and quote != "'":
      i += 1
    elif quote:
      quote = "" if c == quote else quote
    elif c in "'\"":
      quote = c
    elif c == "(":
      depth += 1
    elif c == ")":
      depth -= 1
      if not depth:
        return i + 1
    i += 1
  return i


def _parts(text):
  """[(kind, start, end)] of a command: "plain", "code", "quote" or "here".

  "here" is the body of a heredoc that bash expands; what is in single quotes,
  in a comment or in a quoted heredoc belongs to no part.
  """
  out, i, start, pending = [], 0, 0, []

  def plain(end):
    if end > start:
      out.append(("plain", start, end))

  while i < len(text):
    c = text[i]
    if c == "\\":
      i += 2
    elif c == "'":
      plain(i)
      # $'...' knows backslashes, '...' does not
      m = re.compile(r"(?:[^'\\]|\\.)*'" if text[i - 1:i] == "$" else r"[^']*'",
                     re.S).match(text, i + 1)
      i = start = m.end() if m else len(text)
    elif c == '"':
      plain(i)
      code = CODE.search(text[start:i][-80:]) is not None
      n = i + 1
      while n < len(text) and text[n] != '"':
        if text[n] == "\\":
          n += 2
        elif not code and text.startswith("$(", n):
          n = _skip(text, n + 1)
        else:
          n += 1
      out.append(("code" if code else "quote", i + 1, min(n, len(text))))
      i = start = min(n + 1, len(text))
    elif c == "#" and (not i or text[i - 1] in " \t\n;"):
      plain(i)
      i = text.find("\n", i)
      i = start = i if i >= 0 else len(text)
    elif c == "<" and text.startswith("<<<", i):
      i += 3
    elif c == "<" and HEREDOC.match(text, i):
      m = HEREDOC.match(text, i)
      pending.append((m[1], bool(m[2] or m[3]), m[4]))
      i = m.end()
    elif c == "\n" and pending:
      line = text[text.rfind("\n", 0, i) + 1:i]
      plain(i)
      i += 1
      for tab, quoted, word in pending:
        end = re.compile(("^\\t*" if tab else "^") + word + "$", re.M).search(text, i)
        stop = end.start() if end else len(text)
        if not quoted:
          out.append(("shell" if SHELL.search(re.sub(r"<<.*?\w+", "", line)) or
                      text.startswith("#!", i) else "here", i, stop))
        i = end.end() if end else len(text)
      pending, start = [], i
    else:
      i += 1
  plain(len(text))
  return out


def suspects(command):
  """Whether protect() could change anything; cheap."""
  return bool(re.search(r"[$`]", command)) and bool(
      re.search(r"[\"]|<<", command))


def protect(command, known=()):
  """Escapes what bash would replace by nothing or by something unmeant.

  Args:
    command: The model's bash command.
    known: Names of the variables that are set in the container's shell.

  Returns:
    (command, [what was protected, as the model wrote it])
  """
  parts = _parts(command)
  top = " ".join(command[a:b] for k, a, b in parts if k == "plain")
  # $1 means something in a function or after `set --`
  args = not re.search(r"\w\s*\(\)\s*[{(\n]|\bfunction\s+\w|\bset\s+--|\bshift\b", top)
  # a sourced file or eval may set any name
  free = known and not re.search(r"(?:^|[\s;&|(])(?:source|\.|eval)\s", top)
  names = OWN | set(known)
  for m in NAMES.finditer(top):
    names.update(re.findall(r"\w+", " ".join(x for x in m.groups() if x)))
  spots, what = [], []
  for kind, a, b in parts:
    if kind in ("plain", "shell"):
      continue
    text, i = command[a:b], 0
    while i < len(text):
      c = text[i]
      if c == "\\":
        i += 2
        continue
      if c == "`" and kind == "code":
        spots.append(a + i)
        what.append("`")
      if c != "$":
        i += 1
        continue
      rest, hit = text[i + 1:], 0
      if re.match(r"\d", rest):
        hit = args
      elif rest[:1] == "$":
        hit = 2 if kind == "code" else 0
      elif re.match(r"\((?:\d|\\)", rest):
        hit = kind != "quote"  # "$(31 ft" is no command
      elif rest[:1] == "(":
        i = i + 1 if kind == "code" else _skip(text, i + 1)
        continue
      elif kind != "quote" and free:
        m = re.match(r"\{?([A-Za-z_]\w*)", rest)
        hit = bool(m) and m[1] not in names
      if hit:
        spots += [a + i] + ([a + i + 1] if hit == 2 else [])
        what.append(re.match(r"\$+\{?[\w.,]*\}?", text[i:])[0][:24])
      i += 1 + (hit == 2)
  for at in reversed(spots):
    command = command[:at] + "\\" + command[at:]
  return command, what


class Guard:
  """protect() with the names the container's shell knows."""

  def __init__(self, session):
    self.session, self.known, self.count = session, None, 0

  async def before(self, command):
    """(The command to run, the note for its result or an empty string)."""
    if not isinstance(command, str) or not suspects(command):
      return command, ""
    if self.known is None:
      self.known = set()  # then only "$" before a digit is certain
      try:
        got = await self.session.exec("compgen -v")
        if not got.get("exit_code"):
          self.known = set(re.findall(r"(?m)^\w+$", got.get("output", "")))
      except (taskbridge.TaskError, RuntimeError, ValueError, OSError):
        pass
    safe, what = protect(command, self.known)
    if not what:
      return command, ""
    self.count += len(what)
    await self.session.log(f"shell text: protected {what[:6]}")
    return safe, NOTE.format(n=len(what), what=", ".join(
        dict.fromkeys(what[:4])))
