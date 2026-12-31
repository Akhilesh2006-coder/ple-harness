"""REVIEWER, REGISTER and the placeholder check. Offline."""
import io, os, re, shutil, sys, tempfile, unittest
os.environ.update(REVIEWER="1", REGISTER="1", FORMATS="1", STOP_GUARD="1", KEEPER="1", BUDGET="1", WORK_BUDGET_SEC="1200")
from common import ROOT, Message, Session, call, drive, good, zipped
sys.path.insert(0, ROOT)
import docx, openpyxl
import filecheck, register, review, serve

bash = lambda c: call(("bash", {"command": c}))
FOUND = ('FINDING: The panel is dead until the plant runs.\nRECORD: schedule.txt | "Panel P-1 is fed from the plant'
         ' switchboard"\nWHY: no supply before start\nCHANGE: say no')


def book(rows):
  b, out = openpyxl.Workbook(), io.BytesIO()
  b.active.title = "Register"
  for r in rows:
    b.active.append(r)
  b.save(out)
  return out.getvalue()


class Placeholders(unittest.TestCase):

  def test_found(self):
    for t in ("cost is ${total_installed_cost:,.2f}.", "{x:.3f} psf", "Dear {client_name},", "{{ name }}", "%(total)s", "[Insert date here]"):
      self.assertTrue(filecheck.unfilled("a.md", t.encode()), t)

  def test_maths_and_code_are_left_alone(self):
    for t in (r"$K_{zt} = 1.19$, $\text{ft}$, $q_{h_max}$", r"\frac{f_max}{f_min}", "`{file_name}.pdf`", "```\nf'{total:.2f}'\n```",
              '{"a": 5, "b_c": {"d": 1}}', "{1, 2, 3}", "set {A, B}", "[1] Smith", "100% done"):
      self.assertEqual(filecheck.unfilled("a.md", t.encode()), [], t)

  def test_inside_office_files_and_zips(self):
    d, out = docx.Document(), io.BytesIO()
    d.add_table(1, 1).cell(0, 0).text = "Total {grand_total:,.0f}"
    d.save(out)
    got = filecheck.unfilled("p.zip", zipped({"m.docx": out.getvalue(), "s.xlsx": book([["ok"], ["{unit_cost}"], ["=A1"]])}))
    self.assertEqual(got, [("p.zip > m.docx", "{grand_total:,.0f}"), ("p.zip > s.xlsx", "{unit_cost}")])
    self.assertEqual(filecheck.unfilled("x.docx", b"junk"), [])


CRIT = [("start", "1. Scope\n3.2 Deflection must not exceed 0.55 in.\n3.4 Panels narrower than 2.0 ft are neglected.\n"
                  "4.1 Wind speed shall be at least 115 mph.\n4.1.2 The exposure factor is\n0.85 in every\ndirection.\n5. Loads\n5.1\nThe roof load is taken from drawing\nS-201.\n38.2 Kips\n6.1 General\n12.5 Bolts shall be 3/4 in.")]


