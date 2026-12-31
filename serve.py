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

"""A minimal harness: one model, three tools, one loop.

The model gets the task and three tools that act in the task container. Each
tool call runs there and its result goes back to the model, until the model
answers without calling a tool. That answer is the final message.
"""

import asyncio
import json
import os
import re
import shlex
import time

import openai
import taskbridge

# Additions to the original harness. Each is off unless set to "1", and with all
# of them off every request is the one the original sends.
def on(name):
  return os.environ.get(name, "0") == "1"


STOP_GUARD = on("STOP_GUARD")  # no finish while a deliverable is missing or broken
KEEPER = on("KEEPER")  # keeps the best version of each deliverable
BUDGET = on("BUDGET")  # hard stop at TOKEN_CEILING
# Input tokens not read from the cache, plus output tokens, of one task.
TOKEN_CEILING = int(os.environ.get("TOKEN_CEILING", "700000"))
FORMATS = on("FORMATS")  # library rule in the prompt, and a check that files open
VISION = on("VISION")  # the view_image tool
INDEX = on("INDEX")  # the clause_search tool
CONTEXT = on("CONTEXT")  # one cut of old tool results at COMPACT_AT tokens
VERIFY = on("VERIFY")  # no finish on claimed results: they are measured
REVIEWER = on("REVIEWER")  # a second reader looks for what the draft missed
REGISTER = on("REGISTER")  # a scored requirement list is compared with its sources
VALUES = on("VALUES")  # REGISTER also compares each value with its clause
TEMPLATE_CHECK = on("TEMPLATE_CHECK")  # outputs follow the supplied templates
CLASH_CHECK = on("CLASH_CHECK")  # IFC solids are tested for overlap
ROUND_SEC = 300  # working time credited once to each round of those two
SHELL_TEXT = on("SHELL_TEXT")  # "$395,000" survives bash
CLAIMS = on("CLAIMS")  # VERIFY that reads the numbers; turns VERIFY on
VERIFY = VERIFY or CLAIMS
if REVIEWER:
  import review  # pylint: disable=g-import-not-at-top
if REGISTER:
  import register  # pylint: disable=g-import-not-at-top
if VERIFY:
  import verify  # pylint: disable=g-import-not-at-top
if CLAIMS:
  import claims  # pylint: disable=g-import-not-at-top
if TEMPLATE_CHECK:
  import shapes  # pylint: disable=g-import-not-at-top
if CLASH_CHECK:
  import clashes  # pylint: disable=g-import-not-at-top
if SHELL_TEXT:
  import shelltext  # pylint: disable=g-import-not-at-top
if INDEX or REVIEWER or REGISTER or CLAIMS:
  import finder  # pylint: disable=g-import-not-at-top
if CONTEXT or BUDGET:
  import context  # pylint: disable=g-import-not-at-top
if VISION:
  import looker  # pylint: disable=g-import-not-at-top
if STOP_GUARD or KEEPER or FORMATS:
  import keeper  # pylint: disable=g-import-not-at-top

MODEL = os.environ["MODEL_NAME"]
# The model's highest reasoning level: max for Claude, GLM, GPT-6 and
# DeepSeek-V4, high for the others (Gemini refuses max). REASONING_EFFORT
# overrides it.
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max" if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS) else "high"
)

# --- effort sandwich: deep thinking only where it changes the outcome ---
SANDWICH = os.environ.get("SANDWICH", "1") != "0"
EFFORT_DEEP = os.environ.get("REASONING_EFFORT_DEEP", "high")
AUDIT = (
    "Before you finish, audit your work against the task. List every hard"
    " safety, code and dimensional constraint the task states. For each one,"
    " give the computed value, the limit, and pass or fail. If any fails, fix"
    " the deliverable now - a design that breaks one hard constraint scores"
    " worse than a conservative one. Then confirm every required file exists"
    " at the exact path the task names. Then finish with your full summary:"
    " every deliverable, where it is, and the key results and values.")

# --- loop guard: stop the agent burning budget on a repeating call ---
LOOP_GUARD = os.environ.get("LOOP_GUARD", "1") != "0"
LOOP_WINDOW, LOOP_REPEATS = 8, 3
BREAK_OUT = (
    "You have now made the same tool call several times with the same result."
    " Stop repeating it. State in one sentence why it is failing, then either"
    " try a different approach or move on to the next deliverable.")
WRAP_UP_SEC = 240
# seconds of work each task gets, whatever its own time limit is
# forced-draft push once half the budget is spent; HALFWAY_PUSH=0 disables
HALFWAY_PUSH = os.environ.get("HALFWAY_PUSH", "1") != "0"
WORK_BUDGET_SEC = int(os.environ.get("WORK_BUDGET_SEC", "600"))
WRAP_UP = {
    "role": "user",
    "content": "Time is almost up. Stop and reply with your summary.",
}
RESULT_CHARS = 20_000  # a longer tool result loses its middle
# Seconds between retries once the SDK's own quick retries are exhausted.
RETRY_WAITS = (5, 15, 30, 60, 120)
# How endpoints word a 400 saying the conversation no longer fits the context
# window: Claude, OpenAI and vLLM, Gemini, xAI.
CONTEXT_FULL = re.compile(
    r"context.?(length|window)|prompt is too long|maximum prompt length"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
CUT_KEEP = 1000  # characters a tool result keeps once the context is full
# times in a row an empty or cut-off reply gets a "continue" before the run
# stops
MAX_NUDGES = 3
# times the harness sends the model back for missing deliverables
MAX_CHECKS = 3
# lower it for a small context window
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))
# Claude caches a prompt prefix only when marked with cache_control. Each call
# marks the system prompt and the latest message (using 2 of Claude's 4 cache
# breakpoints) so each turn reads the prior conversation from cache. Other
# providers cache automatically without markers.
CACHE_MARK = "claude" in MODEL.lower()

