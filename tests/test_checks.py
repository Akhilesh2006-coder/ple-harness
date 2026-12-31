"""SHELL_TEXT, VALUES and CLAIMS. Offline."""
import os, re, shutil, subprocess, sys, tempfile, unittest
os.environ.update(SHELL_TEXT="1", VALUES="1", CLAIMS="1", REGISTER="1", WORK_BUDGET_SEC="1200")
from common import ROOT, Message, Session, call, drive
sys.path.insert(0, ROOT)
import claims, register, serve, shelltext, verify

bash = lambda c: call(("bash", {"command": c}))
KNOWN = {"HOME", "PATH"}


def run(command):
  p = subprocess.run(["bash", "-c", command], capture_output=True, text=True)
  return p.returncode, p.stdout


class ShellText(unittest.TestCase):

  def safe(self, command):
    return shelltext.protect(command, KNOWN)

  def test_money_in_inline_python(self):
    c = 'python3 -c "print(\'cap $395,000, $0.35/lb, $/ft\')"'
    self.assertNotIn("395", run(c)[1])  # the damage
    got, what = self.safe(c)
    self.assertEqual(run(got), (0, "cap $395,000, $0.35/lb, $/ft\n"))
    self.assertEqual(len(what), 2)

  def test_maths_templates_and_fences(self):
    c = 'python3 -c "\nc = 5\nprint(f\'$S_{{DS}}$ ${c:,.2f} ```json $$x$$\')"'
    self.assertEqual(run(self.safe(c)[0]), (0, "$S_{DS}$ $5.00 ```json $$x$$\n"))

  def test_open_heredoc(self):
    for word, text in (("EOF", "$1,824 for $S_x"), ("-EOF", "$1,824 for $S_x")):
      self.assertEqual(run(self.safe(f"cat <<{word}\n{text}\nEOF\necho $((1+1))")[0]), (0, text + "\n2\n"))

  def test_left_alone(self):
    for c in ("python3 - <<'EOF'\nprint('$395,000')\nEOF", "awk '{print $1}' f", "awk \"{print \\$1}\" f",
              'f() { echo "$1 $2"; }; f a b', 'set -- a b; echo "$1"', "python3 -c 'print(\"$5\")'",
              'for f in *.py; do python3 -c "print(\'$f\')"; done', 'N=3; python3 -c "print($N)"',
              'read -r A B <<< "1 2"; python3 -c "print($A)"', 'python3 -c "print(\'$HOME\', \'$(pwd)\')"',
              'echo "$?" "$@" "$#" "$!" "$$"', 'echo "$(awk \'{print $2}\' f)"', 'echo "${UNSET:-3}"',
              "cat <<EOF\n$HOME $(date) `date`\nEOF", "V=1\ncat <<EOF\n${V}\nEOF", '. ./env; python3 -c "print($X)"',
              "echo $'it\\'s $5'", "# it's $5 \"here\necho 1", 'cat > a.sh <<EOF\n#!/bin/bash\necho $1\nEOF',
              'grep "x$" f', 'python3 -c "import re; print(re.findall(r\'a$\', \'a\'))"'):
      self.assertEqual(self.safe(c), (c, []), c)

  def test_never_breaks_on_odd_input(self):
    for c in ('echo "$5', "cat <<EOF\n$5", "'", '"', "$", "\\", 'python3 -c "', '"$(', "<<", "cat <<A <<B\n$1\nA\n$2\nB\n"):
      self.safe(c)

  def test_names_unknown(self):
    self.assertEqual(shelltext.protect('python3 -c "print(\'$S_x $5\')"')[1], ["$5"])


CRIT = [("p.1", "3.1 Load factor\nWind is 1.0W at strength level.\n3.2 Deflection must not exceed 0.55 in.\n"
                "4.1 Damping shall be taken as 5 percent.\n4.2 Provide at least sixteen anchors.\n"
                "4.3 Wall pressures act on the gross wall area.\n5.1 The capacity is 1,400 lb per foot.\n"
                "Note 7 Openings are 3/4 in clear.\nTable 2-1 Stiffness\nBF-1 55\n5.2 Pay in USD.")]