class Register(unittest.TestCase):

  def test_which_file(self):
    self.assertEqual(register.wanted("each clause; `disposition_register.csv`, `constraint_register.xlsx`"), "constraint_register.xlsx")
    self.assertIsNone(register.wanted("Item 054 on the verification register, per clause 3"))
    self.assertIsNone(register.wanted("write constraint_register.xlsx"))  # no clauses asked for

  def test_compare(self):
    files = {"/t/EOR-A2-S01_Criteria_Rev2.pdf": CRIT, "/t/old/EOR-A2-S00_SUPERSEDED.pdf": CRIT, "/t/WT-07_Water.docx": [("start", "4 Intro\n5.1 Water pH must be at least 7.5.")], "/t/TN-8401_Notes.docx": [("start", "1.1 Constants must be 0.8.")], "/t/T-1_Transmittal.txt": [("start", "Issued: WT-07")]}
    lack, doubt = register.compare(files, [
        "EOR-A2-S01 | 3.2 | deflection | 0.55 in", "EOR A2 S01 Rev 2 | Section 4.1 | wind | 115",
        "EOR-A2-S01 | clause 9.9 | x | 1", "EOR-A2-S00 | 3.2 | deflection | 0.55"])
    got = {os.path.basename(p): (n, [c for c, _ in l]) for p, n, l in lack}
    self.assertEqual(got, {"EOR-A2-S01_Criteria_Rev2.pdf": (3, ["3.4", "5.1", "12.5"]), "WT-07_Water.docx": (0, ["5.1"])})
    self.assertEqual(len(doubt), 2)
    self.assertIn("9.9 does not occur", doubt[0])
    self.assertIn("superseded", doubt[1])

  def test_a_general_standard_only_where_the_project_points(self):
    big = [("p.1", "\n".join(f"{a}.{b} Pipes shall be at least {b} mm." for a in range(1, 90) for b in range(1, 40)))]
    files = {"/t/UFC_3-410-01_HVAC.pdf": big, "/t/DC-02_Criteria.docx": [("start", "2.1 Per UFC 3-410-01 paragraph 7.12 the pipes shall be 12 mm.")]}
    lack, _ = register.compare(files, ["DC-02 | 2.1 | pipes | 12"])
    self.assertEqual([[c for c, _ in l] for _, _, l in lack], [["7.12"]])


class Dropped(unittest.TestCase):

  def rows(self, *rows, head="requirement,document,clause,value"):
    return register.rows_of("r.csv", "\n".join((head,) + rows).encode())

  def told(self, before, now):
    return tuple([x.split(",")[0] for x in part] for part in register.dropped(before, now))

  def test_ways_to_write_a_document(self):
    for one, two, same in (("EOR A2 S01 Rev 2", "EOR-A2-S01_Criteria_Rev2.pdf", True), ("ASCE/SEI 7-22", "ASCE 7", True), ("2024 IBC", "IBC", True),
                           ("EOR A2 S01", "EOR-A2-S02_Loads.pdf", False), ("UFC 3-301-01", "UFC 3-410-01", False), ("ACI 318-19", "ASCE 7-22", False)):
      self.assertEqual(register.same_document(one, two), same, (one, two))

  def test_same_clause_or_same_words(self):
    old = self.rows("sag limit,SDC-02,3.2,0.55", "period,ASCE 7-22,12.8.2,0.24 s", "largest storey drift allowed,SDC-02,7.1,5.04")
    self.assertEqual(self.told(old, self.rows("x,SDC-02_Rev2.pdf,3.2.1,1", "largest storey drift allowed,SDC-02,7.4,5.04")), (["period"], []))
    self.assertEqual(self.told(old, old[::-1]), ([], []))

  def test_merged(self):
    old = self.rows("response factor,ASCE 7-22,12.2,4", "deflection factor,ASCE 7-22,12.2,4.5", "drift,ASCE 7-22,12.12,0.015")
    self.assertEqual(self.told(old, self.rows("response and other factors,ASCE 7-22,12.2,4 and 4.5", "drift,ASCE 7-22,12.12,1")), ([], ["deflection factor"]))

  def test_without_known_columns_the_words_decide(self):
    old = self.rows("sag limit of the roof,SDC-02 3.2,0.55", "wind speed gust,SDC-02 4.1,115", head="a,b,c")
    self.assertEqual(self.told(old, self.rows("sag limit of the roof,SDC-02 3.2,0.60", head="a,b,c")), (["wind speed gust"], []))


