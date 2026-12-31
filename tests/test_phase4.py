"""INDEX and CONTEXT. Offline."""
import asyncio, json, os, shutil, sys, tempfile, types, unittest
os.environ.update(INDEX="1", CONTEXT="1", BUDGET="1", WORK_BUDGET_SEC="1200")
from common import ROOT, Message, Session, call, drive, make_files
sys.path.insert(0, ROOT)
import context, docwork, finder, looker, serve


def setUpModule():
  global D
  D = tempfile.mkdtemp()
  make_files(D)
  finder.NOT_INDEXED = tempfile.mkdtemp() + "/not_indexed.txt"
  context.FOLDER = os.path.dirname(finder.NOT_INDEXED) + "/earlier"


def tearDownModule():
  shutil.rmtree(D)
  shutil.rmtree(os.path.dirname(finder.NOT_INDEXED))


f = lambda n: os.path.join(D, n)


class Extract(unittest.TestCase):

  def has(self, name, text, place):
    chunks, *_ = docwork.extract(f(name), name)
    self.assertTrue(any(text in t and place in loc for loc, t in chunks), chunks)

  def test_each_format(self):
    self.has("sheet set.pdf", "97 dB", "p.3")
    self.has("criteria.docx", "3,500 psf", "Design criteria")
    self.has("criteria.docx", "Snow load | 35 psf", "Design criteria")
    self.has("schedule.xlsx", "CWP-7 | 1450", "Pumps")
    self.has("plan.dxf", "4712.50", "C-ANNO")
    self.has("plan.dxf", "D50 = 9 IN", "Model")
    self.has("notes.txt", "freeboard", "line 1")
    self.has("old.txt", "d\xe9bit", "line 1")
    self.has("rates.csv", "3.1 percent", "line 1")
    self.has("mail.eml", "14 March", "message")

  def test_blank_pages_are_reported(self):
    self.assertEqual(docwork.extract(f("sheet set.pdf"), "a.pdf")[1:], ([2], [1]))

  def test_endless_line(self):
    self.assertLess(max(len(t) for _, t in docwork._split("x", "y" * 50_000)), 3001)


class Search(unittest.IsolatedAsyncioTestCase):

  async def test_index_and_search(self):
    s = Session(D)
    x = finder.Index(s, "'" + D + "'")
    await x.start()
    out = await x.search({"query": "5.1.3"})
    self.assertIn("sheet set.pdf p.1", out)
    self.assertIn("81.0 deg F", out)
    self.assertIn("Search does not cover 1 page(s) without text", out)
    listed = open(finder.NOT_INDEXED).read()
    for want in ("sheet set.pdf p.2\n", "broken.pdf (", "photo.jpg\n", "two.tif\n", "sheet set.pdf p.1\n"):
      self.assertIn(want, listed)
    self.assertNotIn("notes.txt", listed)
    for q, want in (("2-4.2.4", "criteria.docx"), ("spillway crest elevation", "plan.dxf"),
                    ("CWP-7", "schedule.xlsx"), ("switchgear", "mail.eml"),
                    ("escalation", "rates.csv"), ("minimum freeboards", "notes.txt")):
      out = await x.search({"query": q})
      self.assertIn(want, out.split("[2]")[0], q)
      self.assertNotIn("does not cover", out)  # said once
    self.assertIn("0 passage", await x.search({"query": "psf", "file": "mail"}))
    self.assertIn("criteria", await x.search({"query": "psf", "file": "CRITERIA"}))
    for odd in ('"', "* OR", "a AND (", "NEAR(x", "'; drop"):
      await x.search({"query": odd})  # no syntax error
    where = x.dir
    await x.close()
    self.assertFalse(os.path.exists(where))

  async def test_contents_pages_come_last(self):
    d = tempfile.mkdtemp()
    open(d + "/a.txt", "w").write("".join(f"cooling tower part {n} ........ {n}\n" for n in range(20)))
    open(d + "/b.txt", "w").write("Filler. " * 60 + "The cooling tower shall be CTI certified.")
    x = finder.Index(Session(d), d)
    await x.start()
    out = await x.search({"query": "cooling tower"})
    self.assertIn("b.txt", out.split("[2]")[0])
    self.assertNotIn("......", out)
    await x.close()
    shutil.rmtree(d)

  async def test_search_output_is_bounded(self):
    d = tempfile.mkdtemp()
    for n in range(30):
      open(os.path.join(d, f"{n}.txt"), "w").write("weld " * 5000)
    x = finder.Index(Session(d), d)
    await x.start()
    self.assertLess(len(await x.search({"query": "weld"})), 4200)
    await x.close()
    shutil.rmtree(d)

  async def test_big_file_comes_in_parts(self):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "it's big.bin")
    data = os.urandom(1 << 20) * 23
    open(p, "wb").write(data)
    s = Session(d)
    await looker.fetch(s, p, os.path.join(d, "copy"))
    self.assertEqual(open(os.path.join(d, "copy"), "rb").read(), data)
    self.assertFalse(os.path.exists("/tmp/.ple_part_copy"))
    shutil.rmtree(d)

  async def test_closing_mid_index(self):
    x = finder.Index(Session(D), D)
    await x.start()
    await x.close()
    self.assertFalse(os.path.exists(x.dir))