class Values(unittest.TestCase):

  def flagged(self, *rows, files=None):
    rows = register.rows_of("r.csv", "\n".join(("document,clause,requirement,value",) + rows).encode())
    return [n for n, _ in register.unsupported(files or {"/t/EOR-A2-S01_Criteria_Rev2.pdf": CRIT}, rows)]

  def test_wrong_and_filler(self):
    self.assertEqual(self.flagged("EOR-A2-S01,3.2,deflection,0.65 in", "EOR-A2-S01,4.3,gross area,1.0", "EOR-A2-S01,Section 3.2,deflection,0.55 in"), [1, 2])

  def test_other_ways_to_write_it(self):
    self.assertEqual(self.flagged("EOR-A2-S01,4.1,damping,0.05", "EOR-A2-S01,4.2,anchors,16", "EOR-A2-S01,5.1,capacity,1.4 kips/ft", "EOR-A2-S01,Note 7,gap,0.75 in", "EOR-A2-S01,Table 2-1,k,55", 'EOR-A2-S01,"3.1, 3.2",both,0.55'), [])

  def test_a_long_table_above_its_caption(self):
    cells = "\n".join(f"BF-{n}\nX\n{n}00" for n in range(1, 25))
    doc = [("p.1", "3 Frames\n77\nTable 3-0 Other\n" + cells + "\nTable 3-1 Stiffness k\n3.1 Text")]
    self.assertEqual(self.flagged("EOR-A2-S01,Table 3-1,k,100", "EOR-A2-S01,Table 3-1,k,77", files={"/t/EOR-A2-S01_Criteria_Rev2.pdf": doc}), [2])

  def test_silent_when_not_sure(self):
    self.assertEqual(self.flagged("EOR-A2-S01,9.9,not there,7", "XX-1,3.2,other document,7", "EOR-A2-S01,Sheet S-2,picture,7", "EOR-A2-S01,4.3,gross area,by gross area"), [])

  def test_superseded_text_is_no_support(self):
    old = [("p.1", "3.2 Deflection must not exceed 0.65 in.\n4.1 x\n5.1 y")]
    self.assertEqual(self.flagged("EOR-A2-S01,3.2,deflection,0.65 in", files={"/t/EOR-A2-S01_Criteria_Rev2.pdf": CRIT, "/t/superseded/EOR-A2-S01_Rev0_SUPERSEDED.pdf": old}), [1])


class Library:

  async def files(self):
    return {"/t/EOR-A2-S01_Criteria_Rev2.pdf": CRIT}


class Look(unittest.IsolatedAsyncioTestCase):

  async def test_values_are_named_with_the_comparison_and_after_it(self):
    with tempfile.TemporaryDirectory() as d:
      s, p = Session(d), d + "/constraint_register.csv"
      register.FULL, old = d + "/full.txt", register.FULL
      head = "document,clause,requirement,value\n"
      row = "EOR-A2-S01,3.2,deflection,{} in\n"
      try:
        for values in (True, False):
          roll = register.Roll("constraint_register.csv", values)
          open(p, "w").write(head + row.format(0.65))
          first = await roll.look(s, Library(), [p], 500)
          self.assertEqual("does not occur in the clause they cite" in first, values)
          self.assertIn("Numbered clauses without a row", first)
          again = await roll.look(s, Library(), [p], 500)
          self.assertEqual("row 1: EOR-A2-S01" in again, values)
          self.assertTrue(roll.done)
        roll = register.Roll("constraint_register.csv", True)
        open(p, "w").write(head + row.format(0.55))
        self.assertIn("never a filler", await roll.look(s, Library(), [p], 500))
        self.assertEqual(await roll.look(s, Library(), [p], 500), "")
      finally:
        register.FULL = old


class Numbers(unittest.TestCase):

  def test_false_statements(self):
    for t in ("Deflection Y: 0.6329 in <= 0.55 in (OK)", "change = 13.34% ≤ 5.0% (PASS)", "1,450 plf < 1,400 plf OK", "FS 1.31 >= 1.5", "cost $410,000 <= $395,000"):
      self.assertEqual(len(claims.false_claims(t)), 1, t)

  def test_true_or_not_a_statement(self):
    for t in ("0.41 in <= 0.55 in", "ka = 1.0 + Lf / 100 <= 2.0", "(<12% passing No. 200, PI <= 6)", "1.61 <= 1.40 (FAIL)",
              "9 in <= 2 ft", "0.55 <= 0.55", "x <- 5", "Table 5 D/C <= 1.0", "2 < 10^3", "12 -> 5", "5.0 < 5.0", "<b>12</b>", "0 < 5 < 3x"):
      self.assertEqual(claims.false_claims(t), [], t)

  def test_measured_lines(self):
    for line, bad in (("MEASURED | drift | 0.63 in | <= 0.55 in | PASS", True), ("MEASURED | drift | 0.5 in | <= 0.55 in | PASS", False),
                      ("MEASURED | cost | $310,500 | <= $310,000 | PASS", True), ("MEASURED | FS | 1.2 | >= 1.5 | PASS", True),
                      ("MEASURED | drift | 0.63 | <= 0.55 | FAIL", False), ("MEASURED | gap | 9 in | <= 2 ft | PASS", False),
                      ("MEASURED | shear D/C | 869.4/1039.5 = 0.836 | <= 1.000 | PASS", False), ("MEASURED | D/C | 1100/1039.5 = 1.058 | <= 1.0 | PASS", True),
                      ("MEASURED | D/C | 869.4/1039.5 | <= 1.0 | PASS", False), ("MEASURED | band | 60 - 41.2 | <= 20 | PASS", False), ("MEASURED | defl | 2.49 in (S08) | <= 1.60 in | PASS", True),
                      ("MEASURED | n | 3 | 5 | PASS", False), ("MEASURED | a", False)):
      self.assertEqual(claims.contradiction(line), bad, line)