class Reader(unittest.TestCase):

  def desk(self):
    k = review.Desk(None, None)
    k.records = review.flat("Panel P-1 is fed from the plant\nswitchboard, 40 A. Meter set 3 May.")
    return k

  def test_a_point_needs_a_true_quote(self):
    k = self.desk()
    good, dropped = k.points(FOUND, True)
    self.assertEqual((len(good), dropped), (1, []))
    for bad in (FOUND.replace("fed from", "supplied by"), FOUND.replace('"', ""), re.sub("RECORD.*", "", FOUND)):
      self.assertEqual(k.points(bad, True), ([], ["1: its quote is not in the records"]))
    self.assertEqual(len(k.points(FOUND.replace("is fed from", "... fed from"), True)[0]), 1)
    self.assertEqual(k.points("NO FINDINGS", True), ([], []))
    self.assertEqual(k.points(None, True), ([], []))
    self.assertEqual(len(k.points((FOUND + "\n") * 9, True)[0]), review.MAX_FINDINGS)

  def test_scope_alone_cannot_turn_the_answer(self):
    k = self.desk()
    turn = FOUND + "\nBASIS: %s\nREVERSES: %s"
    self.assertEqual(k.points(turn % ("scope", "yes"), True)[0], [])
    self.assertEqual(len(k.points(turn % ("scope", "no"), True)[0]), 1)
    # labelled as a record, but argued from scope
    argued = FOUND.replace("The panel is dead until the plant runs.", "The refusal rests on a matter under separate review.")
    self.assertEqual(k.points(argued + "\nBASIS: record\nREVERSES: yes", True)[0], [])
    self.assertEqual(k.points(argued, True)[0], [])  # unlabelled: taken as a reversal
    good, _ = k.points(turn % ("record", "yes"), True)
    text = k.report(good)
    self.assertIn("keep it", text)
    self.assertNotIn("REVERSES", text)
    self.assertNotIn("BASIS", text)
    self.assertNotIn("keep it", k.report(k.points(turn % ("record", "no"), True)[0]))

  def test_a_cut_reply_keeps_what_is_whole(self):
    k = self.desk()
    good, dropped = k.points(FOUND + "\nFINDING: And the met", False)
    self.assertEqual((len(good), dropped), (1, ["2: cut off"]))
    self.assertEqual(k.points("Let me think. The panel is dead!", False), ([], []))

  def test_the_task_picks_the_records(self):
    files = {f"/r/Site_{n}_notes.txt": [("line 1", f"Site {n} " + "word " * 900)] for n in range(60)}
    files["/r/Studies/Master_Drainage_Study.pdf"] = [("p.1", "inflow 88.4 cfs")]
    files["/r/Equipment/PX-07_Panels.xlsx"] = [("sheet", "P-1 fed from SWBD")]
    got = [p for p, _ in review.choose(files, "Energize PX-07? See the master drainage study.", "", 20000)]
    self.assertEqual(set(got[:2]), {"/r/Studies/Master_Drainage_Study.pdf", "/r/Equipment/PX-07_Panels.xlsx"})
    self.assertLess(len(got), 10)


