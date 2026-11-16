"""Regression tests for the one check command (scripts/check.py)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check.py"
KB_CHECK = ".claude/skills/maintain-kb/scripts/kb_check.py"
PASSING_TEST = "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
FAILING_TEST = "import unittest\n\nclass T(unittest.TestCase):\n    def test_bad(self):\n        self.fail()\n"


class CheckCommandTest(unittest.TestCase):
    """Runs a copy of check.py in a stub repo whose tests and kb_check we control."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "scripts").mkdir()
        shutil.copy(SCRIPT, self.repo / "scripts/check.py")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_script(self):
        return subprocess.run([sys.executable, "scripts/check.py"], cwd=self.repo, capture_output=True, text=True)

    def test_all_pass(self):
        self.write("tests/test_stub.py", PASSING_TEST)
        self.write(KB_CHECK, "import sys\nassert sys.argv[1:] == ['docs/kb']\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("2 of 2 passed", r.stdout)

    def test_failing_tests_fail_the_run_and_kb_check_still_runs(self):
        self.write("tests/test_stub.py", FAILING_TEST)
        self.write(KB_CHECK, "print('kb_check ran')\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertIn("kb_check ran", r.stdout)
        self.assertIn("check failed: unit tests", r.stdout)
        self.assertNotIn("check failed: kb_check", r.stdout)
        self.assertIn("1 of 2 passed", r.stdout)

    def test_failing_kb_check_fails_the_run(self):
        self.write("tests/test_stub.py", PASSING_TEST)
        self.write(KB_CHECK, "raise SystemExit(1)\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertIn("check failed: kb_check", r.stdout)


if __name__ == "__main__":
    unittest.main()
