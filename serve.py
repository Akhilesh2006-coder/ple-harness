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
import base64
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
CONSTRAINTS_PATH = "/tmp/constraints.json"
VERIFY_PATH = "/tmp/verify_safety.py"
AUDIT = (
    "Before you finish, audit your design against every hard safety, code and"
    " dimensional constraint the task states. Write the audit to"
    " " + CONSTRAINTS_PATH + " as a JSON list, one object per constraint:"
    ' {"name": "...", "computed": <number>, "limit": <number>,'
    ' "relation": "<=" or ">=", "units": "...", "source_file": "...",'
    ' "quote": "..."}. source_file is the full path of the document the'
    " limit comes from and quote is text copied from that document"
    " character for character, long enough to contain the limit itself."
    " Never state a limit from memory or from a figure you derived: open the"
    " document and copy it. If a value sits within 2% of its limit, re-derive"
    " it with worst-case loads and check every unit conversion before you"
    " accept it."
    " Use the units the task uses and put the real computed value in, not a"
    " placeholder. A design that breaks one hard constraint scores worse than"
    " a conservative one, so fix the deliverable before you finish, not the"
    " number in the table. If the task imposes no hard numerical limit,"
    " write an empty list and skip the script; that is a complete audit."
    " Also write a standalone Python script at"
    " " + VERIFY_PATH + " that asserts every one of those limits against your"
    " final design values, including ratios and derived quantities a flat"
    " table cannot express. It must exit 0 when the design is safe and raise"
    " with a message naming the limit when it is not. Then confirm every"
    " required file exists at the exact path the task names, and finish with"
    " your full summary: every deliverable, where it is, and the key results"
    " and values.")

# --- loop guard: stop the agent burning budget on a repeating call ---
REVIEW = os.environ.get("INDEPENDENT_REVIEW", "1") != "0"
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
code, not by hand. Carry explicit units through every calculation and convert them in the open: kN against N, mm against m, psi against MPa and kW against W breach limits by orders of magnitude and the arithmetic still looks right. Write each deliverable exactly where and in the format the task asks, then open it again to check \
it. When you are done, reply without calling a tool: a short summary of each deliverable, where it is, and the key \
results. The project folders hold superseded revisions of the same document (rev1, rev2, Rev_A, draft, issued, final). Before you rely on any document, list its folder and work out which revision is current; record the revision you used. A number taken from a superseded drawing is wrong even when every later calculation is right, and no check will catch it. Read spreadsheets with openpyxl at data_only=False so you see formulas and not just cached values, and enumerate every sheet including hidden ones; for .ifc and .dxf list the entity types and layer names before extracting geometry. What the task tests is often in a hidden sheet, a formula or a non-default layer. Before you compute anything, read the task and the code clauses it cites and write down every numerical limit, allowable, minimum and maximum it imposes, each quoted with the clause, sheet or table it comes from. Write that list to /tmp/constraints.json before you do any analysis, as a JSON list of {{"name", "computed", "limit", "relation", "units"}} with computed set to null until you have a value, and fill each computed in as the design settles. If the task states no numerical limit at all, write an empty list to that file, skip the verification script and get on with the work; never invent a limit to fill the file. Build the design to satisfy that file; do not write the file to describe a design you have already built. A limit you never wrote down is one you will not notice breaking. Satisfy every hard safety and code constraint with margin before you optimise anything; a design that breaks one safety limit scores worse than a conservative one. Produce a first complete version of every required deliverable early, at the exact path the task names, and improve it afterwards; never leave a deliverable unwritten while you refine your analysis."""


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


SOURCE_CHECK = r'''
import base64, json, re, subprocess, sys
rows = json.loads(base64.b64decode(sys.argv[1]).decode())
norm = lambda t: re.sub(r"\s+", " ", t).strip().lower()
for r in rows:
    nm, f, q = r["name"], r["file"], r["quote"]
    if not f or not q:
        print(nm + ": cites no source file and no quote")
        continue
    try:
        if f.lower().endswith(".pdf"):
            t = subprocess.run(["pdftotext", "-q", f, "-"], timeout=40,
                               capture_output=True).stdout.decode("utf8", "ignore")
        else:
            t = open(f, "rb").read().decode("utf8", "ignore")
    except Exception:
        continue
    if not t.strip():
        continue
    if norm(q) not in norm(t):
        print(nm + ": the quoted text is not in " + f)
'''


async def unverified_sources(session):
  """Constraints whose quoted limit is not verbatim in the file they cite."""
  items = await audit_rows(session)
  rows = [{"name": str(it.get("name", "unnamed"))[:60],
           "file": str(it.get("source_file") or ""),
           "quote": str(it.get("quote") or "")[:300]}
          for it in (items or []) if isinstance(it, dict)]
  if not rows:
    return []
  try:
    got = await session.exec(
        'python3 -c "$(echo ' + base64.b64encode(SOURCE_CHECK.encode()).decode()
        + ' | base64 -d)" ' + base64.b64encode(json.dumps(rows).encode()).decode())
  except Exception:
    return []
  return [l.strip() for l in (got.get("output") or "").splitlines() if l.strip()][:10]


WATCH_WORDS = ("rev", "final", "addend", "safety", "spec", "errata", "code")


async def unreferenced_files(session, messages):
  """Likely-decisive files whose name never came up after the inventory."""
  pat = " -o ".join("-iname '*" + w + "*'" for w in WATCH_WORDS)
  try:
    got = await session.exec(
        "find /app/files /filesystem -maxdepth 5 -type f \\( " + pat
        + " \\) 2>/dev/null | head -40")
  except Exception:
    return []
  body = " ".join(str(m.get("content") or "") for m in messages)
  out = []
  for path in (got.get("output") or "").splitlines():
    path = path.strip()
    # the inventory names each file once, so once means never used
    if path and body.count(os.path.basename(path)) < 2:
      out.append(path)
  return out[:8]


async def executable_gate(session):
  """Runs the model's own assert script. Returns its failure text, or None."""
  try:
    got = await session.exec(
        "test -s " + VERIFY_PATH + " || exit 9; python3 " + VERIFY_PATH
        + " > /tmp/.ple_verify 2>&1; rc=$?; tail -25 /tmp/.ple_verify; exit $rc")
  except Exception:
    return None
  code = got.get("exit_code")
  if code in (0, 9) or code is None:
    return None
  out = (got.get("output") or "").strip()
  return out[:1500] or "verify_safety.py exited non-zero without a message"