# The evaluator sets OPENAI_BASE_URL and OPENAI_API_KEY for every model.
# The SDK handles quick retries; recover() handles longer backoffs. Because
# calls are non-streaming, a max-effort response can take over 15 minutes
# before any bytes arrive, so the timeout matches the egress proxy's 30-minute
# idle limit.
client = openai.AsyncOpenAI(max_retries=5, timeout=1800)

SYSTEM = """You are an expert engineer working on a task in a Linux container with no internet access. Your tools \
act inside it, and bash starts in {workdir}. Read the task and the files it points to before you start. Compute with \
code, not by hand. Write each deliverable exactly where and in the format the task asks, then open it again to check \
it. When you are done, reply without calling a tool: a short summary of each deliverable, where it is, and the key \
results. Before you compute anything, read the task and the code clauses it cites and write down every numerical limit, allowable, minimum and maximum it imposes, each quoted with the clause, sheet or table it comes from. Design against that list and check against it at the end: a limit you never wrote down is one you will not notice breaking. Satisfy every hard safety and code constraint with margin before you optimise anything; a design that breaks one safety limit scores worse than a conservative one. Produce a first complete version of every required deliverable early, at the exact path the task names, and improve it afterwards; never leave a deliverable unwritten while you refine your analysis."""


# Harness2 override: when an optimiser supplies a composed prompt, use it in place of the
# default above. Braces are escaped except {workdir}, because SYSTEM is .format()ed and a
# JSON example in the prompt would otherwise raise KeyError on the first request.
_PROMPT_FILE = os.environ.get("HARNESS_PROMPT_FILE")
if _PROMPT_FILE and os.path.isfile(_PROMPT_FILE):
  with open(_PROMPT_FILE, encoding="utf-8") as _f:
    _t = _f.read()
  SYSTEM = (_t.replace("{workdir}", "\x00WD\x00")
              .replace("{", "{{").replace("}", "}}")
              .replace("\x00WD\x00", "{workdir}"))

if FORMATS:
  SYSTEM += (" Create and edit DOCX, XLSX, DXF and PDF files only through a library"
             " for that format (python-docx, openpyxl, ezdxf, pypdf or another one"
             " installed here), never by writing the format's text by hand.")


def tool(name, description, **params):
  """Builds an OpenAI function-tool definition dictionary.

  Args:
    name: Tool function name.
    description: Human-readable tool description.
    **params: Parameter names mapped to their JSON Schema type strings.

  Returns:
    An OpenAI function-tool specification dictionary.
  """
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": {k: {"type": v} for k, v in params.items()},
              "required": list(params),
          },
      },
  }


TOOLS = [
    tool(
        "bash",
        "Run a bash command (120 s limit) and return its exit code and output.",
        command="string",
    ),
    tool("read_file", "Read a text file.", path="string"),
    tool(
        "write_file",
        "Create or overwrite a file; parent folders are created.",
        path="string",
        content="string",
    ),
]


MCP_TOOLS = [
    tool(
        "mcp_find",
        "Search the project application tools this task exposes (documents,"
        " spreadsheets, email, CAD and so on). Returns matching tool names,"
        " what they do, and the arguments the best matches take. Use this"
        " before mcp_call.",
        query="string",
    ),
    tool(
        "mcp_call",
        "Call a project application tool found with mcp_find. `tool_name` is"
        " the name it reported; `arguments` is a JSON object encoded as a"
        " string, matching that tool's schema.",
        tool_name="string",
        arguments="string",
    ),
]


async def mcp_connect(session):
  """Returns {tool name: (client, definition)} for every task MCP server."""
  found = {}
  for srv in getattr(session, "mcp_servers", None) or []:
    try:
      client = taskbridge.MCPClient(session, srv["url"])
      await client.initialize()
      for t in await client.list_tools():
        if isinstance(t, dict) and t.get("name"):
          found[t["name"]] = (client, t)
    except Exception as exc:  # pylint: disable=broad-except
      await session.log(f"mcp: {srv.get('name')} unavailable: {exc}")
  if found:
    await session.log(f"mcp: {len(found)} tool(s) available on demand")
  return found


def mcp_describe(name, definition, schema=False):
  """One catalogue line for `name`, optionally with its argument schema."""
  line = f"{name}: {(definition.get('description') or '').strip()[:200]}"
  if schema:
    line += "\n  arguments: " + json.dumps(definition.get("inputSchema") or {})
  return line


def clip(text):
  """Truncates `text` in the middle if it exceeds `RESULT_CHARS` characters.

  Args:
    text: Tool output string to clip.

  Returns:
    The original string if within `RESULT_CHARS`, or a middle-truncated string.
  """
  if len(text) <= RESULT_CHARS:
    return text
  half = RESULT_CHARS // 2
  return (
      f"{text[:half]}\n[... {len(text) - RESULT_CHARS} characters cut"
      f" ...]\n{text[-half:]}"
  )