class Run(unittest.IsolatedAsyncioTestCase):

  async def asyncSetUp(self):
    self.d = tempfile.mkdtemp()
    serve.WATCH_ROOTS = self.d
    register.FULL, register.EARLIER = self.d + "/.full", self.d + "/.earlier"
    open(self.d + "/schedule.txt", "w").write("Panel P-1 is fed from the plant switchboard.\n")
    open(self.d + "/DC-02_Criteria.txt", "w").write("3.2 Deflection must not exceed 0.55 in.\n4.1 Wind speed shall be at least 115 mph.\n")

  async def asyncTearDown(self):
    shutil.rmtree(self.d)

  async def go(self, task, *script, seconds=21600, tokens=0):
    s = Session(self.d, task.replace("@", self.d), seconds)
    real = s.exec

    async def steady(command, timeout_sec=120):
      return await real(command.replace("/tmp/.ple_start", self.d + "/.start"))
    s.exec = steady
    final, sent = await drive(serve, s, list(script) + [Message("later")] * 6, tokens)
    review_calls = [k for k in sent if k["messages"][0]["content"] == review.SYSTEM]
    asks = [m["content"] for m in [k for k in sent if k not in review_calls][-1]["messages"] if m["role"] == "user"][1:]
    return final, asks, review_calls, s

  WRITE = bash("sleep .02; echo 'PTO can issue' > memo.md")

  async def test_points_come_with_the_first_audit(self):
    final, asks, calls, s = await self.go("Write @/memo.md on panel P-1", self.WRITE, Message("a"), Message(FOUND), Message("done"))
    self.assertEqual((final, len(asks), len(calls)), ("done", 1, 1))
    self.assertIn("audit your work", asks[0])
    self.assertIn("The panel is dead", asks[0])
    self.assertNotIn("not found word for word", asks[0])
    ask = calls[0]["messages"][1]["content"]
    self.assertIn("fed from the plant switchboard", ask)
    self.assertIn("PTO can issue", ask.split("# DRAFT")[1])
    self.assertNotIn("PTO can issue", ask.split("# DRAFT")[0])  # a draft is no record
    self.assertNotIn("tools", calls[0])
    self.assertFalse(any("clause_search" in str(k.get("tools")) for k in [calls[0]]))

  async def test_missing_files_come_first(self):
    final, asks, calls, _ = await self.go("Write @/memo.md", Message("a"), self.WRITE, Message("b"), Message(FOUND), Message("done"))
    self.assertEqual((final, len(asks), len(calls)), ("done", 2, 1))
    self.assertNotIn("audit your work", asks[1])  # said before
    self.assertIn("The panel is dead", asks[1])

  async def test_a_failed_reader_costs_nothing(self):
    final, asks, calls, s = await self.go("Write @/memo.md", self.WRITE, Message("a"), ValueError("boom"), Message("done"))
    self.assertEqual((final, len(asks), len(calls)), ("done", 1, 1))
    self.assertTrue(any("NO ANSWER" in x and "ValueError" in x for x in s.logs))

  @staticmethod
  def ended(text, how, think=0):
    m = Message(text)
    m.finish, m.think = how, think
    return m

  async def test_an_unfinished_answer_is_asked_again_once(self):
    for bad in (self.ended("so what about", "length"), self.ended(None, "function_call_filter: MALFORMED_FUNCTION_CALL"),
                self.ended("", "stop"), self.ended("NO FINDINGS", "length")):
      os.path.exists(self.d + "/memo.md") and os.remove(self.d + "/memo.md")
      final, asks, calls, s = await self.go("Write @/memo.md on P-1", self.WRITE, Message("a"), bad, Message(FOUND), Message("done"))
      self.assertEqual((final, len(asks), len(calls)), ("done", 1, 2))
      self.assertIn("The panel is dead", asks[0])
      self.assertEqual([k["reasoning_effort"] for k in calls], ["medium", "low"])

  async def test_two_failures_are_logged_as_no_review(self):
    bad = lambda: self.ended("hm", "length")
    final, asks, calls, s = await self.go("Write @/memo.md", self.WRITE, Message("a"), bad(), bad(), Message("done"))
    self.assertEqual((final, len(asks), len(calls)), ("done", 1, 2))
    self.assertTrue(any("NO ANSWER" in x for x in s.logs))
    self.assertFalse(any("nothing to pass on" in x for x in s.logs))

  async def test_a_finished_pass_is_not_asked_again(self):
    _, _, calls, s = await self.go("Write @/memo.md", self.WRITE, Message("a"), Message("NO FINDINGS"), Message("done"))
    self.assertEqual(len(calls), 1)
    self.assertFalse(any("NO ANSWER" in x for x in s.logs))

  async def test_thinking_is_reported_and_counted(self):
    seen = []
    async def usage(model, i, o, c):
      seen.append(o)
    was, Session.usage = Session.usage, lambda self, *a: usage(*a)
    try:
      await self.go("Write @/memo.md", self.WRITE, self.ended("a", "stop", 500), self.ended("NO FINDINGS", "stop", 9000), Message("done"), tokens=1000)
    finally:
      Session.usage = was
    self.assertEqual(seen, [100, 600, 9100, 100])

  async def test_no_time_no_reader(self):
    _, _, calls, s = await self.go("Write @/memo.md", self.WRITE, Message("a"), Message("NO FINDINGS"), Message("done"), seconds=1400)
    self.assertEqual(len(calls), 1)
    s2 = serve.review_time(1000, 900)
    self.assertLess(s2, review.MIN_SEC)

  async def test_the_ceiling_counts_and_limits_it(self):
    was, serve.TOKEN_CEILING = serve.TOKEN_CEILING, 22_000
    try:
      _, _, calls, s = await self.go("Write @/memo.md", self.WRITE, Message("a"), Message("done"), tokens=1000)
    finally:
      serve.TOKEN_CEILING = was
    self.assertEqual(len(calls), 0)
    self.assertTrue(any("too few tokens left" in x for x in s.logs))

  async def test_register(self):
    open(self.d + "/.r.xlsx", "wb").write(book([["document", "clause", "requirement", "value"], ["DC-02", "3.2", "deflection", "0.55 in"]]))
    final, asks, _, _ = await self.go("One row per clause in @/constraint_register.xlsx",
                                      bash("sleep .02; cp .r.xlsx constraint_register.xlsx"), Message("a"), Message("NO FINDINGS"), Message("done"))
    self.assertEqual((final, len(asks)), ("done", 1))
    self.assertIn("4.1: Wind speed shall be at least 115 mph.", asks[0])
    self.assertNotIn("3.2: Deflection", asks[0])

  async def test_the_package_is_saved_before_it_speaks(self):
    import subprocess
    data = zipped({"constraint_register.xlsx": book([["document", "clause", "requirement", "value"], ["DC-02", "3.2", "deflection", "0.55 in"]]),
                   "design.bin": os.urandom(30000)})
    open(self.d + "/.p.zip", "wb").write(data)
    _, asks, _, s = await self.go("One row per clause in constraint_register.xlsx, zipped to @/submission.zip",
                                  bash("sleep .02; cp .p.zip submission.zip"), Message("a"), Message("NO FINDINGS"), Message("done"))
    self.assertIn("4.1: Wind speed", asks[0])
    log, out = self.d + "/.log", self.d + "/.out"
    open(log, "w").write("\n".join(f"12:00 [log] {x}" for x in s.logs))
    got = subprocess.run([sys.executable, ROOT + "/tests/unpack_saved.py", log, out], capture_output=True, text=True)
    self.assertIn("checksum right", got.stdout + got.stderr)
    self.assertEqual(open(out, "rb").read(), data)
    self.assertTrue(all(len(x) < 7000 for x in s.logs))

  HEAD = ["requirement", "document", "clause", "value"]
  OLD = [["deflection limit", "DC-02", "3.2", "0.55 in"], ["seismic factor", "ASCE/SEI 7-22", "Section 12.8.1.1", "Cs = 0.14"],
         ["phantom", "DC-02", "clause 9.9", "7 kips"]]

  async def rolls(self, *after, checks=(), seconds=21600):
    """One run whose list is OLD first and then each of `after`."""
    script = []
    for n, rows in enumerate((self.OLD,) + after):
      open(f"{self.d}/.r{n}.xlsx", "wb").write(book([self.HEAD] + rows))
      script += [bash(f"sleep .02; cp .r{n}.xlsx constraint_register.xlsx"), Message(f"m{n}")]
      if not n:
        script.append(Message("NO FINDINGS"))
    return await self.go("One row per clause in @/constraint_register.xlsx", *script, Message("done"), seconds=seconds)

  WIND = ["wind speed", "DC-02_Criteria.txt", "4.1", "115 mph"]

  async def test_lost_rows_are_named_once(self):
    new = [["limit on sag", "DC-02_Criteria.txt", "3.2", "0.55"], self.WIND]
    final, asks, calls, s = await self.rolls(new, new)
    self.assertEqual((final, len(asks), len(calls)), ("m2", 2, 1))
    self.assertIn("Keep the rows you have", asks[0])
    self.assertIn("had 3 rows before that comparison and now has 2", asks[1])
    self.assertIn("seismic factor", asks[1])
    self.assertNotIn("deflection limit", asks[1])  # same document and clause
    self.assertNotIn("phantom", asks[1])  # it was in doubt
    self.assertNotIn("audit your work", asks[1])
    self.assertIn("seismic factor", open(register.EARLIER).read())
    self.assertTrue(any("2 now, 1 of the earlier ones gone, 0 merged" in x for x in s.logs))

  async def test_a_list_that_only_grew_is_left_alone(self):
    final, asks, _, s = await self.rolls(self.OLD + [self.WIND])
    self.assertEqual((final, len(asks)), ("m1", 1))
    self.assertTrue(any("0 of the earlier ones gone" in x for x in s.logs))

  async def test_lost_rows_are_found_when_the_checks_are_used_up(self):
    was, serve.MAX_CHECKS = serve.MAX_CHECKS, 1
    try:
      final, asks, _, _ = await self.rolls(*[[self.WIND, self.OLD[1]]] * 3)
    finally:
      serve.MAX_CHECKS = was
    self.assertEqual((final, len(asks)), ("m2", 2))
    self.assertIn("deflection limit", asks[1])

  async def test_a_broken_list_after_the_comparison_costs_nothing(self):
    was = register.dropped
    register.dropped = lambda *_: 1 / 0
    try:
      final, asks, _, s = await self.rolls([self.WIND])
    finally:
      register.dropped = was
    self.assertEqual((final, len(asks)), ("m1", 1))
    self.assertTrue(any("register: skipped: ZeroDivisionError" in x for x in s.logs))

  async def test_no_time_to_put_rows_back(self):
    roll = register.Roll("r.csv")
    roll.before, roll.had = register.rows_of("r.csv", b"requirement,document,clause\na b,DC-02,3.2\n"), 1
    open(self.d + "/r.csv", "w").write("requirement,document,clause\nx,DC-02,4.1\n")
    s = Session(self.d, "", 100)
    self.assertEqual(await roll.look(s, None, [self.d + "/r.csv"], 59), "")
    self.assertTrue(roll.done)
    roll.done = False
    self.assertIn("a b", await roll.look(s, None, [self.d + "/r.csv"], None))

  async def test_tally(self):
    open(self.d + "/.r.xlsx", "wb").write(book([["document", "clause", "requirement", "value"], ["DC-02", "3.2", "deflection", "0.55 in"]]))
    cut = self.ended(None, "length", 7000)
    task, make = "One row per clause in @/constraint_register.xlsx", bash("sleep .02; cp .r.xlsx constraint_register.xlsx")
    _, _, _, s = await self.go(task, make, cut, Message("a"), Message("NO FINDINGS"), Message("done"), tokens=1000)
    end = s.logs[-1]
    for x in ("END rows 1,", "comparison made", "budget not reached", "4 calls", "output 7400 of which thinking 7000", "largest 7100", "1 cut off"):
      self.assertIn(x, end)
    was, serve.WORK_BUDGET_SEC = serve.WORK_BUDGET_SEC, 3
    try:
      _, _, _, s = await self.go(task, make, *[bash("true")] * 8, Message("late"))
    finally:
      serve.WORK_BUDGET_SEC = was
    self.assertIn("NEVER MADE", s.logs[-1])
    self.assertIn("budget REACHED", s.logs[-1])

  async def test_placeholders_are_sent_back(self):
    final, asks, calls, _ = await self.go("Write @/memo.md", bash("sleep .02; echo 'The whole cost of the work is {total_cost:,.2f}' > memo.md"), Message("a"),
                                          bash("sleep .02; echo 'The whole cost of the work is 12' > memo.md"), Message("b"), Message("NO FINDINGS"), Message("done"))
    self.assertIn("placeholders nobody filled in: {total_cost:,.2f}", asks[0])
    self.assertEqual((final, len(asks)), ("b", 1))


if __name__ == "__main__":
  unittest.main()
