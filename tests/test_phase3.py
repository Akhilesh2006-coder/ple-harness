"""VISION: drawing pages, the tool, and images in the loop. Offline."""
import base64, io, json, os, shutil, sys, tempfile, types, unittest
os.environ.update(VISION="1", BUDGET="1", WORK_BUDGET_SEC="1200")
from common import ROOT, Message, Session, call, drive, make_files
sys.path.insert(0, ROOT)
import docwork, looker, openai, serve
from PIL import Image


def setUpModule():
  global D
  D = tempfile.mkdtemp()
  make_files(D)


def tearDownModule():
  shutil.rmtree(D)


f = lambda n: os.path.join(D, n)
img = lambda b: Image.open(io.BytesIO(b))


class Render(unittest.TestCase):

  def test_whole_sheet_is_downscaled(self):
    data, info = docwork.render(f("sheet set.pdf"), "a.PDF")
    self.assertEqual((img(data).format, img(data).width), ("PNG", 1568))
    self.assertAlmostEqual(img(data).height, 1045, delta=1)
    self.assertEqual((info["pages"], info["size"]), (3, "36.0 x 24.0 in"))

  def test_region_is_the_right_part_and_sharper(self):
    data, info = docwork.render(f("sheet set.pdf"), "a.pdf", 1, [.75, .75, 1, 1])
    self.assertEqual(img(data).getpixel((500, 500)), (255, 0, 0))
    self.assertEqual(max(info["px"]), 1568)  # 4x the detail of the whole sheet
    data, _ = docwork.render(f("sheet set.pdf"), "a.pdf", 1, [0, .3, .4, .6])
    self.assertEqual(img(data).getextrema(), ((255, 255),) * 3)

  def test_rotated_page(self):
    import pymupdf
    with pymupdf.open(f("sheet set.pdf")) as d:
      d[0].set_rotation(90)
      d.save(f("rot.pdf"))
    data, info = docwork.render(f("rot.pdf"), "a.pdf", 1, [0, .5, .5, 1])
    os.unlink(f("rot.pdf"))
    self.assertEqual(info["size"], "24.0 x 36.0 in")
    self.assertEqual(img(data).getpixel((400, 600)), (255, 0, 0))

  def test_images(self):
    data, info = docwork.render(f("photo.jpg"), "a.jpg")
    self.assertEqual(info["px"], [1568, 784])
    data, info = docwork.render(f("photo.jpg"), "a.jpg", 1, [.6, .6, .7, .7])
    self.assertEqual(info["px"], [400, 200])  # never enlarged
    r, g, b = img(data).getpixel((200, 100))
    self.assertTrue(b > 240 and r < 20)
    data, info = docwork.render(f("two.tif"), "a.tif", 2)
    self.assertEqual((info["pages"], img(data).getpixel((5, 5))), (2, (0, 128, 0)))

  def test_worst_case_stays_small(self):
    Image.effect_noise((1600, 1600), 90).convert("RGB").save(f("noise.bmp"))
    data, _ = docwork.render(f("noise.bmp"), "a.bmp")
    os.unlink(f("noise.bmp"))
    self.assertLessEqual(len(data), docwork.MAX_PNG)

  def test_errors(self):
    for name, page in (("sheet set.pdf", 4), ("sheet set.pdf", 0), ("two.tif", 3),
                       ("broken.pdf", 1), ("notes.txt", 1)):
      with self.assertRaises(Exception, msg=name):
        docwork.render(f(name), name, page)