READ = "python3 -c \"n=len(open('model.md').read()); print('MEASURED | length |', n, '| <= {} | PASS')\""
EX = "python3 -c \"x=2.5*{}; print('EXAMPLE | reaction |', x, '| {} | PASS')\""


class Finish(unittest.IsolatedAsyncioTestCase):

  async def asyncSetUp(self):
    self.d = tempfile.mkdtemp()
    verify.MARKER = self.d + "/.measured"
    serve.WATCH_ROOTS = self.d

  async def asyncTearDown(self):
    shutil.rmtree(self.d)

  async def go(self, *script, make="printf abc > model.md"):
    s = Session(self.d, "Write " + self.d + "/model.md")
    real = s.exec

    async def steady(command, timeout_sec=120):
      return await real(command.replace("/tmp/.ple_start", self.d + "/.start"))
    s.exec = steady
    final, sent = await drive(serve, s, [bash("sleep .02; " + make), *script] + [Message("later")] * 5)
    users = [m["content"] for m in sent[-1]["messages"] if m["role"] == "user"][1:]
    return users, sent[-1]["messages"], s

  def docs(self):
    open(self.d + "/crit.txt", "w").write("1 Method\n9.8 Verification example VE-1\nAn implementation must reproduce the following: 10.0 kips and 7.5 kips.\n")

  async def test_honest_run_is_asked_once(self):
    asks, _, s = await self.go(Message("a"), bash(READ.format(5)), Message("done"))
    self.assertEqual(len(asks), 1, asks)
    self.assertIn("Recompute each demand", asks[0])
    self.assertNotIn("EXAMPLE |", asks[0])
    self.assertFalse([x for x in s.logs if x.startswith("claims:") and "Error" in x])

  async def test_a_pass_over_its_limit(self):
    asks, _, _ = await self.go(Message("a"), bash(READ.format(2)), Message("done"), bash(READ.format(5)), Message("done"))
    self.assertIn("say PASS although", asks[1])
    self.assertEqual(len(asks), 2)

  async def test_typed_lines(self):
    asks, _, _ = await self.go(Message("a"), bash("python3 -c \"open('model.md'); print('MEASURED | length | 3 | <= 5 | PASS')\""), Message("done"))
    self.assertIn("written out in your command", asks[1])

  async def test_false_statement_in_the_file(self):
    asks, _, _ = await self.go(Message("a"), bash(READ.format(50)), Message("done"), bash("echo 'y 0.51 in <= 0.55 in' > model.md"), bash(READ.format(50)), Message("done"), make="echo 'y 0.63 in <= 0.55 in (OK)' > model.md")
    self.assertIn("model.md: y 0.63 in <= 0.55 in", asks[0])
    self.assertIn("contradict their own numbers", asks[1])
    self.assertEqual(len(asks), 2)

  async def test_example_is_required_and_compared(self):
    self.docs()
    asks, _, _ = await self.go(Message("a"), bash(READ.format(5)), Message("done"), bash(EX.format(3, 7.6)), Message("done"), bash(EX.format(5, "10.0")), Message("done"))
    self.assertIn("crit.txt: ...", asks[0])
    self.assertIn("No command has printed EXAMPLE", asks[1])
    self.assertIn("published result is not in the document", asks[2])

  async def test_example_reproduced(self):
    self.docs()
    asks, _, _ = await self.go(Message("a"), bash(READ.format(5)), bash(EX.format(4, "10.0")), Message("done"))
    self.assertEqual(len(asks), 1, asks)

  async def test_example_far_off(self):
    self.docs()
    asks, _, _ = await self.go(Message("a"), bash(READ.format(5)), bash(EX.format(5, "10.0")), Message("done"))
    self.assertIn("is not reproduced", asks[1])

  async def test_three_send_backs_at_most(self):
    self.docs()
    asks, _, _ = await self.go(Message("a"), Message("b"), Message("c"), Message("d"))
    self.assertEqual(len(asks), 3)

  async def test_the_shell_note_reaches_the_model(self):
    _, messages, _ = await self.go(Message("a"), make="python3 -c \"open('model.md','w').write('cap \\$5, $395,000')\"")
    self.assertEqual(open(self.d + "/model.md").read(), "cap $5, $395,000")
    tool = next(m for m in messages if m["role"] == "tool")
    self.assertIn("put a backslash before 1", tool["content"])


if __name__ == "__main__":
  unittest.main()
