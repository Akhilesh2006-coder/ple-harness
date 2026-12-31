"""The second reader on saved drafts: review_saved.py ROOT RUN_FOLDER... [--pay]

ROOT is a folder with the task's input files. Without --pay nothing is sent: it
prints the size and the most each call can cost at gemini-3.8-flash prices. With
--pay it makes ONE PAID CALL for each run folder and prints what the reader said.
"""
import asyncio, glob, json, os, sys
sys.dont_write_bytecode = True
os.environ["REVIEWER"] = "1"
pay = "--pay" in sys.argv
if not pay:
  import common
from common import ROOT, Session
sys.path.insert(0, ROOT)
import finder, review
RS = 92.946 / 1e6


async def main(root, runs):
  s = Session("/")
  index = finder.Index(s, root, quiet=True)
  await index.start()
  await index.task
  if pay:
    import openai
    client = openai.AsyncOpenAI(max_retries=0, timeout=600)  # one request each

  async def one(d):
    t = Session("/", json.load(open(d + "/agent/trajectory.json"))["steps"][0]["message"])
    opened = open(d + "/agent/trajectory.json").read()
    made = [p for p in glob.glob(d + "/deliverables/files/**/*", recursive=True) if os.path.isfile(p)]
    desk = review.Desk(t, index)
    ask = await desk.request(made, open(d + "/deliverables/final_message.md").read(), opened)
    size = len(json.dumps(ask)) / 3.6
    if not pay:
      return f"{d}\n  about {size:.0f} tokens in, at most Rs {(size * 1.1 * .75 + 2 * review.MAX_OUTPUT * 3.75) * RS:.1f} if thinking doubles"
    costs = []

    async def create(**k):
      got = await client.chat.completions.create(**k)
      costs.append(got.usage)
      out = os.environ.get("SAVE_TO")
      if out:  # the whole answer, as it came
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, d.split("/runs/")[-1].replace("/", "_") + f".{len(costs)}.json"), "w") as f:
          json.dump(got.model_dump(), f, indent=1)
      return got

    async def spent(usage):
      pass
    text = await desk.consult(ask, create, os.environ["MODEL_NAME"], lambda: 1e9, lambda: True, spent, tries=1)
    rs = sum((u.prompt_tokens * .75 + (u.total_tokens - u.prompt_tokens) * 3.75) * RS for u in costs)
    return f"{d}\n  {len(costs)} call(s), Rs {rs:.1f} with thinking\n  " + "\n  ".join(x[:200] for x in t.logs) + "\n" + text
  for d, text in zip(runs, await asyncio.gather(*map(one, runs), return_exceptions=True)):
    print(text if isinstance(text, str) else f"{d}\n  failed: {type(text).__name__}: {str(text)[:300]}", flush=True)
  await index.close()

args = [a for a in sys.argv[1:] if a != "--pay"]
asyncio.run(main(args[0], args[1:]))
