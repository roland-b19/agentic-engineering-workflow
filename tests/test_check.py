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
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "scripts").mkdir()
        shutil.copy(SCRIPT, self.repo / "scripts/check.py")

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

    def test_each_test_file_is_its_own_check_and_all_run_after_a_failure(self):
        self.write("tests/test_a.py", FAILING_TEST)
        self.write("tests/test_b.py", PASSING_TEST)
        self.write(KB_CHECK, "open('kb_ran', 'w').close()\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertTrue((self.repo / "kb_ran").exists())
        self.assertIn("--- tests/test_a.py\n", r.stdout)
        self.assertIn("test_bad", r.stdout)  # the failing check's output is shown
        self.assertNotIn("--- tests/test_b.py", r.stdout)
        self.assertIn("check failed: tests/test_a.py", r.stdout)
        self.assertNotIn("check failed: kb_check", r.stdout)
        self.assertIn("2 of 3 passed", r.stdout)

    def test_a_passing_check_still_shows_its_warn_lines(self):
        self.write("tests/test_stub.py", PASSING_TEST)
        self.write(KB_CHECK, "print('WARN: page is stale')\nprint('fine')\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARN: page is stale\n", r.stdout)
        self.assertNotIn("fine", r.stdout)


if __name__ == "__main__":
    unittest.main()
