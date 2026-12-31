"""What CONTEXT would have changed in saved rollouts: replay_context.py RUNS_DIR. Free.

Rebuilds each conversation, runs the real compaction on it, and prices the input
with a perfect cache: only what differs from the last request is paid in full.
"""
import asyncio, glob, json, os, statistics as st, sys
from common import ROOT, Session
sys.path.insert(0, ROOT)
import context
FULL, CACHED = 0.75e-6 * 92.946, 0.075e-6 * 92.946  # Rs per token, gemini-3.8-flash


class Null(Session):
  async def write_file(self, *_):
    pass


def turns(path):
  out = []
  for s in json.load(open(path))["steps"]:
    if s["source"] != "agent":
      out.append([{"role": "user", "content": (s.get("message") or "") + "s" * 6000}])
      continue
    calls = s.get("tool_calls") or []
    out.append([{"role": "assistant", "content": s.get("message") or "", "tool_calls": calls}] + [
        {"role": "tool", "content": str(r.get("content") or "")}
        for r in (s.get("observation") or {}).get("results", [])])
  return out


async def price(ts, rate, on):
  c, m, sizes, prev = context.Compactor(Null("/")), [], [], []
  rs = fresh = cuts = 0
  for t in ts:
    if t[0]["role"] == "assistant":
      if on and sizes and await c.step(m, int(sum(sizes) * rate)):
        cuts += 1
        sizes = [context.size(x) for x in m]
      now = [json.dumps(x) for x in m]
      same = next((i for i, (a, b) in enumerate(zip(prev, now)) if a != b), min(len(prev), len(now)))
      hit = sum(sizes[:same]) * rate
      new = sum(sizes[same:]) * rate
      rs, fresh, prev = rs + hit * CACHED + new * FULL, fresh + new, now
    m += [dict(x) for x in t]
    sizes += [context.size(x) for x in t]
  return rs, fresh, cuts, sum(sizes) * rate


async def main(runs):
  rows = []
  for p in glob.glob(runs + "/*/attempt*/jobs/dev/*__*/agent/trajectory.json"):
    r = json.load(open(os.path.dirname(os.path.dirname(p)) + "/result.json")).get("agent_result") or {}
    if not r.get("n_input_tokens"):
      continue
    ts, seen, total = turns(p), 0, 0
    for t in ts:
      total += seen if t[0]["role"] == "assistant" else 0
      seen += sum(context.size(x) for x in t)
    rate = r["n_input_tokens"] / total
    a, b = await price(ts, rate, False), await price(ts, rate, True)
    rows.append((a[3], a, b, "/".join(p[len(runs) + 1:].split("/")[i][-30:] for i in (0, 4))))
  hit = sorted((r for r in rows if r[2][2]), reverse=True)
  print(len(rows), "rollouts, compacted in", len(hit))
  for peak, a, b, n in hit:
    print(f"{n}: end size {a[3]:.0f} -> {b[3]:.0f}, cuts {b[2]}, input Rs {a[0]:.1f} -> {b[0]:.1f}, uncached {a[1]:.0f} -> {b[1]:.0f}")
  if hit:
    print("mean change Rs", round(st.mean(b[0] - a[0] for _, a, b, _ in hit), 2), "uncached", round(st.mean(b[1] - a[1] for _, a, b, _ in hit)))

asyncio.run(main(os.path.expanduser(sys.argv[1])))
