"""STOP_GUARD, KEEPER and BUDGET. Offline: scripted replies, local folders."""
import asyncio, base64, io, json, os, shutil, subprocess, sys, tempfile, types, unittest, zipfile
from concurrent.futures import ThreadPoolExecutor
from common import ROOT, Message, Session, call, drive, good, zipped
sys.path.insert(0, ROOT)
import keeper

BASE = os.environ.get("BASELINE", os.path.expanduser("~/my-harness"))
FLAGS = ("STOP_GUARD", "KEEPER", "BUDGET", "FORMATS", "VISION", "INDEX", "CONTEXT", "VERIFY")
HAND_DXF = b"0\nSECTION\n2\nENTITIES\n0\nLWPOLYLINE\n8\n0\n90\n4\n0\nENDSEC\n0\nEOF\n"


class Names(unittest.TestCase):

  def test_named(self):
    f = keeper.named
    self.assertEqual(f("Save it as /filesystem/A_Memo.docx."), ["/filesystem/A_Memo.docx"])
    self.assertEqual(f("write `output/submission.zip` now"), ["output/submission.zip"])
    self.assertEqual(f("into `Letters Out/Client/Memo.docx`"), ["Letters Out/Client/Memo.docx"])
    self.assertEqual(f("see https://a.b/c.pdf"), [])
    self.assertEqual(f("to argv[1] (default `output/model.ifc`)"), [])
    self.assertEqual(f("**A log (optional side file)** - You may write `output/log.json` too"), [])
    self.assertEqual(f("6. A log (optional side file)\nWrite a JSON file (output/log.json)"), [])
    self.assertEqual(f("The cover is optional. Write `a.docx`"), ["a.docx"])
    self.assertEqual(f("`CT_CALC_<P>.xlsx`"), ["CT_CALC_<P>.xlsx"])
    for n in ("CT_CALC_<P>.xlsx", "CT_CALC_P.xlsx", "CT_CALC_{plant}.xlsx"):
      self.assertEqual(keeper.wildcard(n), "CT_CALC_*.xlsx")
    self.assertEqual(keeper.wildcard("E-621_wire_schedule.dxf"), "E-621_wire_schedule.dxf")


class Budget(unittest.TestCase):

  def test_only_uncached_and_output_count(self):
    import context, serve
    serve.context = context  # serve loads it only when a flag asks for it
    use = lambda p, c, hit, think=None: types.SimpleNamespace(
        prompt_tokens=p, completion_tokens=c, prompt_tokens_details=types.SimpleNamespace(cached_tokens=hit),
        **({} if think is None else {"total_tokens": p + c + think}))
    m, msgs = serve.Meter(), [{"role": "user", "content": "x"}]
    was, serve.TOKEN_CEILING = serve.TOKEN_CEILING, 1000000
    self.addCleanup(setattr, serve, "TOKEN_CEILING", was)
    for _ in range(58):  # a median past run: 3.2M input, nearly all cached
      m.add(use(55000, 600, 50000), msgs)
    self.assertEqual(m.used, 58 * 5600)
    self.assertFalse(m.must_finish(msgs))
    while not m.must_finish(msgs):
      m.add(use(55000, 600, 50000), msgs)
    m.add(use(55000, 600, 0), msgs)  # a miss right then
    self.assertGreater(1000000 - m.used, 190000)  # and the last phase still fits
    m = serve.Meter()
    m.add(use(55000, 600, 50000, 13000), msgs)  # thinking shows only in the total
    self.assertEqual(m.used, 18600)
    self.assertEqual(m.last, 55600)  # it does not stay in the conversation
    m = serve.Meter()
    m.add(use(55000, 600, 50000, 0), msgs)  # an endpoint whose total adds up
    self.assertEqual(m.used, 5600)


