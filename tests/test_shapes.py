"""TEMPLATE_CHECK, offline."""
import asyncio, io, json, os, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
os.environ.update(TEMPLATE_CHECK="1", WORK_BUDGET_SEC="1200", REASONING_EFFORT="low")
sys.path.insert(0, common.ROOT)
import shapes

WANT = {"basis": {"rate": None, "factor_a": None},
        "piers": {"S": [{"id": "<id>", "start": None, "length": None}]},
        "cases": {"<case id>": {"max": None}},
        "transfer": {"_what": "per wall", "S": None, "N": None}}
GOOD = {"basis": {"rate": 1, "factor_a": 2}, "piers": {"S": [{"id": "a", "start": 0, "length": 3}]},
        "cases": {"C1": {"max": 4}}, "transfer": {"S": 1, "N": 2}, "more": 1}


class Shapes(unittest.TestCase):
  def test_good(self):
    self.assertEqual(shapes.compare(WANT, GOOD), [])

  def test_scalar_for_object(self):
    out = shapes.compare(WANT, {**GOOD, "transfer": 316.0})
    self.assertEqual(len(out), 1)
    self.assertIn("transfer: you wrote a single value (316.0)", out[0])
    self.assertIn("an object with keys S, N", out[0])

  def test_renames(self):
    bad = {**GOOD, "basis": {"RATE": 1, "factor_a": 2},
           "piers": {"S": [{"id": "a", "start_ft": 0, "end_ft": 3}] * 2}}
    out = "\n".join(shapes.compare(WANT, bad))
    self.assertIn("basis.rate: this key is missing", out)
    self.assertIn("You wrote 'RATE': use the name 'rate'", out)
    self.assertIn("You wrote 'start_ft': use the name 'start'", out)
    self.assertIn("piers.S[].length", out)
    self.assertIn("in 2 of 2 entries", out)

  def test_object_for_scalar_and_list(self):
    out = shapes.compare(WANT, {**GOOD, "cases": {"C1": 3}, "piers": {"S": {}}})
    self.assertEqual(len(out), 2)
    self.assertTrue(shapes.compare({"a": None}, {"a": [1]}))

  def test_session(self):
    async def go():
      d = tempfile.mkdtemp(dir="/var/tmp")
      os.makedirs(d + "/templates"); os.makedirs(d + "/output")
      json.dump(WANT, open(d + "/templates/record.json", "w"))
      s = common.Session(d); t = shapes.Templates(s, d); await t.start()
      p = d + "/output/submission.zip"
      with zipfile.ZipFile(p, "w") as z: z.writestr("record.json", json.dumps({**GOOD, "transfer": 1}))
      bad = await t.look([p, d + "/templates/record.json"])
      with zipfile.ZipFile(p, "w") as z: z.writestr("record.json", json.dumps(GOOD))
      return bad, await t.look([p])
    bad, good = asyncio.run(go())
    self.assertEqual((len(bad), good), (1, []))
    self.assertIn("transfer: you wrote", shapes.message(bad))


def scene(turns, step=1):
  """The real loop; every turn writes the scalar version, the last the right one."""
  import base64, subprocess, serve
  async def go():
    d = tempfile.mkdtemp(dir="/var/tmp")
    os.makedirs(d + "/templates")
    json.dump(WANT, open(d + "/templates/record.json", "w"))
    subprocess.run(["touch", "-d", "1 minute ago", d + "/templates/record.json"])
    serve.WATCH_ROOTS = d
    s = common.Session(d, "Write `out/record.json`", step=step)
    real = s.exec
    async def steady(c, timeout_sec=120):
      return await real(c.replace("/tmp/.ple_start", d + ".start"), timeout_sec)
    s.exec = steady
    save = lambda o: common.call(("bash", {"command": "mkdir -p out; echo "
        + base64.b64encode(json.dumps(o).encode()).decode() + " | base64 -d > out/record.json"}))
    script = []
    for right in turns:
      script += [save(GOOD if right else {**GOOD, "transfer": 1}), common.Message("done")]
    final, sent = await common.drive(serve, s, script + [common.Message("done")] * 5)
    notes = [m["content"] for m in sent[-1]["messages"] if m["role"] == "user"
             and "do not follow the templates" in str(m["content"])]
    return final, len(notes), [x for x in s.logs if x.startswith("template check ")]
  return asyncio.run(go())


class Loop(unittest.TestCase):
  def test_sent_back_until_right(self):
    final, notes, logs = scene([0, 0, 1])
    self.assertEqual((final, notes), ("done", 2))
    self.assertIn(": 0 mismatch", logs[-1])

  def test_three_rounds_at_most(self):
    _, notes, logs = scene([0] * 6)
    self.assertEqual((notes, len(logs)), (3, 4))

  def test_right_first_time_is_left_alone(self):
    self.assertEqual(scene([1])[1], 0)

  def test_checked_when_time_is_up(self):
    # 700 s a call: the budget is gone before the model says it is done
    self.assertGreaterEqual(scene([0, 0, 1, 1, 1], step=230)[1], 1)


if __name__ == "__main__":
  unittest.main()
