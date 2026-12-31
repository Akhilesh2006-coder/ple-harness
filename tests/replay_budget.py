"""How would BUDGET end saved rollouts? replay_budget.py RUNS_DIR [CEILING]. Free.

Replays every rollout's own calls and results, whatever the harness tells the
model, and invents the token counts: size from the text, cached from the prefix
shared with the last request, and a full cache miss on every MISS-th call.
"""
import asyncio, glob, json, os, statistics as st, sys, types
from concurrent.futures import ProcessPoolExecutor
os.environ["BUDGET"] = os.environ["CONTEXT"] = os.environ["STOP_GUARD"] = "1"
os.environ["WORK_BUDGET_SEC"] = "20000"
from common import ROOT, Message, call
sys.path.insert(0, ROOT)
from replay_loop import OWN, Recorded
MISS = 9
HIDDEN = os.environ.get("HIDDEN", "1") == "1"
OURS = ("find /app /filesystem", "stat -c")


def run(job):
  path, ceiling, rate, phase = job
  os.environ["TOKEN_CEILING"] = str(ceiling)
  import serve
  serve.TOKEN_CEILING = ceiling
  steps, script, results = json.load(open(path))["steps"], [], {}
  for s in steps[1:]:
    for c in s.get("tool_calls") or []:
      cmd = c["arguments"].get("command")
      if c["function_name"] == "exec" and cmd and not OWN.search(cmd) and not cmd.startswith(OURS):
        got = (s.get("observation") or {}).get("results") or [{}]
        results.setdefault(cmd, []).append(str(got[0].get("content") or ""))
        script.append(("bash", {"command": cmd}))
  sess, log = Recorded(steps[0]["message"], results), {"used": 0, "prev": [], "n": 0, "warned": None, "none": False, "top": 0}

  async def create(**k):
    now = [json.dumps(m) for m in k["messages"]]
    same = next((i for i, (a, b) in enumerate(zip(log["prev"], now)) if a != b), min(len(now), len(log["prev"])))
    size = int(sum(map(len, now)) * rate) + 800
    log["top"] = max(log["top"], size)
    hit = 0 if (log["n"] + phase) % MISS == 0 else int(sum(map(len, now[:same])) * rate)
    if any("token budget is almost used" in x for x in now) and log["warned"] is None:
      log["warned"] = log["n"]
    end = k["tool_choice"] == "none" or log["n"] >= len(script)
    m = Message("the summary") if end else call(script[log["n"]])
    out = min(k["max_completion_tokens"], 400 + int(len(json.dumps(m.model_dump())) * rate))
    # thinking the endpoint shows only in the total; now and then twice the limit
    think = (k["max_completion_tokens"] * 2 - out if log["n"] % 11 == 5 else min(1500, k["max_completion_tokens"] - out)) if HIDDEN else 0
    log["used"] += size - hit + out + think
    log.update(prev=now, n=log["n"] + 1, none=k["tool_choice"] == "none")
    assert k["max_completion_tokens"] > 0
    assert log["used"] - out - think + k["max_completion_tokens"] * 2 <= ceiling, "a longer answer could pass the ceiling"
    ids = {c["id"] for x in k["messages"] for c in x.get("tool_calls") or []}
    assert all(x["tool_call_id"] in ids for x in k["messages"] if x["role"] == "tool"), "orphan result"
    return types.SimpleNamespace(
        usage=types.SimpleNamespace(prompt_tokens=size, completion_tokens=out, total_tokens=size + out + think,
                                    prompt_tokens_details=types.SimpleNamespace(cached_tokens=hit)),
        choices=[types.SimpleNamespace(message=m, finish_reason="stop")])
  serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
  try:
    final = asyncio.run(serve.solve(sess))
  except Exception as e:  # pylint: disable=broad-except
    return path, {"error": f"{type(e).__name__}: {e}"[:200]}
  return path, {"used": log["used"], "calls": log["n"], "of": len(script), "after": None if log["warned"] is None else log["n"] - log["warned"],
                "forced": log["none"], "summary": final.startswith("the summary"), "top": log["top"]}


if __name__ == "__main__":
  runs, ceiling = os.path.expanduser(sys.argv[1]), int((sys.argv + ["700000"])[2])
  jobs = []
  for p in glob.glob(runs + "/*/attempt*/jobs/dev/*__*/agent/trajectory.json"):
    for rate in (0.3, 0.6):  # numbers and code take more tokens than prose
      for phase in (0, 4):
        jobs.append((p, ceiling, rate, phase))
  with ProcessPoolExecutor(5) as ex:
    got = list(ex.map(run, jobs, chunksize=4))
  bad = [(p, r) for p, r in got if "error" in r]
  ok = [(p, r) for p, r in got if "error" not in r]
  cut = [r for _, r in ok if r["after"] is not None]
  print(len(got), "replays,", len(bad), "errors; most used", max(r["used"] for _, r in ok), "of", ceiling)
  print("warned:", len(cut), "calls after the warning, least/median:", min((r["after"] for r in cut), default=None),
        st.median([r["after"] for r in cut] or [0]), "| forced stops:", sum(r["forced"] for r in cut),
        "least calls before a forced stop:", min((r["after"] for r in cut if r["forced"]), default=None))
  print("ended without a summary:", sum(not r["summary"] for _, r in ok), "| largest request", max(r["top"] for _, r in ok))
  for p, r in bad[:5]:
    print("ERROR", p[len(runs):][:60], r)
  for p, r in ok:
    if "v2all" in p:
      print(p.split("/dev/")[1][:16], r)
