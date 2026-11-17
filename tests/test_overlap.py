"""Regression tests for merge-branch's overlap check (merge-branch/scripts/overlap.py)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".claude/skills/merge-branch/scripts/overlap.py"


class RepoCase(unittest.TestCase):
    """A GitHub-like setup: a bare origin, its clone as the main folder, and worktrees made from it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name))
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.root / "origin.git")], check=True)
        self.main = self.root / "main"
        subprocess.run(["git", "clone", "-q", str(self.root / "origin.git"), str(self.main)],
                       check=True, capture_output=True)
        self.git(self.main, "config", "user.email", "test@example.com")
        self.git(self.main, "config", "user.name", "Test")
        self.git(self.main, "switch", "-q", "-c", "main")
        for name in ("a.txt", "b.txt", "docs/kb/status.md"):
            self.write(self.main, name, "start\n")
        self.write(self.main, ".gitignore", ".claude/worktrees/\n*.log\n")
        self.git(self.main, "add", ".")
        self.git(self.main, "commit", "-qm", "init")
        self.git(self.main, "push", "-q", "-u", "origin", "main")
        self.git(self.main, "remote", "set-head", "origin", "main")

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout

    def write(self, cwd, name, text):
        path = Path(cwd) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def worktree(self, name):
        path = self.main / ".claude/worktrees" / name
        self.git(self.main, "worktree", "add", "-q", "-b", name, str(path), "origin/main")
        return path

    def land_on_main(self, name, text):
        """Another session's change, merged: committed on main and pushed."""
        self.write(self.main, name, text)
        self.git(self.main, "commit", "-qam", f"change {name}")
        self.git(self.main, "push", "-q", "origin", "main")


class OverlapTest(RepoCase):
    def run_script(self, cwd, *args):
        r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_git_never_runs_the_folders_fsmonitor(self):
        marker = self.root / "fsmonitor-ran"
        monitor = self.root / "monitor.sh"
        monitor.write_text(f"#!/bin/sh\ntouch '{marker}'\n")
        monitor.chmod(0o755)
        self.git(self.main, "config", "core.fsmonitor", str(monitor))
        self.git(self.main, "status")
        self.assertTrue(marker.exists(), "plain git should run the fsmonitor, or this test proves nothing")
        marker.unlink()
        sys.path.insert(0, str(SCRIPT.parent))
        import overlap
        self.assertIsNotNone(overlap.git(str(self.main), "status", "--porcelain"))
        self.assertFalse(marker.exists())

    def test_no_overlap(self):
        wt = self.worktree("feat")
        self.write(wt, "a.txt", "mine\n")
        self.assertIn("No overlap with origin/main or other worktrees.", self.run_script(wt))

    def test_change_on_the_target_since_the_branch_started(self):
        wt = self.worktree("feat")
        self.land_on_main("a.txt", "theirs\n")
        self.write(wt, "a.txt", "mine\n")
        out = self.run_script(wt)
        self.assertIn("- changed on origin/main since this branch started: a.txt", out)

    def test_committed_and_uncommitted_work_in_another_worktree(self):
        wt, other = self.worktree("feat"), self.worktree("other")
        self.write(other, "a.txt", "theirs, uncommitted\n")
        self.write(other, "new.txt", "theirs, committed\n")
        self.git(other, "add", "new.txt")
        self.git(other, "-c", "user.email=t@e.com", "-c", "user.name=T", "commit", "-qm", "new")
        self.write(wt, "a.txt", "mine\n")
        self.write(wt, "new.txt", "mine\n")  # untracked here
        out = self.run_script(wt)
        self.assertIn(f"- changed by other in {other}: a.txt, new.txt", out)

    def test_a_committed_rename_lists_its_old_path(self):
        wt, other = self.worktree("feat"), self.worktree("other")
        self.git(wt, "mv", "a.txt", "moved.txt")
        self.git(wt, "-c", "user.email=t@e.com", "-c", "user.name=T", "commit", "-qm", "move")
        self.write(other, "a.txt", "theirs\n")
        self.assertIn(f"- changed by other in {other}: a.txt", self.run_script(wt))

    def test_routine_kb_files_are_listed_apart(self):
        wt, other = self.worktree("feat"), self.worktree("other")
        self.write(other, "docs/kb/status.md", "theirs\n")
        self.write(wt, "docs/kb/status.md", "mine\n")
        out = self.run_script(wt)
        self.assertIn("No overlap with origin/main or other worktrees.", out)
        self.assertIn("Routine KB files, which merge-branch resolves: docs/kb/status.md (other)", out)

    def test_main_folder_counts_as_other_work(self):
        wt = self.worktree("feat")
        self.write(self.main, "b.txt", "edited in the main folder\n")
        self.write(wt, "b.txt", "mine\n")
        self.assertIn(f"- changed by main in {self.main}: b.txt", self.run_script(wt))

    def test_outside_git_or_without_a_target(self):
        plain = self.root / "plain"
        plain.mkdir()
        self.assertIn("not in a git work tree", self.run_script(plain))
        self.assertIn("no target branch found (nope)", self.run_script(self.main, "nope"))


if __name__ == "__main__":
    unittest.main()
