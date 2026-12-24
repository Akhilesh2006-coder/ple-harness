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


async def run_tool(session, fn, mcp=None):
  """Executes a single tool call in the task container and returns its output.

  Rewrites `fn["arguments"]` as canonical JSON (or `"{}"` if invalid) so the
  conversation history remains valid for strict endpoints. Any tool failure is
  returned as an error string for the model.

  Args:
    session: Active `taskbridge.Session` connected to the task container.
    fn: Function-call dictionary containing `name` and `arguments`.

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
      result = await session.exec(args["command"])
      return clip(f"exit code {result['exit_code']}\n{result['output']}")
    if name == "read_file":
      return clip(
          (await session.read_file(args["path"])).decode("utf-8", "replace")
      )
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


async def recover(session, messages, exc, waits, until):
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

  Returns:
    `True` to retry the call, `False` to re-raise.
  """
  status = getattr(exc, "status_code", None)  # None: no HTTP answer
  if status == 400 and CONTEXT_FULL.search(str(exc)):
    return await shorten(session, messages)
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


async def solve(session):
  """Runs the minimal tool-calling loop on `session` until completion.

  Args:
    session: Active `taskbridge.Session` for the task.

  Returns:
    The final summary message from the model.
  """
  messages = [
      {"role": "system", "content": SYSTEM.format(workdir=session.workdir)},
      {"role": "user", "content": session.instruction},
  ]
  # head: the start of an answer cut off at the output limit
  checks = 0
  summaries = 0
  pushed = False
  try:
    _m = await session.exec("touch /tmp/.ple_start && echo OK")
    if "OK" not in _m.get("output", ""):
      await session.log("warning: no run marker; the output gate is inactive")
  except Exception:
    await session.log("warning: no run marker; the output gate is inactive")
  start_left = session.time_left()
  # Seconds lost to an unreachable endpoint. The work budget is wall-clock, so
  # without this an outage spends the agent's window for it.
  stalled = 0.0
  extended = False
  mcp = await mcp_connect(session)
  tools = TOOLS + MCP_TOOLS if mcp else TOOLS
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
    if wrap_up and messages[-1:] != [WRAP_UP]:  # asked once, also on a retry
      messages.append(dict(WRAP_UP))
    _began = time.monotonic()
    try:  # a call still running when the wrap-up starts is stopped
      reply = await asyncio.wait_for(
          client.chat.completions.create(
              model=MODEL,
              messages=marked(messages),
              tools=tools,
              tool_choice="none" if wrap_up else "auto",
              reasoning_effort=effort_now,
              max_completion_tokens=MAX_OUTPUT_TOKENS,
          ),
          None if left is None or wrap_up else left - wrap_at,
      )
    except asyncio.TimeoutError:
      continue
    except openai.APIError as exc:
      if await recover(session, messages, exc, waits, WRAP_UP_SEC):
        stalled += time.monotonic() - _began
        await session.log(f"endpoint unreachable; budget paused, {stalled:.0f}"
                          " s credited back so far")
        continue
      raise
    waits, turns = iter(RETRY_WAITS), turns + 1
    if reply.usage:
      details = getattr(reply.usage, "prompt_tokens_details", None)
      await session.usage(
          MODEL,
          reply.usage.prompt_tokens,
          reply.usage.completion_tokens,
          getattr(details, "cached_tokens", 0) or 0,
      )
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
    if wrap_up or not message.tool_calls:
      if wrap_up or (message.content and not cut) or nudges == MAX_NUDGES:
        if not wrap_up and checks < MAX_CHECKS:
          gone = await missing_deliverables(session)
          made = await new_outputs(session)
          if gone or made == [] or checks == 0:
            checks, verifying = checks + 1, True
            await session.log(
                f"deliverable check: missing {gone},"
                f" made {made if made is None else len(made)}")
            messages.append(turn)
            notes = []
            if gone:
              notes.append("These required deliverables are missing or empty: "
                           + ", ".join(gone) + ".")
            if made == []:
              notes.append("You have not created or changed any file yet."
                           " The deliverable must be a real file at the exact"
                           " path the task names, not an empty directory.")
            notes.append("Re-read the task statement and list every deliverable"
                         " it requires, with its exact full path. Run ls -la on"
                         " each to confirm it exists and is not empty.")
            notes.append(AUDIT)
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
      content = await run_tool(session, call["function"], mcp)
      messages.append(
          {"role": "tool", "tool_call_id": call["id"], "content": content}
      )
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