async def audit_rows(session):
  """The audit table as a list of rows, or None if it cannot be read."""
  try:
    got = await session.exec("cat " + CONSTRAINTS_PATH + " 2>/dev/null")
  except Exception:
    return None
  raw = (got.get("output") or "").strip()
  if not raw:
    return None
  try:
    items = json.loads(raw)
  except ValueError:
    return None
  return items if isinstance(items, list) else None


async def failing_constraints(session):
  """Constraints the model's own audit shows as violated, or None if unknown."""
  try:
    got = await session.exec("cat " + CONSTRAINTS_PATH + " 2>/dev/null")
  except Exception:
    return None
  raw = (got.get("output") or "").strip()
  if not raw:
    return None
  try:
    items = json.loads(raw)
  except ValueError:
    return None
  if not isinstance(items, list):
    return None
  bad = []
  for it in items:
    if not isinstance(it, dict):
      continue
    try:
      value = float(it["computed"])
      limit = float(it["limit"])
    except (KeyError, TypeError, ValueError):
      continue
    rel = str(it.get("relation", "<=")).strip()
    ok = value >= limit if rel.startswith(">") else value <= limit
    if not ok:
      bad.append(f"{it.get('name', 'unnamed')}: computed {value} is not"
                 f" {rel} {limit} {it.get('units', '')}".strip())
  return bad


REVIEWER = (
    "You are a checking engineer brought in to find what is wrong with"
    " someone else's work. You did not produce it and you have no stake in"
    " it. Assume this design has already failed in service, and find the"
    " clause, table row or limit that proves it was unsafe. Look for"
    " prohibitions, worst-case load and operating combinations, limits that"
    " plainly apply but are addressed nowhere, superseded figures, and values"
    " sitting close to a boundary. Report only a breach you can point to in"
    " the task statement or the deliverable itself; say nothing about a"
    " concern you cannot ground there, and nothing about style or"
    " presentation. Every breach must carry a quote: text copied from the"
    " task statement, character for character, that states the limit you say"
    " is broken. A limit you cannot quote does not exist and must not be"
    ' reported. Reply with a JSON list, each {"name": "...", "why": "...",'
    ' "quote": "..."}, and nothing else. Many tasks state no hard safety'
    " limit at all; for those the correct and expected answer is []. Reply"
    " with [] whenever you cannot quote a breached limit.")