class Tool(unittest.IsolatedAsyncioTestCase):

  async def asyncSetUp(self):
    self.e = looker.Eyes(Session(D))

  async def asyncTearDown(self):
    await self.e.close()
    self.assertFalse(os.path.exists(self.e.dir))

  async def test_view(self):
    self.assertIn("page 1 of 3", await self.e.view({"path": "sheet set.pdf", "region": [.5, .5, 1, 1]}))
    parts = self.e.message()["content"]
    self.assertEqual([p["type"] for p in parts], ["text", "image_url", "text"])
    png = base64.b64decode(parts[1]["image_url"]["url"].removeprefix("data:image/png;base64,"))
    self.assertEqual(img(png).width, 1568)
    self.e.clear()
    self.assertIsNone(self.e.message())

  async def test_bad_calls_cost_nothing(self):
    for bad in ({"path": "plan.dxf"}, {"path": "sheet set.pdf", "region": [10, 10, 90, 90]},
                {"path": "sheet set.pdf", "region": [.5, .5, .4, .9]}):
      self.assertTrue((await self.e.view(bad)).startswith("error"), bad)
    for bad in ({"path": "none.pdf"}, {"path": "broken.pdf"}, {"path": "sheet set.pdf", "page": 9}):
      with self.assertRaises(ValueError):
        await self.e.view(bad)
    self.assertEqual((self.e.shown, self.e.message()), (0, None))

  async def test_caps(self):
    boxes = [[x / 5, y / 4, x / 5 + .2, y / 4 + .25] for x in range(5) for y in range(4)]
    for n, box in enumerate(boxes):
      if n % looker.PER_TURN == 0:
        self.e.clear()
      self.assertNotIn("error", await self.e.view({"path": "photo.jpg", "region": box}))
      if n == looker.PER_TURN - 1:
        self.assertIn("at a time", await self.e.view({"path": "photo.jpg"}))
    self.assertIn("limit", await self.e.view({"path": "photo.jpg"}))

  async def test_repeats_are_refused_as_in_the_mep_run(self):
    ok = []
    for region in (None, ["0.05", "0.05", "0.95", "0.95"], ["0.05", "0.1", "0.95", "0.9"], [.05, .1, .7, .9],
                   [.1, .1, .4, .4], [.12, .1, .42, .4], [.4, .1, .7, .4]):
      ok.append(not (await self.e.view({"path": "sheet set.pdf", "region": region})).startswith("error"))
    self.assertEqual(ok, [True, False, False, True, True, False, True])
    self.assertEqual(self.e.shown, 4)  # refusals are not counted
    self.assertNotIn("error", await self.e.view({"path": "sheet set.pdf", "page": 3}))

  async def test_view_sees_a_changed_file(self):
    Image.new("RGB", (50, 50), "red").save(f("live.png"))
    await self.e.view({"path": "live.png"})
    Image.new("RGB", (60, 60), "red").save(f("live.png"))
    self.assertIn("60 x 60", await self.e.view({"path": "live.png"}))


NOTE = "A-101: grid 8400 mm, door 4238 mm, rack rows A to F, entry at west wall."


def api_error(text, status=400):
  e = openai.BadRequestError.__new__(openai.BadRequestError)
  Exception.__init__(e, text)
  e.status_code, e.message = status, text
  return e


look = lambda **k: ("view_image", {"path": "sheet set.pdf", **k})
count = lambda r: json.dumps(r["messages"]).count("data:image")


