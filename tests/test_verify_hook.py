"""Regression tests for the verify Stop hook (verify/scripts/verify_hook.py)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude/skills/verify/scripts/verify_hook.py"
PASS = [sys.executable, "-c", "pass"]
FAIL = [sys.executable, "-c", "import sys; print('boom'); sys.exit(1)"]


class VerifyHookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.edit(text="x = 1\n")
        self.git("add", ".")
        self.git("commit", "-qm", "init")
        self.transcripts = root / "transcripts"
        self.transcripts.mkdir()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout

    def run_hook(self, command, cwd=None):
        data = {"cwd": str(cwd or self.repo), "transcript_path": str(self.transcripts / "t.jsonl")}
        return subprocess.run([sys.executable, str(HOOK), *command], input=json.dumps(data),
                              capture_output=True, text=True)

    def edit(self, name="app.py", text="x = 2\n"):
        (self.repo / name).write_text(text)

    def test_silent_without_a_command_or_outside_git(self):
        outside = Path(self.tmp.name) / "plain"
        outside.mkdir()
        for case, command, cwd in (("no command", [], None), ("outside git", FAIL, outside)):
            with self.subTest(case):
                r = self.run_hook(command, cwd)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_pass_is_silent_and_unchanged_state_skips_the_run(self):
        r = self.run_hook(PASS)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        # Nothing changed since the green run, so even a failing command isn't run.
        self.assertEqual(self.run_hook(FAIL).returncode, 0)

    def test_failure_blocks_with_output_once_per_state(self):
        self.run_hook(PASS)
        self.edit()
        r = self.run_hook(FAIL)
        self.assertEqual(r.returncode, 2)
        self.assertIn("boom", r.stderr)
        self.assertIn("exit 1", r.stderr)
        # Claude stops again without changing anything: let it stop.
        self.assertEqual(self.run_hook(FAIL).returncode, 0)
        # A new change is a new state: block again.
        self.edit(text="x = 3\n")
        self.assertEqual(self.run_hook(FAIL).returncode, 2)

    def test_untracked_file_content_counts_as_a_change(self):
        self.edit("new.py", "a = 1\n")
        self.run_hook(PASS)
        self.edit("new.py", "a = 2\n")
        self.assertEqual(self.run_hook(FAIL).returncode, 2)

    def test_files_written_by_the_run_do_not_trigger_the_next_run(self):
        writes_report = [sys.executable, "-c", "open('report.txt', 'w').write('ok')"]
        self.assertEqual(self.run_hook(writes_report).returncode, 0)
        self.assertEqual(self.run_hook(FAIL).returncode, 0)

    def test_undecodable_output_still_blocks(self):
        self.edit()
        r = self.run_hook([sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'\\xff boom'); sys.exit(1)"])
        self.assertEqual(r.returncode, 2)
        self.assertIn("boom", r.stderr)

    def test_renamed_file_content_counts_as_a_change(self):
        self.git("mv", "app.py", "a b.py")
        self.run_hook(PASS)
        self.edit("a b.py", "x = 9\n")
        self.assertEqual(self.run_hook(FAIL).returncode, 2)

    def test_missing_command_does_not_block(self):
        self.edit()
        r = self.run_hook(["no-such-command-xyz"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("could not run", r.stderr)


if __name__ == "__main__":
    unittest.main()
