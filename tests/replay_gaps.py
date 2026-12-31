"""What would STOP_GUARD and KEEPER do with the files saved rollouts left? Free.

replay_gaps.py RUNS_DIR: rebuilds each rollout's end state in a folder and asks.
Task inputs that are not on this machine cannot be told from deliverables.
"""
import asyncio, collections, glob, json, os, re, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from common import ROOT, Session
sys.path.insert(0, ROOT)
import keeper


class Moved(Session):
  """The container's absolute paths, under a folder."""

  def __init__(self, top, text, wd):
    super().__init__(top + wd, text)
    self.top = top

  def _in(self, p):
    return p if p.startswith(self.top) else self.top + p

  async def exec(self, command, timeout_sec=120):
    c = command.replace("find /", f"find {self.top}/").replace(" /filesystem", f" {self.top}/filesystem")
    c = c.replace("test -s ", "cd / && test -s ").replace(keeper.START, self.top + "/start")
    if "test -s" in c:
      p = c.split("test -s ")[1].split(" && ")[0].strip("'")
      return {"exit_code": 0, "output": "OK" if os.path.exists(self._in(p)) and os.path.getsize(self._in(p)) else ""}
    got = await super().exec(c)
    return {**got, "output": got["output"].replace(self.top, "")}

  async def read_file(self, path):
    return await super().read_file(self._in(path))

  async def write_file(self, path, data):
    os.makedirs(os.path.dirname(self._in(path)), exist_ok=True)
    with open(self._in(path), "wb") as f:
      f.write(data)


async def one(d, runs):
  task = json.load(open(d + "/result.json")).get("task_name", "").split("/")[-1] or os.path.basename(d).split("__")[0]
  src = glob.glob(f"{runs}/*/tasks/{os.path.basename(d).split('__')[0]}*")
  if not src:
    return None
  text, toml = open(src[0] + "/instruction.md").read(), open(src[0] + "/task.toml").read()
  wd = toml.split('\nworkdir = "')[1].split('"')[0] if '\nworkdir = "' in toml else "/app"
  top = tempfile.mkdtemp()
  os.makedirs(top + wd, exist_ok=True)
  os.makedirs(top + "/app", exist_ok=True)
  if os.path.isdir(src[0] + "/environment/files"):
    shutil.copytree(src[0] + "/environment/files", top + "/filesystem", dirs_exist_ok=True)
  # inputs that are in the task container but not on this machine
  for n in keeper.named(text):
    if re.search(r"task\.md$|template|schema\.json|^docs/|agent_view|^handover/", n, re.I):
      p = os.path.join(top + wd, n)
      os.makedirs(os.path.dirname(p), exist_ok=True)
      open(p, "w").write("input")
  s = Moved(top, text, wd)
  o = keeper.Outputs(s, "/app /filesystem")
  await o.start()
  open(top + "/start", "w").close()
  await asyncio.sleep(.02)
  if os.path.isdir(d + "/deliverables/files"):
    shutil.copytree(d + "/deliverables/files", top, dirs_exist_ok=True, copy_function=shutil.copyfile)
  gaps = await o.gaps()
  notes = await o.at_exit()
  o.close()
  shutil.rmtree(top)
  score = None
  for f in ("reward.json", "reward.txt"):
    if os.path.exists(f"{d}/verifier/{f}"):
      v = json.loads(open(f"{d}/verifier/{f}").read())
      score = v["reward"] if isinstance(v, dict) else v
      break
  return {"names": o.names, "members": o.members, "gaps": gaps, "exit": notes, "score": score}


def run(a):
  try:
    return a[0], asyncio.run(one(*a))
  except Exception as e:
    return a[0], {"error": f"{type(e).__name__}: {e}"}


if __name__ == "__main__":
  runs = os.path.expanduser(sys.argv[1])
  ds = [d for d in sorted(glob.glob(runs + "/*/attempt*/jobs/dev/*__*")) if os.path.exists(d + "/agent/trajectory.json")]
  n, seen = collections.Counter(), set()
  with ProcessPoolExecutor(5) as ex:
    for d, r in ex.map(run, [(d, runs) for d in ds]):
      if r is None:
        n["no task text"] += 1
        continue
      n["rollouts"] += 1
      t = os.path.basename(d).split("__")[0]
      if "error" in r:
        n["error"] += 1
        print("ERROR", d[len(runs) + 1:], r["error"])
        continue
      if t not in seen:
        seen.add(t)
        print("TASK", t, r["names"], "holding", r["members"][:12])
      n["gap"] += bool(r["gaps"])
      n["gap, but scored"] += bool(r["gaps"] and r["score"])
      if r["gaps"] or r["exit"]:
        print("  GAP", d[len(runs) + 1:].split("/")[0], t, "score", r["score"], r["gaps"], "| EXIT", r["exit"])
  print(dict(n))
