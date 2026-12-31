"""view_image on the real drawings of a task container. No model calls.

e2e_phase3.py CONTAINER OUT_DIR: draws the pages with the least text.
"""
import asyncio, base64, os, subprocess, sys, time
sys.dont_write_bytecode = True
os.environ["VISION"] = "1"
from common import ROOT, Session
sys.path.insert(0, ROOT)
import looker
C, OUT = sys.argv[1:3]


class Box(Session):
  async def exec(self, c, timeout_sec=120):
    p = await asyncio.to_thread(subprocess.run, ["docker", "exec", C, "bash", "-c", c], capture_output=True)
    return {"exit_code": p.returncode, "output": (p.stdout + p.stderr).decode("utf-8", "replace")}

  async def read_result(self, path):
    p = await asyncio.to_thread(subprocess.run, ["docker", "exec", C, "cat", path], capture_output=True)
    d = p.stdout
    return {"ok": not p.returncode, "error": p.stderr.decode(), "size": len(d), "truncated": len(d) > 10**7,
            "content_b64": base64.b64encode(d[:10**7]).decode()}


async def main():
  s = Box("/filesystem")
  py = ("import fitz,glob\nr=[]\nfor f in glob.glob('/filesystem/**/*.pdf',recursive=True):\n"
        "  d=fitz.open(f)\n  for p in list(d)[:40]:\n    if p.rect.width>900 or len(p.get_text())<50: r.append((f,p.number+1,len(p.get_text())))\n"
        "r.sort(key=lambda x:x[2]);print(len(r));[print(*x,sep='\\t') for x in r[::max(1,len(r)//9)]]")
  got = (await s.exec(f"python3 - <<'X'\n{py}\nX"))["output"].splitlines()
  got = [x for x in got if x.isdigit() or x.count("\t") == 2]
  print("large or textless pages:", got[0])
  e, times, sizes = looker.Eyes(s), [], []
  for i, line in enumerate(got[1:10]):
    path, page, _ = line.split("\t")
    for region in (None, [.5, .5, .75, .75]):
      t = time.monotonic()
      said = await e.view({"path": path, "page": int(page), "region": region})
      times.append(time.monotonic() - t)
      if said.startswith("error"):
        print(said)
        continue
      png = base64.b64decode(e.message()["content"][1]["image_url"]["url"].split(",")[1])
      sizes.append(len(png))
      open(f"{OUT}/v{i}{'z' if region else ''}.png", "wb").write(png)
      if i < 3:
        print(said, "| tokens at most", e.tokens)
      e.clear()
  await e.close()
  print(f"{len(sizes)} images, mean {sum(times)/len(times):.2f} s, max {max(times):.2f} s, largest {max(sizes)//1000} kB")
asyncio.run(main())