class Keep(unittest.IsolatedAsyncioTestCase):

  async def asyncSetUp(self):
    self.d = tempfile.mkdtemp()
    self.mark = os.path.join(self.d, ".start")
    self.start_was, keeper.START = keeper.START, self.mark

  async def asyncTearDown(self):
    keeper.START = self.start_was
    self.o.close()
    shutil.rmtree(self.d)

  async def begin(self, text, inputs=(), keep=True):
    for n in inputs:
      self.put(n, b"input")
    self.s = Session(self.d, text.replace("$D", self.d))
    self.o = keeper.Outputs(self.s, self.d, keep)
    await self.o.start()
    open(self.mark, "w").close()
    await asyncio.sleep(.02)

  def put(self, n, data):
    p = os.path.join(self.d, n)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)

  def get(self, n):
    return open(os.path.join(self.d, n), "rb").read()

  async def test_inputs_are_not_required(self):
    await self.begin("Read task.md, fill in t/form_TEMPLATE.xlsx, write out/a.docx",
                     ["task.md", "t/form_TEMPLATE.xlsx"])
    self.assertEqual(self.o.names, ["out/a.docx"])

  async def test_gaps_name_the_problem(self):
    await self.begin("Write `out/s.zip` with plan.dxf, notes.md and calc_<P>.xlsx")
    self.assertIn("missing or empty", (await self.o.gaps())[0])
    self.put("out/s.zip", b"")
    self.assertIn("empty", (await self.o.gaps())[0])
    self.put("out/s.zip", zipped({"plan.dxf": HAND_DXF, "notes.md": b"x"}))
    got = await self.o.gaps()
    self.assertIn("plan.dxf: does not open", got[0])
    self.put("out/s.zip", zipped({"plan.dxf": good("dxf"), "calc_A.xlsx": good("xlsx")}))
    self.assertIn("notes.md, not in the zip", (await self.o.gaps())[0])
    self.put("out/s.zip", zipped({"plan.dxf": good("dxf"), "calc_A.xlsx": good("xlsx"), "notes.md": b"x"}))
    self.assertEqual(await self.o.gaps(), [])

  async def test_a_name_without_a_folder_can_be_anywhere(self):
    await self.begin("Title it Item_Memo.docx")
    self.assertIn("not written", (await self.o.gaps())[0])
    self.put("deep/er/Item_Memo.docx", good("docx"))
    self.assertEqual(await self.o.gaps(), [])

  async def test_guard_alone_accepts_a_shorter_file(self):
    await self.begin("Write $D/a.docx", keep=False)
    self.put("a.docx", good("docx", 400))
    self.assertEqual(await self.o.gaps(), [])
    self.put("a.docx", good("docx", 20))
    self.assertEqual(await self.o.gaps(), [])

  async def test_damage_is_undone_and_said(self):
    await self.begin("Write $D/a.docx")
    first = good("docx", 100)
    self.put("a.docx", first)
    self.assertEqual(await self.o.after_turn(), [])
    for harm in (lambda: self.put("a.docx", b"<html>"), lambda: self.put("a.docx", b""),
                 lambda: os.unlink(self.d + "/a.docx")):
      harm()
      said = await self.o.after_turn()
      self.assertEqual(len(said), 1)
      self.assertIn("back in place", said[0])
      self.assertEqual(self.get("a.docx"), first)
      self.assertEqual(await self.o.after_turn(), [])

  async def test_better_version_becomes_the_mark(self):
    await self.begin("Write $D/a.docx")
    for n in (50, 100, 70):  # a modest trim is an edit, not damage
      self.put("a.docx", good("docx", n))
      self.assertEqual(await self.o.after_turn(), [])
    now = self.get("a.docx")
    self.put("a.docx", b"junk")
    await self.o.after_turn()
    self.assertEqual(self.get("a.docx"), now)

  async def test_big_loss_is_undone_once_then_accepted(self):
    await self.begin("Write $D/a.docx")
    self.put("a.docx", good("docx", 200))
    await self.o.after_turn()
    small = good("docx", 20)
    self.put("a.docx", small)
    self.assertIn("more than half", (await self.o.after_turn())[0])
    self.assertNotEqual(self.get("a.docx"), small)
    await asyncio.sleep(.02)
    self.put("a.docx", small)  # the model means it
    self.assertEqual(await self.o.after_turn(), [])
    self.assertEqual(self.get("a.docx"), small)

  async def test_zip_that_loses_a_file(self):
    await self.begin("Write $D/s.zip")
    both = zipped({"a.docx": good("docx"), "b.xlsx": good("xlsx")})
    self.put("s.zip", both)
    await self.o.after_turn()
    self.put("s.zip", zipped({"a.docx": good("docx")}))
    self.assertIn("b.xlsx", (await self.o.after_turn())[0])
    self.assertEqual(self.get("s.zip"), both)

  async def test_other_files_are_left_alone(self):
    await self.begin("Write $D/a.docx")
    self.put("draft.docx", good("docx"))
    await self.o.after_turn()
    os.unlink(self.d + "/draft.docx")
    self.assertEqual(await self.o.after_turn(), [])
    await self.o.at_exit()
    self.assertFalse(os.path.exists(self.d + "/draft.docx"))

  async def test_exit_packs_a_zip_that_was_never_made(self):
    # the shape of the untuned heat-rejection run that scored 0
    await self.begin("Write `out/submission.zip`: CT_CALC_P.xlsx, CT_SCHEDULE_P.dxf, constraint_register.csv, design_basis.md")
    for p in ("CUP", "LAB"):
      self.put(f"job/CT_CALC_{p}.xlsx", good("xlsx"))
      self.put(f"job/CT_SCHEDULE_{p}.dxf", good("dxf"))
    self.put("constraint_register.csv", b"id,clause\n1,2-4\n")
    self.put("build.py", b"print()")
    self.put("scratch.xlsx", good("xlsx"))
    notes = await self.o.at_exit()
    self.assertIn("assembled", notes[0])
    with zipfile.ZipFile(io.BytesIO(self.get("out/submission.zip"))) as z:
      self.assertEqual(z.namelist(), ["CT_CALC_CUP.xlsx", "CT_CALC_LAB.xlsx", "CT_SCHEDULE_CUP.dxf",
                                      "CT_SCHEDULE_LAB.dxf", "constraint_register.csv"])

  async def test_exit_repairs_a_broken_zip_from_good_loose_files(self):
    await self.begin("Write out/s.zip with plan.dxf and notes.md")
    self.put("plan.dxf", good("dxf"))
    await self.o.after_turn()
    self.put("out/s.zip", zipped({"plan.dxf": HAND_DXF, "notes.md": b"keep me"}))
    await self.o.at_exit()
    self.assertEqual(keeper.measure("s.zip", self.get("out/s.zip"))[0], [])
    with zipfile.ZipFile(self.d + "/out/s.zip") as z:
      self.assertEqual(z.read("notes.md"), b"keep me")

  async def test_exit_leaves_a_good_zip_and_an_empty_run(self):
    await self.begin("Write out/s.zip")
    self.assertEqual(await self.o.at_exit(), [])
    self.assertFalse(os.path.exists(self.d + "/out/s.zip"))
    data = zipped({"a.md": b"text"})
    self.put("out/s.zip", data)
    self.put("a.md", b"a later note")
    self.assertEqual(await self.o.at_exit(), [])
    self.assertEqual(self.get("out/s.zip"), data)

  async def test_a_fault_at_exit_keeps_the_answer(self):
    await self.begin("Write out/s.zip")
    import serve, taskbridge

    async def broken():
      raise taskbridge.TaskError("gone")
    self.o.at_exit = broken
    self.assertEqual(await serve.finish_outputs(self.s, self.o), [])

  async def test_folder_names_inside_the_zip(self):
    await self.begin("Write out/s.zip holding letters/reply.md")
    self.put("reply.md", b"dear")
    await self.o.at_exit()
    with zipfile.ZipFile(self.d + "/out/s.zip") as z:
      self.assertEqual(z.namelist(), ["letters/reply.md"])