class Loop(unittest.IsolatedAsyncioTestCase):

  async def run_it(self, script, tokens=0):
    s = Session(D, "Write " + f("made.txt"))
    real = s.exec

    async def steady(command, timeout_sec=120):
      return await real(command.replace("/tmp/.ple_start", f(".start")))
    s.exec = steady
    was, serve.WATCH_ROOTS = getattr(serve, "WATCH_ROOTS", None), D
    try:
      final, sent = await drive(serve, s, [
          call(("bash", {"command": "sleep .02; echo hi > made.txt"}))] + script + [Message("end")] * 6, tokens)
    finally:
      serve.WATCH_ROOTS = was
    return final, sent, s.logs

  async def test_noted_images_are_shown_once_and_history_only_grows(self):
    _, sent, _ = await self.run_it([
        call(look(), look(page=3)), call(look(region=[0, 0, .3, .3], notes=NOTE)),
        call(("bash", {"command": "echo a"})), call(("bash", {"command": "echo b"})),
        call(("bash", {"command": "echo c"})), Message("m"), Message("end")])
    self.assertEqual([count(r) for r in sent[:7]], [0, 0, 2, 1, 1, 1, 0])
    for a, b in zip(sent, sent[1:]):  # every request extends the stored part of the last one
      old = a["messages"][:-1] if count(a) else a["messages"]
      self.assertEqual(b["messages"][:len(old)], old)
    self.assertIn("You have not written down", json.dumps(sent[4]["messages"][-1]))
    self.assertNotIn("You have not written down", json.dumps(sent[3]["messages"][-1]))

  async def test_no_new_image_before_notes(self):
    _, sent, _ = await self.run_it([
        call(look()), call(look(page=3)), call(look(page=3, notes=NOTE)), Message(NOTE), Message("m"), Message("end")])
    self.assertEqual([count(r) for r in sent[:5]], [0, 0, 1, 1, 1])
    self.assertIn("have not written down", sent[3]["messages"][-2]["content"])
    self.assertNotIn("error", sent[4]["messages"][-2]["content"])

  async def test_notes_after_an_image_are_not_the_end(self):
    final, sent, logs = await self.run_it([call(look()), Message("the sheet says 97 dB at the tower inlet, and the pad is 24 ft by 36 ft on grid C"), Message("m"), Message("end")])
    self.assertIn("Noted", sent[3]["messages"][-1]["content"])
    self.assertIn("97 dB", sent[3]["messages"][-2]["content"])
    self.assertEqual((final, sum("deliverable check" in x for x in logs)), ("end", 1))

  async def test_a_retry_still_shows_the_image(self):
    was, serve.RETRY_WAITS = serve.RETRY_WAITS, (0, 0)
    try:
      _, sent, _ = await self.run_it([call(look()), api_error("busy", 503), call(("bash", {"command": "ls"})), Message("m"), Message("end")])
    finally:
      serve.RETRY_WAITS = was
    self.assertEqual([count(r) for r in sent[:5]], [0, 0, 1, 1, 1])

  async def test_model_that_refuses_images(self):
    final, sent, _ = await self.run_it([call(look()), api_error("image input is not supported"), call(look()), Message("m"), Message("end")])
    self.assertEqual([count(r) for r in sent[:5]], [0, 0, 1, 0, 0])
    self.assertIn("could not be shown", sent[3]["messages"][-1]["content"])
    self.assertIn("error: images cannot", sent[4]["messages"][-1]["content"])
    self.assertEqual(final, "end")

  async def test_claude_cache_mark_stays_on_the_history(self):
    was, serve.CACHE_MARK = serve.CACHE_MARK, True
    try:
      _, sent, _ = await self.run_it([call(look()), call(("bash", {"command": "ls"})), Message("m"), Message("end")])
    finally:
      serve.CACHE_MARK = was
    self.assertIn("cache_control", json.dumps(sent[2]["messages"][-2]))
    self.assertNotIn("cache_control", json.dumps(sent[2]["messages"][-1]))

  async def capped(self, ceiling, images):
    was, serve.TOKEN_CEILING = serve.TOKEN_CEILING, ceiling
    try:
      _, sent, _ = await self.run_it([call(*[look(region=[n / 6, 0, n / 6 + .16, .2]) for n in range(images)])] + [Message("m")] * 9, 14000)
    finally:
      serve.TOKEN_CEILING = was
    return sent[2]

  async def test_image_tokens_count_toward_the_ceiling(self):
    r = await self.capped(75000, 1)
    self.assertEqual(count(r), 1)
    self.assertLess(r["max_completion_tokens"], 75000 - 3 * 14100 - 2000)
    r = await self.capped(90000, 6)  # still room for these
    self.assertEqual(count(r), 6)
    # also when thinking runs to twice the limit
    self.assertLessEqual(3 * 14100 + 6 * 1400 + 2 * r["max_completion_tokens"], 90000)
    self.assertGreater(r["max_completion_tokens"], 7000)

  async def test_images_that_do_not_fit_are_not_sent(self):
    r = await self.capped(58000, 6)
    self.assertEqual(count(r), 0)
    self.assertIn("budget is almost used", r["messages"][-1]["content"])


class Work(unittest.IsolatedAsyncioTestCase):

  async def test_worker_survives_a_hang_and_a_crash(self):
    w = looker.Worker()
    fifo = f("fifo")
    os.mkfifo(fifo)
    with self.assertRaisesRegex(ValueError, "over 1 s"):
      await w.ask(1, op="render", path=fifo, name="a.png", page=1, region=None, edge=99, out=f("o"))
    os.unlink(fifo)
    await w.ask(20, op="render", path=f("sheet set.pdf"), name="a.pdf", page=1, region=None, edge=99, out=f("o"))
    w.proc.kill()
    await w.proc.wait()
    await w.ask(20, op="render", path=f("sheet set.pdf"), name="a.pdf", page=1, region=None, edge=99, out=f("o"))
    os.unlink(f("o"))
    await w.close()


if __name__ == "__main__":
  unittest.main()
