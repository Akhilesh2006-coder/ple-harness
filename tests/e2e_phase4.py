"""Indexes the files of a real task container: e2e_phase4.py CONTAINER ROOTS QUERY... Free."""
import asyncio, base64, os, resource, subprocess, sys, time
sys.dont_write_bytecode = True
os.environ["INDEX"] = "1"
from common import ROOT, Session
sys.path.insert(0, ROOT)
import finder
C = sys.argv[1]


class Box(Session):
  async def _run(self, *a, inp=None):
    return await asyncio.to_thread(subprocess.run, ["docker", "exec", "-i", C, *a], input=inp, capture_output=True)

  async def exec(self, c, timeout_sec=120):
    p = await self._run("bash", "-c", c)
    return {"exit_code": p.returncode, "output": (p.stdout + p.stderr).decode("utf-8", "replace")}

  async def read_result(self, path):
    p = await self._run("cat", path)
    d = p.stdout
    return {"ok": not p.returncode, "error": p.stderr.decode(), "size": len(d), "truncated": len(d) > 10**7,
            "content_b64": base64.b64encode(d[:10**7]).decode()}

  async def write_file(self, path, data):
    await self._run("bash", "-c", f"cat > '{path}'", inp=data)


async def main():
  s = Box("/")
  x = finder.Index(s, sys.argv[2])
  t = time.monotonic()
  await x.start()
  listed = time.monotonic() - t
  await x.task
  print(f"{C}: listing {listed:.1f} s, whole index {time.monotonic() - t:.1f} s,"
        f" db {os.path.getsize(x.dir + '/index.db') / 1e6:.1f} MB,"
        f" reader peak {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024} MB")
  print(s.logs[-1][:400])
  for q in sys.argv[3:]:
    t = time.monotonic()
    out = await x.search({"query": q})
    print(f"--- {q!r}: {len(out)} chars, {(time.monotonic() - t) * 1000:.0f} ms\n{out[:420]} ... {out[-190:]}")
  got = (await s.exec("cat " + finder.NOT_INDEXED))["output"]
  print("--- not_indexed.txt,", len(got), "chars\n" + "\n".join(x[:230] for x in got.splitlines()[:14]))
  await x.close()
asyncio.run(main())