def talk(n, chars):
  out = [{"role": "system", "content": "s" * 3000}, {"role": "user", "content": "the task"}]
  for i in range(n):
    out += [{"role": "assistant", "content": f"note {i}", "tool_calls": [{"id": str(i), "function": {"name": "bash", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": str(i), "content": f"<{i}>" + "x" * chars + f"</{i}>"}]
  return out


class Compaction(unittest.IsolatedAsyncioTestCase):

  async def test_nothing_happens_below_the_mark(self):
    m = talk(40, 8000)
    was = json.dumps(m)
    self.assertIsNone(await context.Compactor(Session(D)).step(m, context.COMPACT_AT - 1))
    self.assertEqual(json.dumps(m), was)

  async def test_one_large_cut(self):
    m = talk(40, 8000)
    was = json.loads(json.dumps(m))
    c = context.Compactor(Session(D))
    now = await c.step(m, 121000)
    self.assertLess(now, 60000)
    self.assertEqual([x for x in m if x["role"] != "tool"], [x for x in was if x["role"] != "tool"])
    self.assertEqual(m[-20:], was[-20:])  # the newest are whole
    self.assertIn("<0>", m[3]["content"])
    self.assertIn("</0>", m[3]["content"])
    path = m[3]["content"].split("all of it: ")[1].split("]")[0]
    self.assertEqual(open(path).read(), was[3]["content"])  # nothing is lost
    old = json.dumps(m)
    self.assertIsNone(await c.step(m, now + 5000))
    self.assertEqual(json.dumps(m), old)

  async def test_later_cuts_leave_earlier_ones_alone(self):
    c, m = context.Compactor(Session(D)), talk(40, 8000)
    await c.step(m, 121000)
    first = json.dumps(m[:20])
    m += talk(40, 8000)[2:]
    self.assertIsNotNone(await c.step(m, 130000))
    self.assertEqual(json.dumps(m[:20]), first)

  async def test_no_cut_when_little_would_be_saved(self):
    m = talk(300, 1000)
    was = json.dumps(m)
    c = context.Compactor(Session(D))
    self.assertIsNone(await c.step(m, 121000))
    self.assertEqual(json.dumps(m), was)
    self.assertGreater(c.wait, 121000)  # not tried again on every call

  async def test_a_failed_save_does_not_stop_the_run(self):
    s, m = Session(D), talk(40, 8000)

    async def no(*_):
      raise ValueError("disk full")
    s.write_file = no
    self.assertIsNotNone(await context.Compactor(s).step(m, 121000))
    self.assertIn("run the tool again", m[3]["content"])


class Condense(unittest.IsolatedAsyncioTestCase):

  async def test_condense(self):
    m = talk(60, 8000)
    m[4]["content"] = "clause 2-4.2.4: add 5 F"
    task = json.dumps(m[:2])
    await context.condense(Session(D), m, 20000)
    self.assertEqual(json.dumps(m[:2]), task)
    self.assertLess(context.size(m), 32000)
    self.assertIn("clause 2-4.2.4: add 5 F", m[2]["content"])
    self.assertEqual(m[3]["role"], "assistant")  # whole exchanges only
    self.assertEqual(m[-1]["tool_call_id"], "59")
    self.assertGreater(len(m), 8)
    self.assertIn("<0>", open(context.FOLDER + "/conversation.txt").read())

  async def test_one_huge_exchange_is_kept(self):
    m = talk(3, 90000)
    await context.condense(Session(D), m, 1000)
    self.assertEqual([x["role"] for x in m], ["system", "user", "user", "assistant", "tool"])
    self.assertLess(context.size(m), 9000)


class Loop(unittest.IsolatedAsyncioTestCase):

  async def run_it(self, script, tokens):
    s = Session(D, "Write " + f("made.txt"))
    real = s.exec

    async def steady(command, timeout_sec=120):
      return await real(command.replace("/tmp/.ple_start", f(".start")))
    s.exec = steady
    was, serve.WATCH_ROOTS = serve.WATCH_ROOTS, D
    try:
      return (*await drive(serve, s, script, tokens), s.logs)
    finally:
      serve.WATCH_ROOTS = was

  async def test_search_in_the_loop(self):
    made = call(("bash", {"command": "sleep .02; echo hi > made.txt"}))
    _, sent, _ = await self.run_it([call(("clause_search", {"query": "2-4.2.4"})), made, Message("a"), Message("end")], 0)
    self.assertIn("3,500 psf", sent[1]["messages"][-1]["content"])
    self.assertIn("clause_search", json.dumps(sent[0]["tools"]))
    self.assertNotIn("3,500 psf", json.dumps(sent[0]))  # only results enter the context

  async def test_history_only_grows_until_the_cut(self):
    big = lambda i: call(("bash", {"command": f"echo {i}; head -c 9000 /dev/zero | tr '\\0' x; echo hi > made.txt"}))
    was, context.COMPACT_AT = context.COMPACT_AT, 20000
    ceiling, serve.TOKEN_CEILING = serve.TOKEN_CEILING, 10**8
    try:
      _, sent, logs = await self.run_it([big(i) for i in range(12)] + [Message("a"), Message("end")],
                                       lambda k: len(json.dumps(k["messages"])) // 3)
    finally:
      context.COMPACT_AT, serve.TOKEN_CEILING = was, ceiling
    broke = [i for i, (a, b) in enumerate(zip(sent, sent[1:])) if b["messages"][:len(a["messages"])] != a["messages"]]
    self.assertEqual(len(broke), sum("old tool results" in x for x in logs))
    self.assertTrue(1 <= len(broke) <= 2, broke)


if __name__ == "__main__":
  unittest.main()