# --- the whole loop, each run in its own process ------------------------------


def scene(home, on, script, model="gemini-3.8-flash", **extra):
  env = {**os.environ, "MODEL_NAME": model, "WORK_BUDGET_SEC": "1200", "REASONING_EFFORT": "low", "PYTHONHASHSEED": "0", **extra}
  for k in FLAGS:
    env.pop(k, None)
    if k in on:
      env[k] = "1"
  env.pop("HARNESS_PROMPT_FILE", None)
  p = subprocess.run([sys.executable, "-W", "ignore", __file__, "--scene", home, script],
                     env=env, capture_output=True, text=True, timeout=100)
  if p.returncode:
    raise AssertionError(p.stderr[-3000:])
  return json.loads(p.stdout.splitlines()[-1])


def scripts(name, d):
  bash = lambda c: call(("bash", {"command": c}))
  save = lambda n, data: bash(f"mkdir -p $(dirname {n}); echo {base64.b64encode(data).decode()} | base64 -d > {n}")
  fin = [Message(f"m{n}") for n in range(9)]
  return {
      "plain": [bash("ls"), call(("read_file", {"path": d + "/notes.txt"}), ("nope", {})),
                bash("ls"), bash("ls"), bash("echo hi > made.txt")] + fin[:2],
      "long": [bash(f"echo {n}") for n in range(14)] + [bash("echo hi > made.txt")] + fin[:2],
      "early": [bash("ls"), fin[0], save("out/plan.dxf", HAND_DXF), fin[1], save("out/plan.dxf", good("dxf"))] + fin[2:],
      "never": fin,
      "clean": [save("out/plan.dxf", good("dxf"))] + fin,
      "harm": [save("out/plan.dxf", good("dxf")), bash("echo junk > out/plan.dxf")] + fin,
      "spend": [bash(f"echo {n}") for n in range(60)],
  }[name]