def marked(messages):
  """Returns the messages a model call sends.

  For Claude, this is a copy whose system prompt and newest message carry
  `cache_control`. The stored conversation stays as it is, so each turn marks
  its own newest message.

  Args:
    messages: The conversation so far, in OpenAI chat format.

  Returns:
    `messages` itself for other models, or the marked copy for Claude.
  """
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


async def run_tool(session, fn, mcp=None, eyes=None, index=None, shell=None):
  """Executes a single tool call in the task container and returns its output.

  Rewrites `fn["arguments"]` as canonical JSON (or `"{}"` if invalid) so the
  conversation history remains valid for strict endpoints. Any tool failure is
  returned as an error string for the model.

  Args:
    session: Active `taskbridge.Session` connected to the task container.
    fn: Function-call dictionary containing `name` and `arguments`.
    eyes: The `looker.Eyes` behind view_image, when VISION is on.
    index: The `finder.Index` behind clause_search, when INDEX is on.
    shell: The `shelltext.Guard`, when SHELL_TEXT is on.

  Returns:
    The clipped tool output or error string to send back to the model.
  """
  name = fn["name"]
  try:
    args = json.loads(fn["arguments"] or "{}")
    if not isinstance(args, dict):
      raise TypeError("not a JSON object")
    fn["arguments"] = json.dumps(args, allow_nan=False)
  except (TypeError, ValueError) as exc:
    fn["arguments"] = "{}"
    return (
        f"error: the arguments are not a JSON object ({exc}); send the call"
        " again"
    )
  try:
    if name == "bash":
      command, note = args["command"], ""
      if shell:
        command, note = await shell.before(command)
      result = await session.exec(command)
      return clip(f"exit code {result['exit_code']}\n{result['output']}") + note
    if name == "read_file":
      return clip(
          (await session.read_file(args["path"])).decode("utf-8", "replace")
      )
    if name == "view_image" and eyes:
      try:
        return await eyes.view(args)
      except (ValueError, TypeError, OSError) as exc:
        return f"error: {exc}"
    if name == "clause_search" and index:
      return await index.search(args)
    if name == "mcp_find":
      catalogue = mcp or {}
      q = str(args.get("query") or "").lower()
      hits = [n for n, (_, d) in catalogue.items()
              if q in n.lower() or q in (d.get("description") or "").lower()]
      if not hits:
        hits = list(catalogue)[:40]
        head = f"no name or description matched {q!r}; first tools:\n"
      else:
        head = f"{len(hits)} match(es):\n"
      lines = [mcp_describe(n, catalogue[n][1], schema=i < 6)
               for i, n in enumerate(hits[:40])]
      return clip(head + "\n".join(lines) if lines else "no MCP tools")
    if name == "mcp_call":
      entry = (mcp or {}).get(str(args.get("tool_name") or ""))
      if entry is None:
        return (f"error: no MCP tool named {args.get('tool_name')!r};"
                " run mcp_find first")
      try:
        payload = json.loads(args.get("arguments") or "{}")
        if not isinstance(payload, dict):
          raise ValueError("not a JSON object")
      except ValueError as exc:
        return (f"error: arguments must be a JSON object encoded as a string"
                f" ({exc}); schema is "
                + json.dumps(entry[1].get("inputSchema") or {}))
      return clip(json.dumps(
          await entry[0].call_tool(args["tool_name"], payload)))
    if name == "write_file":
      return (
          f"wrote {await session.write_file(args['path'], args['content'])}"
          f" bytes to {args['path']}"
      )
    return f"error: there is no tool named {name}"
  # ValueError: content with an unpaired surrogate
  except (taskbridge.TaskError, KeyError, ValueError, RuntimeError) as exc:
    return f"error: {type(exc).__name__}: {exc}"


async def recover(session, messages, exc, waits, until, eyes=None):
  """Handles a failed model call and returns whether to retry.

  On a 400 context-overflow error, shortens the oldest tool results. On a rate
  limit, server error, or connection drop, sleeps for the next interval in
  `RETRY_WAITS` (capped at the wrap-up deadline). Errors are logged rather than
  added to the conversation.

  Args:
    session: Active `taskbridge.Session` for the task.
    messages: The conversation, shortened in place when the context is full.
    exc: The `openai.APIError` the call raised.
    waits: Iterator over the remaining intervals in `RETRY_WAITS`.
    until: Seconds before the time limit at which the wrap-up starts.
    eyes: The `looker.Eyes` whose images the failed request may have carried.

  Returns:
    `True` to retry the call, `False` to re-raise.
  """
  status = getattr(exc, "status_code", None)  # None: no HTTP answer
  if status == 400 and CONTEXT_FULL.search(str(exc)):
    if await shorten(session, messages):
      return True
    if not (eyes and eyes.tokens):
      return False
  if eyes and eyes.tokens and status in (400, 413, 415, 422):
    await session.log(f"images refused: {str(exc)[:200]}")
    eyes.refuse()
    return True
  wait = next(waits, None)
  if wait is None or not (
      status is None or status in (408, 409, 429) or status >= 500
  ):
    return False
  left = session.time_left()
  if left is not None and left > until:
    wait = min(wait, left - until)
  await session.log(
      f"model call failed ({str(exc)[:200]}); again in {wait:.0f} s"
  )
  await asyncio.sleep(wait)
  return True


