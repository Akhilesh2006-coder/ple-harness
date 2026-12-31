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

"""Compaction: one large cut of old tool results when the context gets long.

serve.py imports this only when CONTEXT or BUDGET is on. BUDGET uses condense():
a fresh, short conversation for the last calls. Any change to an old message ends
the cached prefix there, so nothing is touched until the context reaches
COMPACT_AT, and then as much as possible is cut at once. The full text of each
cut result goes to a file in the task container first.
"""

import json
import os

COMPACT_AT = int(os.environ.get("COMPACT_AT", "120000"))  # tokens
KEEP_RECENT = 0.3  # share of COMPACT_AT at the end that is left alone
CUT_OVER = 1500  # characters; shorter results stay whole
HEAD, TAIL = 500, 300  # characters kept of a longer one
MIN_SAVED = 0.25  # a smaller saving is not worth losing the cached prefix
FOLDER = "/tmp/earlier_output"
MARK = "[... cut to save context; "


def size(messages):
  return len(json.dumps(messages))


class Compactor:
  """Decides when to compact one conversation, and does it."""

  def __init__(self, session):
    self.session = session
    self.saved = 0  # files written
    self.wait = COMPACT_AT  # tokens at which it is tried (again)

  async def step(self, messages, tokens):
    """Compacts `messages` in place when due.

    Args:
      messages: The conversation.
      tokens: Its size at the last call, as the endpoint counted it.

    Returns:
      The estimated new size in tokens, or None when nothing was changed.
    """
    if tokens < self.wait:
      return None
    before = size(messages)
    rate = tokens / before
    room, first = COMPACT_AT * KEEP_RECENT / rate, len(messages)
    while first > 0 and room > 0:
      first -= 1
      room -= size(messages[first])
    old = [m for m in messages[:first]
           if m["role"] == "tool" and isinstance(m["content"], str)
           and len(m["content"]) > CUT_OVER and MARK not in m["content"]]
    gain = sum(len(json.dumps(m["content"])) - HEAD - TAIL - 120 for m in old)
    if gain < MIN_SAVED * before:
      self.wait = tokens + COMPACT_AT // 6
      await self.session.log(f"context: {tokens} tokens, too little to cut")
      return None
    for m in old:
      text = m["content"]
      path = f"{FOLDER}/{self.saved + 1}.txt"
      try:
        await self.session.write_file(path, text.encode("utf-8", "replace"))
        self.saved += 1
        where = "all of it: " + path
      except Exception as exc:  # pylint: disable=broad-except
        if type(exc).__name__ == "Cancelled":
          raise
        where = "run the tool again if needed"
      m["content"] = f"{text[:HEAD]}\n{MARK}{where}]\n{text[-TAIL:]}"
    after = int(size(messages) * rate)
    self.wait = max(COMPACT_AT, after + COMPACT_AT // 6)
    await self.session.log(f"context: {tokens} tokens, cut {len(old)} old tool"
                           f" results, now about {after}")
    return after


NOTE_CHARS = 8000  # of the model's own words, newest first
RESULT_CHARS = 3000  # of each tool result kept


def words(message):
  """What an assistant turn says in its own words, image notes included."""
  out = [message["content"]] if isinstance(message.get("content"), str) else []
  for c in message.get("tool_calls") or []:
    try:
      note = json.loads(c["function"]["arguments"]).get("notes")
    except (KeyError, TypeError, ValueError, AttributeError):
      note = None
    if note:
      out.append(str(note))
  return "\n".join(x for x in out if x)


async def condense(session, messages, chars):
  """Shortens `messages` in place to the task, notes and the last exchanges.

  Whole exchanges are dropped, so every tool result keeps its call. The full
  conversation goes to a file in the task container first.

  Args:
    session: The task session.
    messages: The conversation; its first two messages are system and task.
    chars: About how many characters of the newest exchanges to keep.
  """
  path = FOLDER + "/conversation.txt"
  lines = []
  for m in messages[2:]:
    body = m["content"] if isinstance(m.get("content"), str) else ""
    calls = [c["function"]["arguments"] for c in m.get("tool_calls") or []]
    lines.append(f"## {m['role']}\n" + "\n".join([body] + calls))
  try:
    await session.write_file(
        path, "\n\n".join(lines).encode("utf-8", "replace")[-9_000_000:])
    where = f" All of it is in {path}; search it with grep if you need a detail."
  except Exception as exc:  # pylint: disable=broad-except
    if type(exc).__name__ == "Cancelled":
      raise
    where = ""
  first = len(messages)
  room = chars
  for n in range(len(messages) - 1, 1, -1):
    m = messages[n]
    room -= min(size(m), RESULT_CHARS + 300) if m["role"] == "tool" else size(m)
    if room < 0 and first < len(messages):
      break
    if m["role"] != "tool":  # an exchange starts here
      first = n
  tail = []
  for m in messages[first:]:
    if m["role"] == "tool" and len(m["content"]) > RESULT_CHARS:
      m = {**m, "content": m["content"][:RESULT_CHARS * 2 // 3] + "\n[... cut]\n"
                           + m["content"][-RESULT_CHARS // 3:]}
    tail.append(m)
  notes = "\n".join(filter(None, (
      words(m) for m in messages[2:first] if m["role"] == "assistant")))
  head = {"role": "user", "content": (
      "The conversation so far was shortened to save tokens; your files are as"
      f" you left them.{where}"
      + (f"\nYour notes:\n{notes[-NOTE_CHARS:]}" if notes else ""))}
  messages[2:] = [head] + tail