async def play(home, name):
  sys.path.insert(0, home)
  sys.modules.pop("keeper", None)
  import serve
  assert os.path.dirname(os.path.abspath(serve.__file__)) == os.path.abspath(home)
  d = "/tmp/ple_scene_" + str(os.getpid())
  os.makedirs(d)
  open(d + "/notes.txt", "w").write("freeboard 2 ft\n")
  subprocess.run(["bash", "-c", "touch -d '1 minute ago' " + d + "/*"])
  serve.WATCH_ROOTS = d
  s = Session(d, "Write " + d + "/made.txt" if name in ("plain", "long") else "Write `out/plan.dxf`",
              step=30 if name == "long" else 1)
  real = s.exec

  async def steady(command, timeout_sec=120):
    return await real(command.replace("/tmp/.ple_start", d + ".start"), timeout_sec)
  s.exec = steady
  try:
    final, sent = await drive(serve, s, scripts(name, d), (
        lambda k: len(json.dumps(k["messages"]))) if "CALL_RATE" in os.environ else
        int(os.environ.get("CALL_TOKENS", "0")))
    p = d + "/out/plan.dxf"
    left = keeper.measure(p, open(p, "rb").read())[0] if os.path.exists(p) else "no file"
  finally:
    shutil.rmtree(d)
    subprocess.run(["rm", "-f", d + ".start"])
  print(json.dumps({"final": final, "sent": sent, "logs": s.logs, "execs": s.execs, "left": left}).replace(d, "/work"))


class Loop(unittest.TestCase):

  def test_all_off_is_the_baseline_exactly(self):
    jobs = [(h, (), n, m) for n in ("plain", "long")
            for m in ("gemini-3.8-flash", "claude-opus-5-5") for h in (BASE, ROOT)]
    with ThreadPoolExecutor(3) as pool:
      got = list(pool.map(lambda j: scene(*j), jobs))
    for i in range(0, len(jobs), 2):
      a, b = got[i], got[i + 1]
      self.assertGreater(len(a["sent"]), 5)
      for key in ("sent", "final", "logs", "execs"):
        self.assertEqual(a[key], b[key], f"{jobs[i]} {key}")

  def test_a_clean_run_costs_nothing_extra(self):
    a = scene(BASE, (), "clean")["sent"]
    b = scene(ROOT, FLAGS[:3], "clean", TOKEN_CEILING="9000000")["sent"]
    self.assertEqual(len(a), len(b) + 2)  # the original sends back twice for a false /plan.dxf
    self.assertEqual(a[0], b[0])
    self.assertEqual(a[1], b[1])

  def test_early_finish_goes_back_with_the_gap(self):
    got = scene(ROOT, ("STOP_GUARD",), "early")
    notes = [r["messages"][-1]["content"] for r in got["sent"]]
    self.assertTrue(any("not finished" in n and "/work/out/plan.dxf: missing" in n for n in notes))
    self.assertTrue(any("does not open" in n for n in notes))
    self.assertEqual((got["final"], got["left"]), ("m2", []))

  def test_formats_sentence_and_check(self):
    off, got = scene(ROOT, (), "early")["sent"], scene(ROOT, ("FORMATS",), "early")
    a, b = off[0]["messages"], got["sent"][0]["messages"]
    self.assertTrue(b[0]["content"].startswith(a[0]["content"]))
    self.assertIn("never by writing the format's text by hand", b[0]["content"])
    self.assertEqual((a[1:], off[0]["tools"]), (b[1:], got["sent"][0]["tools"]))
    self.assertTrue(any("does not open" in str(r["messages"][-1]["content"]) for r in got["sent"]))
    self.assertEqual(got["left"], [])
    self.assertFalse(any("does not open" in str(r["messages"][-1]["content"]) for r in off))

  def test_formats_with_every_flag(self):
    got = scene(ROOT, FLAGS, "early")
    self.assertEqual((got["final"], got["left"]), ("m3", []))  # nothing was measured

  def test_three_send_backs_at_most(self):
    self.assertEqual(len(scene(ROOT, ("STOP_GUARD",), "never")["sent"]), 4)

  def test_harm_is_undone_in_the_loop(self):
    got = scene(ROOT, ("KEEPER",), "harm")
    self.assertEqual(got["left"], [])
    self.assertIn("back in place", got["sent"][2]["messages"][-1]["content"])
    self.assertNotEqual(scene(ROOT, (), "harm")["left"], [])

  def test_ceiling_is_hard(self):
    got = scene(ROOT, ("BUDGET",), "spend", TOKEN_CEILING="300000", CALL_RATE="1")
    self.assertEqual(got["sent"][-1]["tool_choice"], "none")
    self.assertEqual(sum("finishing" in x for x in got["logs"]), 1)
    used = 0
    for r in got["sent"]:  # nothing cached; even a full-length answer fits
      used += len(json.dumps(r["messages"]))
      self.assertLessEqual(used + r["max_completion_tokens"], 300000)
      used += 100
    self.assertGreater(used, 200000)
    self.assertEqual(got["sent"][0]["max_completion_tokens"], 32000)

  def test_tiny_ceiling_still_ends_well(self):
    got = scene(ROOT, FLAGS, "spend", TOKEN_CEILING="1500", CALL_TOKENS="50000")
    self.assertEqual(got["sent"], [])
    self.assertTrue(got["final"])


if __name__ == "__main__":
  if sys.argv[1:2] == ["--scene"]:
    asyncio.run(play(*sys.argv[2:4]))
  else:
    unittest.main()