async def shorten(session, messages):
  """Truncates the older half of long tool results to `CUT_KEEP` characters.

  Repeated calls truncate progressively newer results. Claude's thinking blocks
  are kept intact because each block's signature is self-contained and Claude
  rejects tool loops if the latest assistant turn loses its thinking block.

  Args:
    session: Active `taskbridge.Session` for the task.
    messages: The conversation, modified in place.

  Returns:
    Whether any tool result was truncated.
  """
  long = [
      n
      for n, m in enumerate(messages)
      if m["role"] == "tool" and len(m["content"]) > 2 * CUT_KEEP
  ]
  if not long:
    return False
  cut = long[: max(1, len(long) // 2)]
  for n in cut:
    messages[n]["content"] = (
        messages[n]["content"][:CUT_KEEP]
        + "\n[... cut to save context; run the tool again if needed]"
    )
  await session.log(f"context full: cut {len(cut)} old tool results")
  return True


DELIVERABLE_RE = re.compile(
    r"/[\w./-]+\.(?:zip|xlsx|docx|pdf|csv|ifc|dxf|md|json|txt)\b"
)


async def missing_deliverables(session):
  """Returns paths named in the instruction that are absent or empty."""
  wanted = sorted({m.group(0) for m in DELIVERABLE_RE.finditer(session.instruction)})
  gone = []
  for path in wanted:
    try:
      got = await session.exec(f"test -s {shlex.quote(path)} && echo OK || echo NO")
    except Exception:
      continue
    if "NO" in got.get("output", ""):
      gone.append(path)
  return gone


# Deliverables land in many places: /filesystem/.../submission.zip, /app/output,
# /app/files, /app/tools/.apps_data, or /app itself. Scan the two trees and
# prune the directories that churn on their own.
WATCH_ROOTS = "/app /filesystem"
PRUNE = (" \\( -name node_modules -o -name .venv -o -name venv -o -name .git"
         " -o -name __pycache__ -o -name mcp_servers -o -name .cache \\) -prune")


def watch_roots(session):
  """The trees to watch, plus the task's own workdir when it sits elsewhere."""
  wd = str(getattr(session, "workdir", "") or "").strip()
  if wd.startswith("/") and not wd.startswith(("/app", "/filesystem", "/tmp")):
    return WATCH_ROOTS + " " + shlex.quote(wd)
  return WATCH_ROOTS


async def new_outputs(session):
  """Paths created or changed since the run began, or None when unknowable."""
  try:
    got = await session.exec(
        "test -e /tmp/.ple_start || exit 9; find " + watch_roots(session) + PRUNE
        + " -o -newer /tmp/.ple_start -type f -print 2>/dev/null | head -40")
  except Exception:
    return None
  if got.get("exit_code") == 9:
    return None
  return [x for x in got.get("output", "").splitlines() if x.strip()]


async def ensure_summary(session, messages):
  """Never finishes empty: reports the model's own work when it gave no summary."""
  if session.final_message.strip():
    return session.final_message
  body = ""
  for m in reversed(messages):
    if m.get("role") == "assistant" and m.get("content"):
      body = m["content"]
      break
  made = await new_outputs(session) or []
  listing = "\n".join(made)
  parts = ["## Run summary"]
  if body:
    parts.append("Analysis produced during the run:\n\n" + body)
  if listing:
    parts.append("Files this run created:\n\n```\n" + listing + "\n```")
  if len(parts) == 1:
    parts.append("No deliverable or analysis was produced.")
  return "\n\n".join(parts)


def tokens_of(usage):
  """(tokens charged in full, output with thinking, cached input) of a call.

  Gemini leaves its hidden thinking out of `completion_tokens`; it is only in
  the total. Endpoints that do count it give a total that adds up.
  """
  cached = getattr(getattr(usage, "prompt_tokens_details", None),
                   "cached_tokens", 0) or 0
  total = getattr(usage, "total_tokens", None) or 0
  out = max(usage.completion_tokens or 0, total - usage.prompt_tokens)
  return max(0, usage.prompt_tokens - cached) + out, out, cached


async def report_usage(session, usage):
  """Reports a call with its thinking as output."""
  _, out, cached = tokens_of(usage)
  await session.usage(MODEL, usage.prompt_tokens, out, cached)


class Meter:
  """Counts tokens against TOKEN_CEILING and plans how a run ends.

  Any call can miss the cache and be charged in full. So the run turns to
  finishing while one such call at the present size and the last phase still fit.
  That phase works on a condensed conversation, which makes its calls cheap.
  """

  FINISH = 0.2  # share of the ceiling kept for the last phase
  TAIL = 0.02  # share its newest exchanges may take
  SUMMARY = 0.03  # share kept for the closing summary
  ANSWER = 8000  # output tokens any call must have room for, thinking doubled

  def __init__(self):
    self.used = self.last = self.seen = 0
    self.rate = 0.3  # tokens per character
    self.finishing = False

  def add(self, usage, messages, images=0):
    self.last = usage.prompt_tokens + usage.completion_tokens
    self.used += tokens_of(usage)[0]
    self.seen = len(messages)
    self.rate = min(1.0, max(0.1, (usage.prompt_tokens - images)
                             / max(1, context.size(messages))))

  def resized(self, messages):
    """The conversation was cut: estimate its size anew."""
    self.last, self.seen = int(context.size(messages) * self.rate * 1.1) + 500, len(messages)

  def next_size(self, messages):
    """About how many input tokens the next request has; errs high.

    Images are counted by the caller: they are not in `messages`.
    """
    new = messages[self.seen:] if self.last else messages
    return self.last + len(json.dumps(new)) // 3 + (0 if self.last else 2000)

  def left(self, messages):
    """Tokens left after a next request that nothing is cached for."""
    return TOKEN_CEILING - self.used - self.next_size(messages)

  def must_finish(self, messages):
    return self.left(messages) < self.FINISH * TOKEN_CEILING

  def must_stop(self, messages):
    return self.left(messages) < self.ANSWER + self.SUMMARY * TOKEN_CEILING

  def answer(self, messages, last, images=0):
    """Output tokens the next call may ask for.

    Half of the room: Gemini's thinking has run to twice the limit it was given.
    """
    kept = 0 if last else self.SUMMARY * TOKEN_CEILING
    return min(MAX_OUTPUT_TOKENS, int((self.left(messages) - images - kept) / 2))

  async def condense(self, session, messages, share):
    await context.condense(session, messages, share * TOKEN_CEILING / self.rate)
    self.resized(messages)


def review_time(left, wrap_at):
  """Seconds the second reader may take: half of what work time is left."""
  return 1e9 if left is None else (left - wrap_at) / 2


async def finish_outputs(session, outputs):
  """KEEPER's last step; a fault in it must not cost the run its answer."""
  try:
    return await outputs.at_exit()
  except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
    await session.log(f"keeper: last step failed: {exc}")
    return outputs.notes


async def inspect(session, inspectors):
  """Text of the first check that fails and has rounds left, or ""."""
  made = await new_outputs(session)
  for module, one in inspectors:
    if one.rounds > module.ROUNDS:
      continue
    try:
      lines = await one.look(made)
    except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
      await session.log(f"{type(one).__name__}: look failed: {exc}"[:300])
      continue
    one.rounds += bool(lines)
    if lines and one.rounds <= module.ROUNDS:
      return module.message(lines)
    # clean, or out of rounds: that look was only to record how it ended
  return ""


async def second_look(session, desk, listed, library, meter, messages, final,
                      made, wrap_at):
  """REVIEWER's and REGISTER's points on finished files, as one text.

  Args:
    session: The task session.
    desk: The `review.Desk`, or None.
    listed: The `register.Roll` of the scored list, or None.
    library: The `finder.Index` with the text of the task files.
    meter: The `Meter`, when BUDGET is on.
    messages: The conversation, for the names of the files it opened.
    final: The model's closing message.
    made: Paths of the files this run made.
    wrap_at: Seconds before the time limit at which the wrap-up starts.

  Returns:
    The text for the model; empty when there is nothing to say. A fault in
    either part is logged and costs nothing else.
  """
  out = []
  if listed:
    try:
      out.append(await listed.look(
          session, library, made,
          None if session.time_left() is None
          else session.time_left() - wrap_at))
    except Exception as exc:  # pylint: disable=broad-except
      if type(exc).__name__ == "Cancelled":
        raise
      await session.log(f"register: skipped: {type(exc).__name__}: {exc}"[:300])
  if desk and not desk.done:
    desk.done = True
    try:
      opened = " ".join(c["function"]["arguments"] for m in messages
                        for c in m.get("tool_calls") or [])
      ask = await desk.request(made, final, opened)
      if ask is None:
        await session.log("reviewer: nothing to read")
      else:
        size = len(json.dumps(ask)) // 3

        async def spent(usage):
          if usage:
            await report_usage(session, usage)
          if meter:
            meter.used += (tokens_of(usage)[0] if usage
                           else size + review.MAX_OUTPUT)

        out.append(await desk.consult(
            marked(ask), client.chat.completions.create, MODEL,
            lambda: review_time(session.time_left(), wrap_at),
            # thinking can run to twice the limit it was given
            lambda: not meter or (
                meter.left(messages) - size - 2 * review.MAX_OUTPUT
                >= Meter.FINISH * TOKEN_CEILING),
            spent))
    except Exception as exc:  # pylint: disable=broad-except
      if type(exc).__name__ == "Cancelled":
        raise
      await session.log(f"reviewer: NO ANSWER, the draft was not reviewed: {type(exc).__name__}: {exc}"[:300])
  return "\n\n".join(x for x in out if x)


async def solve(session):
  """Runs the loop with the optional parts around it."""
  outputs = None
  eyes = looker.Eyes(session) if VISION else None
  listed = register.wanted(session.instruction) if REGISTER else None
  index = (finder.Index(session, watch_roots(session), quiet=not INDEX)
           if INDEX or REVIEWER or listed or CLAIMS else None)
  if STOP_GUARD or KEEPER or FORMATS:
    outputs = keeper.Outputs(session, watch_roots(session), KEEPER, FORMATS)
  try:
    try:
      tally = (register.Tally(session, WORK_BUDGET_SEC, MAX_OUTPUT_TOKENS)
               if listed else None)
      final = await work(session, outputs, eyes, index, listed, tally)
      if tally:
        await tally.close(listed, await new_outputs(session))
    except openai.APIError:
      if KEEPER:  # the model is gone; what it made is not
        await finish_outputs(session, outputs)
      raise
    if KEEPER:
      done = await finish_outputs(session, outputs)
      if done:
        final += "\n\nBy the harness at the end of the run: " + "; ".join(done) + "."
    return final
  finally:
    if outputs:
      outputs.close()
    for part in (eyes, index):
      if part:
        await part.close()


async def work(session, outputs=None, eyes=None, index=None, listed=None,
               tally=None):
  """Runs the minimal tool-calling loop on `session` until completion.

  Args:
    session: Active `taskbridge.Session` for the task.
    outputs: The `keeper.Outputs` of the task, when an option needs it.
    eyes: The `looker.Eyes` of the task, when VISION is on.
    index: The `finder.Index` of the task, when INDEX, REVIEWER or REGISTER
      needs it.
    listed: Name of the requirement list the task scores, when REGISTER is on.
    tally: The `register.Tally` that goes with it.

  Returns:
    The final summary message from the model.
  """
  messages = [
      {"role": "system", "content": SYSTEM.format(workdir=session.workdir)},
      {"role": "user", "content": session.instruction},
  ]
  # head: the start of an answer cut off at the output limit
  checks = 0
  proof = (claims.Claims(session, index) if CLAIMS
           else verify.Proof(session) if VERIFY else None)
  shell = shelltext.Guard(session) if SHELL_TEXT else None
  desk = review.Desk(session, index) if REVIEWER else None
  roll = register.Roll(listed, VALUES) if listed else None
  summaries = 0
  pushed = False
  try:
    _m = await session.exec("touch /tmp/.ple_start && echo OK")
    if "OK" not in _m.get("output", ""):
      await session.log("warning: no run marker; the output gate is inactive")
  except Exception:
    await session.log("warning: no run marker; the output gate is inactive")
  if outputs:
    try:
      await outputs.start()
    except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
      await session.log(f"keeper: not available: {exc}")
  inspectors = []
  if TEMPLATE_CHECK:
    inspectors.append((shapes, shapes.Templates(session, watch_roots(session))))
  if CLASH_CHECK:
    inspectors.append((clashes, clashes.Clashes(session, watch_roots(session))))
  for _, one in inspectors:
    try:
      await one.start()
    except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
      await session.log(f"{type(one).__name__}: not available: {exc}")
  meter = Meter() if BUDGET else None
  start_left = session.time_left()
  # Seconds lost to an unreachable endpoint. The work budget is wall-clock, so
  # without this an outage spends the agent's window for it.
  stalled = 0.0
  extended = False
  mcp = await mcp_connect(session)
  tools = TOOLS + MCP_TOOLS if mcp else TOOLS
  if eyes:
    tools = tools + [looker.VIEW_TOOL]
  if index:
    try:
      await index.start()
      if INDEX:
        tools = tools + [finder.SEARCH_TOOL]
    except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
      await session.log(f"index: not available: {exc}")
  compactor, filled = context.Compactor(session) if CONTEXT else None, 0
  nudges, head, waits = 0, "", iter(RETRY_WAITS)
  turns, verifying, looping, recent = 0, False, False, []
  while True:
    left = session.time_left()  # None when the task has no time limit
    wrap_at = (max(WRAP_UP_SEC, start_left - WORK_BUDGET_SEC - stalled)
               if start_left is not None else WRAP_UP_SEC)
    wrap_up = left is not None and left < wrap_at
    # One extension: the wrap-up is due, nothing has been produced at all, and
    # the task's own limit still has room. Buy half a budget more rather than
    # stopping with an empty hand.
    if (wrap_up and not extended and start_left is not None
        and left is not None and left > WRAP_UP_SEC + WORK_BUDGET_SEC // 2
        and await new_outputs(session) == []):
      extended = True
      stalled += WORK_BUDGET_SEC // 2
      wrap_at = max(WRAP_UP_SEC, start_left - WORK_BUDGET_SEC - stalled)
      wrap_up = left < wrap_at
      await session.log("nothing delivered at wrap-up; budget extended once")
    if (wrap_up and inspectors and start_left is not None and left is not None
        and left > WRAP_UP_SEC + ROUND_SEC and WRAP_UP not in messages):
      findings = await inspect(session, inspectors)
      if findings:
        stalled += ROUND_SEC + max(0, wrap_at - left)
        messages.append({"role": "user", "content": findings})
        await session.log("time is up but a check failed; one more round")
        continue
    if tally and wrap_up:
      tally.timed_out = True
    effort_now = (EFFORT_DEEP if SANDWICH and (turns == 0 or verifying)
                  else EFFORT)
    verifying = False
    if (HALFWAY_PUSH and not pushed and not wrap_up
        and start_left is not None and left is not None
        and start_left - left > WORK_BUDGET_SEC // 2):
      pushed = True
      await session.log("halfway push: forcing a first draft")
      messages.append({
          "role": "user",
          "content": ("Half your working time is gone. Stop exploring and"
                      " stop refining your analysis. Write a complete first"
                      " version of every required deliverable now, at the"
                      " exact paths the task names, even if rough. Improve"
                      " them with whatever time is left."),
      })
    # Not near the end: the cut would not pay for the lost cached prefix.
    if compactor and filled and not wrap_up and not (meter and meter.finishing):
      now = await compactor.step(messages, filled)
      filled = 0
      if now and meter:
        meter.resized(messages)
    if meter and not wrap_up and not meter.finishing and (
        meter.must_finish(messages)):
      meter.finishing = True
      await session.log(f"token budget: {meter.used} used, finishing")
      await meter.condense(session, messages, Meter.TAIL)
      gaps = []
      if STOP_GUARD and outputs.ready:
        try:
          gaps = await outputs.gaps()
        except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
          await session.log(f"file check failed: {exc}")
      messages.append({
          "role": "user",
          "content": ("Your token budget is almost used: plan for about eight"
                      " more tool calls, with short output. Write every required"
                      " deliverable completely now, at the exact paths the task"
                      " names, check that each opens, then reply with your"
                      " summary."
                      + ("\nNot usable yet:\n- " + "\n- ".join(gaps)
                         if gaps else "")),
      })
    if meter and meter.must_stop(messages):
      if not wrap_up:
        await session.log(f"token budget: {meter.used} used, stopping")
      wrap_up = True
      if WRAP_UP not in messages:
        await meter.condense(session, messages, Meter.SUMMARY / 6)
      if meter.left(messages + [WRAP_UP]) < 1000:
        await session.log(f"token budget: {meter.used} used, no further call")
        return await ensure_summary(session, messages)
    if wrap_up and messages[-1:] != [WRAP_UP]:  # asked once, also on a retry
      messages.append(dict(WRAP_UP))
    # Images go at the end of this one request and stay out of `messages`, so
    # the history is only ever added to and the cached prefix holds.
    if eyes and wrap_up:
      eyes.clear()
    if eyes and eyes.tokens and meter and (
        meter.left(messages) - eyes.tokens < (
            2 * Meter.ANSWER + Meter.SUMMARY * TOKEN_CEILING)):
      eyes.refuse("the token budget is almost used")
    shown = eyes.message() if eyes else None
    _began = time.monotonic()
    try:  # a call still running when the wrap-up starts is stopped
      reply = await asyncio.wait_for(
          client.chat.completions.create(
              model=MODEL,
              messages=marked(messages) + ([shown] if shown else []),
              tools=tools,
              tool_choice="none" if wrap_up else "auto",
              reasoning_effort=effort_now,
              max_completion_tokens=(
                  meter.answer(messages, wrap_up, eyes.tokens if eyes else 0)
                  if meter
                  else MAX_OUTPUT_TOKENS),
          ),
          None if left is None or wrap_up else left - wrap_at,
      )
    except asyncio.TimeoutError:
      continue
    except openai.APIError as exc:
      if await recover(session, messages, exc, waits, WRAP_UP_SEC, eyes):
        stalled += time.monotonic() - _began
        await session.log(f"endpoint unreachable; budget paused, {stalled:.0f}"
                          " s credited back so far")
        continue
      raise
    waits, turns = iter(RETRY_WAITS), turns + 1
    if reply.usage:
      details = getattr(reply.usage, "prompt_tokens_details", None)
      if BUDGET or REVIEWER or REGISTER:
        await report_usage(session, reply.usage)
      else:
        await session.usage(
            MODEL,
            reply.usage.prompt_tokens,
            reply.usage.completion_tokens,
            getattr(details, "cached_tokens", 0) or 0,
        )
      filled = reply.usage.prompt_tokens + reply.usage.completion_tokens
      if meter:
        meter.add(reply.usage, messages, eyes.tokens if eyes else 0)
    if tally:
      await tally.call(reply.usage, tokens_of(reply.usage)[1] if reply.usage
                       else 0, reply.choices[0].finish_reason)
    message, cut = (
        reply.choices[0].message,
        reply.choices[0].finish_reason == "length",
    )
    text = head + (message.content or "")
    if text:
      # what taskbridge sends if the time runs out first
      session.final_message = text
    # Send the message back as the endpoint returned it: Gemini refuses a tool
    # call that comes back without its thought signature, which is one of the
    # endpoint's own fields.
    turn = message.model_dump(exclude_none=True)
    if eyes:
      eyes.answered(turn)
    if shown and message.content and not message.tool_calls and not cut:
      # it wrote down what it saw; that is not yet the end of the task
      messages += [turn, {"role": "user", "content": (
          "Noted. Continue the task; if it is finished, reply with your"
          " summary.")}]
      continue
    if wrap_up or not message.tool_calls:
      if wrap_up or (message.content and not cut) or nudges == MAX_NUDGES:
        if inspectors and not wrap_up:
          findings = await inspect(session, inspectors)
          if findings:
            stalled += ROUND_SEC
            messages += [turn, {"role": "user", "content": findings}]
            continue
        # one more when the list has still to be looked at for lost rows
        if not wrap_up and checks < MAX_CHECKS + bool(roll and roll.before):
          gone, gaps = None, []
          try:
            if STOP_GUARD and outputs.ready:
              gaps, gone = await outputs.gaps(), []
            elif FORMATS:
              gaps = await outputs.unreadable()
          except (taskbridge.TaskError, RuntimeError, ValueError,
                  OSError) as exc:
            await session.log(f"file check failed: {exc}")
          if gone is None:
            gone = await missing_deliverables(session)
          made = await new_outputs(session)
          unproven = ""
          if proof and proof.asked and not (gone or gaps):
            proof.expect(made)
            try:
              unproven = await (
                  proof.missing(watch_roots(session), text) if CLAIMS
                  else proof.missing(watch_roots(session)))
            except (taskbridge.TaskError, RuntimeError, ValueError,
                    OSError) as exc:
              await session.log(f"verify: check failed: {exc}")
          points = ""
          if (desk or roll) and made and not (gone or gaps) and not (
              meter and meter.finishing):
            points = await second_look(
                session, desk if desk and not desk.done else None, roll, index,
                meter, messages, text, made, wrap_at)
            if tally:
              tally.asked = True
            if roll and roll.done:  # which clauses apply is the model's call
              roll = None
          if points and checks and not (gone or gaps or unproven):
            checks += 1  # the general audit was asked for before
            messages += [turn, {"role": "user", "content": points + (
                "\n\nWhen that is done, reply with your full summary.")}]
            continue
          if gone or gaps or unproven or made == [] or checks == 0:
            checks, verifying = checks + 1, True
            await session.log(
                f"deliverable check: missing {gone},"
                f" made {made if made is None else len(made)}"
                + (f", gaps {gaps}" if STOP_GUARD or FORMATS else "")
                + (f", unproven {unproven[:200]!r}" if VERIFY else ""))
            messages.append(turn)
            notes = []
            if gaps:
              notes.append("You are not finished. These deliverables are not"
                           " usable yet:\n- " + "\n- ".join(gaps) + "\nFix each"
                           " one now, unless the task does not ask for it.\n")
            if gone:
              notes.append("These required deliverables are missing or empty: "
                           + ", ".join(gone) + ".")
            if made == []:
              notes.append("You have not created or changed any file yet."
                           " The deliverable must be a real file at the exact"
                           " path the task names, not an empty directory.")
            if unproven:  # the rest was said before
              messages.append({"role": "user", "content": (
                  "You are not finished. " + unproven + " Run a check that reads"
                  " the final files and prints the MEASURED lines, correct what"
                  " fails, then reply with your summary. Write \"not checked\""
                  " for anything you cannot measure."
                  + ("\n\n" + points if points else ""))})
              continue
            notes.append("Re-read the task statement and list every deliverable"
                         " it requires, with its exact full path. Run ls -la on"
                         " each to confirm it exists and is not empty.")
            if CLAIMS:
              notes.append(await proof.request(made, text))
            else:
              notes.append(verify.TEXT if VERIFY else AUDIT)
              if proof:
                proof.ask(made)
            if points:
              notes.append("\n\n" + points)
            messages.append({"role": "user", "content": " ".join(notes)})
            continue
        if not wrap_up and not session.final_message and summaries < 2:
          summaries += 1
          await session.log("summary push: final_message was empty")
          messages.append(turn)
          messages.append({
              "role": "user",
              "content": ("Write your final summary now as plain text with no"
                          " tool calls: what you produced, the exact path of"
                          " each deliverable, the key numbers and results, the"
                          " codes or standards applied, and any assumptions"
                          " you made."),
          })
          continue
        return await ensure_summary(session, messages)
      nudges, head = nudges + 1, text
      if message.content:  # cut off at the output limit
        messages.append(turn)
      messages.append({
          "role": "user",
          "content": (
              "Your reply was cut off; continue where it stopped."
              if cut
              else "Continue the task, and finish with your summary."
          ),
      })
      continue
    nudges, head = 0, ""
    messages.append(turn)
    for call in turn["tool_calls"]:
      if LOOP_GUARD:
        sig = call["function"]["name"] + call["function"]["arguments"][:200]
        recent.append(sig)
        del recent[:-LOOP_WINDOW]
        if recent.count(sig) >= LOOP_REPEATS:
          looping = True
      await session.log(
          f"{call['function']['name']} {call['function']['arguments'][:200]}"
      )
      content = await run_tool(session, call["function"], mcp, eyes, index,
                               shell)
      messages.append(
          {"role": "tool", "tool_call_id": call["id"], "content": content}
      )
      if proof and call["function"]["name"] == "bash":
        try:
          await proof.observe(
              str(json.loads(call["function"]["arguments"]).get("command")),
              content)
        except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
          await session.log(f"verify: {exc}")
    if KEEPER and any(c["function"]["name"] != "read_file"
                      for c in turn["tool_calls"]):
      try:
        said = await outputs.after_turn()
      except (taskbridge.TaskError, RuntimeError, ValueError, OSError) as exc:
        said = []
        await session.log(f"keeper: skipped a turn: {exc}")
      if said:
        messages[-1]["content"] += "\n" + "\n".join(said)
    if left is not None:
      _eff = max(0, int((session.time_left() - wrap_at) // 60))
      messages[-1]["content"] += (
          f"\n[{_eff} minutes of working time left before you must"
          " stop and summarise]")
    if looping:
      looping = False
      await session.log("loop guard: repeated call, breaking out")
      messages.append({"role": "user", "content": BREAK_OUT})


if __name__ == "__main__":
  taskbridge.run(solve)
