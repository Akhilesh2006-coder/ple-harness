"""VERIFY: a finish needs measured results. Offline."""
import os, shutil, sys, tempfile, unittest
os.environ.update(VERIFY="1", WORK_BUDGET_SEC="1200")
from common import ROOT, Message, Session, call, drive
sys.path.insert(0, ROOT)
import serve, verify

bash = lambda c: call(("bash", {"command": c}))
READ = "python3 -c \"n=len(open('model.ifc').read()); print('MEASURED | length |', n, '| 3 |', 'PASS' if n == 3 else 'FAIL')\""


class Finish(unittest.IsolatedAsyncioTestCase):

  async def asyncSetUp(self):
    self.d = tempfile.mkdtemp()
    verify.MARKER = self.d + "/.measured"
    serve.WATCH_ROOTS = self.d

  async def asyncTearDown(self):
    shutil.rmtree(self.d)

  async def go(self, *script):
    s = Session(self.d, "Write " + self.d + "/model.ifc")
    real = s.exec

    async def steady(command, timeout_sec=120):
      return await real(command.replace("/tmp/.ple_start", self.d + "/.start"))
    s.exec = steady
    final, sent = await drive(serve, s, [bash("sleep .02; printf abc > model.ifc"), *script] + [Message("later")] * 5)
    asks = [m["content"] for m in sent[-1]["messages"] if m["role"] == "user"][1:]
    return final, asks

  async def test_measured_once_is_enough(self):
    final, asks = await self.go(Message("a"), bash(READ), Message("done"))
    self.assertEqual((final, len(asks)), ("done", 1))
    self.assertIn("MEASURED | what", asks[0])
    self.assertNotIn("give the computed value", asks[0])  # replaces the old audit

  async def test_claims_alone_are_sent_back_three_times_at_most(self):
    final, asks = await self.go(Message("a"), Message("| clashes | 0 | PASS |"), Message("PASS"), Message("end"))
    self.assertEqual((final, len(asks)), ("end", 3))
    self.assertIn("No command has printed", asks[1])

  async def test_the_mep_run(self):
    # arithmetic on planned numbers, then a check that never opens the model
    open(self.d + "/rules.py", "w").write("top = 2950 + 63.5\nprint('MEASURED | tray top |', top, '| 3114.6 | PASS')\n")
    _, asks = await self.go(Message("a"), bash("python3 rules.py"), Message("PASS"), bash(READ), Message("done"))
    self.assertIn("does not open any final deliverable", asks[1])
    self.assertEqual(len(asks), 2)

  async def test_a_check_in_a_script_counts(self):
    open(self.d + "/check.py", "w").write("print('MEASURED | size |', len(open('model.ifc').read()), '| 3 | PASS')\n")
    _, asks = await self.go(Message("a"), bash("python3 check.py"), Message("done"))
    self.assertEqual(len(asks), 1)

  async def test_a_failing_line_is_named(self):
    _, asks = await self.go(Message("a"), bash("printf abcd > model.ifc"), bash(READ), Message("done"),
                            bash("printf abc > model.ifc"), bash(READ), Message("done"))
    self.assertIn("MEASURED | length | 4 | 3 | FAIL", asks[1])
    self.assertEqual(len(asks), 2)

  async def test_a_change_after_the_check(self):
    _, asks = await self.go(Message("a"), bash(READ), bash("sleep .02; printf xyz > model.ifc"), Message("done"),
                            bash(READ), Message("done"))
    self.assertIn("Changed after your last check: model.ifc", asks[1])
    self.assertEqual(len(asks), 2)

  async def test_echo_and_errors_do_not_count(self):
    _, asks = await self.go(Message("a"), bash("echo 'MEASURED | model.ifc | 3 | 3 | PASS'"),
                            bash(READ + "; exit 1"), Message("done"))
    self.assertIn("No command has printed", asks[1])

  async def test_no_failures_is_not_a_failure(self):
    self.assertFalse(verify.FAILED.search("MEASURED | FAIL lines in log | 0 | 0 | PASS"))
    self.assertTrue(verify.FAILED.search("MEASURED | clashes | 35 | 0 | FAIL"))


if __name__ == "__main__":
  unittest.main()
