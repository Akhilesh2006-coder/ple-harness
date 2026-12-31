"""STOP_GUARD and KEEPER against a real task container. No model calls.

e2e_phase1.py CONTAINER: a running heat-rejection task container.
"""
import asyncio, io, os, subprocess, sys, time, types, zipfile
os.environ.update(MODEL_NAME="gemini-3.8-flash", OPENAI_API_KEY="x", OPENAI_BASE_URL="http://127.0.0.1:9/v1",
                  WORK_BUDGET_SEC="1200", STOP_GUARD="1", KEEPER="1", BUDGET="1")
sys.dont_write_bytecode = True
from common import ROOT, Message, call, good
sys.path.insert(0, ROOT)
import keeper, serve
C = sys.argv[1]
TOP = "/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind"


def sh(c, inp=None):
  return subprocess.run(["docker", "exec", "-i", C, "bash", "-c", c], input=inp, capture_output=True)


class Sess:
  workdir, mcp_servers, final_message = "/filesystem", [], ""

  def __init__(self, text):
    self.instruction, self.logs, self.left, self.spent = text, [], 7200, 0.0

  def time_left(self):
    return self.left

  async def log(self, x):
    self.logs.append(x)

  async def usage(self, *a):
    pass

  async def exec(self, c, timeout_sec=120):
    p = await asyncio.to_thread(sh, c)
    return {"exit_code": p.returncode, "output": (p.stdout + p.stderr).decode()[:100000], "truncated": len(p.stdout) > 100000}

  async def read_file(self, p):
    r = await asyncio.to_thread(sh, f"cat '{p}'")
    if r.returncode:
      raise serve.taskbridge.TaskError(r.stderr.decode())
    return r.stdout

  async def write_file(self, p, data):
    await asyncio.to_thread(sh, f"mkdir -p \"$(dirname '{p}')\" && cat > '{p}'", data)


async def main():
  text = open(sys.argv[2]).read()
  s = Sess(text)
  files = {f"{TOP}/CT_CALC_{p}.xlsx": good("xlsx", 200) for p in ("CUP", "LAB", "ANNEX")}
  files.update({f"{TOP}/CT_SCHEDULE_{p}.dxf": good("dxf", 200) for p in ("CUP", "LAB", "ANNEX")})
  files["/filesystem/constraint_register.csv"] = b"id,clause,status\n" + b"1,2-4,met\n" * 50
  files["/filesystem/generate_all.py"] = b"print()\n"
  steps, sent = [], []
  clock = {}

  for n in ("start", "after_turn", "at_exit"):
    def timed(real, n=n):
      async def f(self):
        t = time.monotonic()
        try:
          return await real(self)
        finally:
          clock.setdefault(n, []).append(time.monotonic() - t)
      return f
    setattr(keeper.Outputs, n, timed(getattr(keeper.Outputs, n)))

  async def create(**k):
    sent.append(k["messages"][-1]["content"])
    i = len(sent)
    if i == 2:
      for p, d in files.items():
        await s.write_file(p, d)
    if i == 4:
      await s.write_file(f"{TOP}/CT_SCHEDULE_LAB.dxf", b"0\nSECTION\njunk")
    if i == 6:
      s.left = 5800  # past the work limit: the harness wraps up, no gate runs
    m = call(("bash", {"command": f"echo {i}"})) if i < 7 else Message("summary")
    return types.SimpleNamespace(usage=None, choices=[types.SimpleNamespace(message=m, finish_reason="stop")])
  serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
  out = await serve.solve(s)
  z = zipfile.ZipFile(io.BytesIO(await s.read_file(f"{TOP}/output/submission.zip")))
  print("\n".join(x[:260] for x in s.logs if "keeper" in x or "required" in x))
  print(sorted(z.namelist()))
  print(out[-330:])
  assert len(z.namelist()) == 7, z.namelist()
  assert keeper.measure("submission.zip", await s.read_file(f"{TOP}/output/submission.zip"))[0] == []
  assert z.read("CT_SCHEDULE_LAB.dxf") == files[f"{TOP}/CT_SCHEDULE_LAB.dxf"]
  print({k: f"n={len(v)} mean={sum(v)/len(v):.2f}s max={max(v):.2f}s" for k, v in clock.items()})
  print("E2E PASS")
asyncio.run(main())