REVIEW_BUDGET = 60_000  # characters of deliverable text the reviewer sees


async def independent_review(session, made):
  """A fresh-context check for limits the working model never wrote down."""
  if not made:
    return []
  parts = []
  for path in made[:12]:
    try:
      got = await session.exec(
          f"head -c 6000 {shlex.quote(path)} 2>/dev/null | strings | head -120")
    except Exception:
      continue
    body = (got.get("output") or "").strip()
    if body:
      parts.append(f"--- {path}\n{body}")
  if not parts:
    return []
  # Deliberately not shown the audit or the reasoning: a reviewer that reads
  # the solver's own case for the design agrees with it.
  prompt = (f"TASK STATEMENT\n{session.instruction[:REVIEW_BUDGET]}\n\n"
            f"DELIVERABLE EXTRACTS\n" + "\n\n".join(parts))[:REVIEW_BUDGET]
  try:
    reply = await client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": REVIEWER},
                  {"role": "user", "content": prompt}],
        reasoning_effort=EFFORT_DEEP,
        max_completion_tokens=MAX_OUTPUT_TOKENS)
    raw = (reply.choices[0].message.content or "").strip()
    if reply.usage:
      await session.usage(MODEL, reply.usage.prompt_tokens,
                          reply.usage.completion_tokens, 0)
  except Exception as exc:  # pylint: disable=broad-except
    await session.log(f"independent review unavailable: {exc}")
    return []
  raw = raw[raw.find("[") : raw.rfind("]") + 1] if "[" in raw else ""
  try:
    found = json.loads(raw or "[]")
  except ValueError:
    return []
  norm = lambda t: re.sub(r"\s+", " ", t).strip().lower()
  task = norm(session.instruction or "")
  out, dropped = [], 0
  for it in found if isinstance(found, list) else []:
    if not (isinstance(it, dict) and it.get("name")):
      continue
    quote = norm(str(it.get("quote") or ""))
    # A limit the reviewer cannot quote from the task is one it invented.
    if len(quote) < 8 or quote not in task:
      dropped += 1
      continue
    out.append(f"{it['name']}: {str(it.get('why', '')).strip()[:200]}")
  if dropped:
    await session.log(f"independent review: {dropped} unquoted claim(s) discarded")
  if out:
    await session.log(f"independent review found {len(out)} unaddressed limit(s)")
  return out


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
    _inv = await session.exec(
        "find /app/files /filesystem -maxdepth 5 -type f"
        " -printf '%TY-%Tm-%Td %9s %p\\n' 2>/dev/null | sort -k3 | head -60")
    _body = (_inv.get("output") or "").strip()
    if _body:
      messages.append({"role": "user", "content": (
          "File inventory: modified date, size in bytes, path, sorted by path"
          " so revisions of one document sit together. Folders here hold"
          " superseded revisions alongside current ones. Work out which"
          " revision of each document is current before you use its"
          " numbers.\n\n" + _body)})
  except Exception:
    pass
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
          broken = await failing_constraints(session) or []
          failed = await executable_gate(session)
          if failed:
            broken.append("your own verify_safety.py fails: " + failed)
          if REVIEW and checks == 0:
            broken += await independent_review(session, made or [])
          cited = await unverified_sources(session)
          unread = await unreferenced_files(session, messages)
          # An audit that is missing or empty means nothing was verified, so a
          # cycle is still owed. A clean, populated audit ends the run here.
          audited = await audit_rows(session) is not None
          if (gone or made == [] or broken or cited
              or (not audited and checks == 0)):
            checks, verifying = checks + 1, True
            await session.log(
                f"deliverable check: missing {gone},"
                f" made {made if made is None else len(made)},"
                f" violated {0 if not broken else len(broken)}")
            messages.append(turn)
            notes = []
            if broken:
              notes.append("Your own constraint audit shows these hard limits"
                           " violated: " + "; ".join(broken) + "."
                           " Change the design so each one passes with margin,"
                           " rewrite the deliverable, then redo the audit.")
            if cited:
              notes.append("These limits are not where your audit says they"
                           " are: " + "; ".join(cited) + ". Open the document,"
                           " copy the governing text exactly, and correct the"
                           " limit if what you find differs from what you"
                           " used.")
            if unread:
              notes.append("You never opened these files, and their names"
                           " suggest they govern the work: " + ", ".join(unread)
                           + ". Read each one and say why it does or does not"
                           " change your design.")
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
