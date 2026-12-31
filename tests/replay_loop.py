"""Feeds saved rollouts through a harness: replay_loop.py HOME RUNS_DIR. Free.

Replays each recorded tool call and its recorded result, and prints one line per
rollout with a hash and the size of every request the harness would have sent.
Compare the output of two harnesses, or of two switch settings.
"""
import asyncio, glob, hashlib, json, os, re, sys, types
from common import Message, Session, call

OWN = re.compile(r"touch /tmp/\.ple_start|test -e /tmp/\.ple_start|test -s ")


class Recorded(Session):
  """Answers the model's calls from the record and the harness's own itself."""

  def __init__(self, text, results):
    super().__init__("/filesystem", text)
    self.results = results

  async def exec(self, command, timeout_sec=120):
    if command in self.results and self.results[command]:
      got = self.results[command].pop(0)
      m = re.match(r"exit_code=(-?\d+)\n", got)
      return {"exit_code": int(m[1]) if m else 0, "output": got[m.end():] if m else got}
    if "touch /tmp/.ple_start" in command or command.startswith("test -s"):
      return {"exit_code": 0, "output": "OK\n"}
    if "-newer /tmp/.ple_start" in command:
      return {"exit_code": 0, "output": "/filesystem/made.md\n"}
    return {"exit_code": 0, "output": ""}


async def one(serve, path):
  with open(path) as f:
    steps = json.load(f)["steps"]
  script, results = [], {}
  for s in steps[1:]:
    for c in s.get("tool_calls") or []:
      cmd = c["arguments"].get("command")
      if c["function_name"] == "exec" and cmd and not OWN.search(cmd):
        got = (s.get("observation") or {}).get("results") or [{}]
        results.setdefault(cmd, []).append(str(got[0].get("content") or ""))
        script.append(call(("bash", {"command": cmd})))
  final = next((s["message"] for s in reversed(steps[1:]) if s.get("message")), "done")
  script += [Message(final)] * 4
  replies, h, n = iter(script), hashlib.sha256(), [0, 0, 0]
  for i, m in enumerate(script):  # the same ids in every process
    for t in m.tool_calls or []:
      t["id"] = f"c{i}"

  async def create(**k):
    data = json.dumps(k, sort_keys=True).encode()
    h.update(data)
    n[0] += 1
    n[1] += len(data)
    n[2] = len(data)
    return types.SimpleNamespace(usage=None, choices=[types.SimpleNamespace(
        message=next(replies), finish_reason="stop")])
  serve.client = types.SimpleNamespace(
      chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
  s = Recorded(steps[0]["message"], results)
  out = await serve.solve(s)
  h.update(out.encode())
  return {"calls": len(script) - 4, "requests": n[0], "chars": n[1],
          "last": n[2], "hash": h.hexdigest()[:16]}


async def main(home, runs):
  sys.path.insert(0, home)
  import serve
  for p in sorted(glob.glob(runs + "/*/attempt*/jobs/dev/*__*/agent/trajectory.json")):
    try:
      r = await one(serve, p)
    except Exception as exc:  # pylint: disable=broad-except
      r = {"error": f"{type(exc).__name__}: {exc}"[:200]}
    print("/".join(p[len(runs) + 1:].split("/")[i] for i in (0, 1, 4)), json.dumps(r), flush=True)


if __name__ == "__main__":
  asyncio.run(main(os.path.expanduser(sys.argv[1]), os.path.expanduser(sys.argv[2])))
