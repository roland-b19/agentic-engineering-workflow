"""Regression tests for the decision renumbering script (merge-branch/scripts/renumber_decisions.py)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".claude/skills/merge-branch/scripts/renumber_decisions.py"
FORMAT = "<!--\n## D-001: <decision> (<YYYY-MM-DD>)\n-->\n"


def entry(n, title):
    return f"\n## D-{n:03d}: {title} (2026-01-01)\n- **Status:** active\n"


class RenumberTest(unittest.TestCase):
    PAGE = "docs/kb/decisions/general.md"  # one decision page per area

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.write(self.PAGE, "# Decisions\n" + FORMAT + entry(1, "One") + entry(2, "Two"))
        self.commit("base")
        self.git("checkout", "-q", "-b", "feature")
        self.append(self.PAGE, entry(3, "Ours A") + entry(4, "Ours B (see D-003, D-002)"))
        self.write("docs/kb/log.md", "- Decided D-003 and D-004 (D-003–D-004).\n")
        self.commit("feature decisions")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def append(self, rel, text):
        self.write(rel, (self.repo / rel).read_text() + text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def run_script(self, target="main", cwd=""):
        return subprocess.run([sys.executable, str(SCRIPT), target], cwd=self.repo / cwd, capture_output=True, text=True)

    def main_adds(self, *numbers):
        self.git("checkout", "-q", "main")
        self.append(self.PAGE, "".join(entry(n, f"Theirs {n}") for n in numbers))
        self.commit("main decisions")
        self.git("checkout", "-q", "feature")

    def test_branch_decisions_follow_the_target(self):
        self.main_adds(3)
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("D-003 -> D-004", r.stdout)
        self.assertIn("D-004 -> D-005", r.stdout)
        decisions = (self.repo / self.PAGE).read_text()
        self.assertIn("## D-004: Ours A", decisions)
        self.assertIn("## D-005: Ours B (see D-004, D-002)", decisions)  # D-002 is shared: unchanged
        self.assertIn("## D-001: <decision>", decisions)  # the format example is untouched
        self.assertEqual((self.repo / "docs/kb/log.md").read_text(),
                         "- Decided D-004 and D-005 (D-004–D-005).\n")  # one pass: no D-004 -> D-005 chain

    def test_runs_from_a_subfolder(self):
        self.main_adds(3)
        self.assertEqual(self.run_script(cwd="docs").returncode, 0)
        self.assertIn("## D-004: Ours A", (self.repo / self.PAGE).read_text())

    def test_nothing_to_do_when_branch_numbers_are_already_higher(self):
        r = self.run_script()  # main added nothing
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nothing to renumber", r.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_archived_decisions_count_on_the_target(self):
        self.git("checkout", "-q", "main")
        self.write("docs/kb/archive/decisions.md", "# Archive\n" + entry(3, "Theirs, superseded"))
        self.commit("archive")
        self.git("checkout", "-q", "feature")
        self.assertIn("D-003 -> D-004", self.run_script().stdout)

    def test_refuses_with_uncommitted_changes(self):
        self.main_adds(3)
        self.append("docs/kb/log.md", "dirty\n")
        r = self.run_script()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("uncommitted", r.stderr)
        self.assertIn("## D-003: Ours A", (self.repo / self.PAGE).read_text())


class PageBeforeSplitTest(RenumberTest):
    """A KB made before decisions were split by area keeps them in one decisions.md."""
    PAGE = "docs/kb/decisions.md"

    def test_target_split_by_area_after_the_branch_started(self):
        self.git("checkout", "-q", "main")
        self.git("rm", "-q", self.PAGE)
        self.write("docs/kb/decisions/early.md", "# Early\n" + entry(1, "One"))
        self.write("docs/kb/decisions/late.md", "# Late\n" + entry(2, "Two") + entry(3, "Theirs"))
        self.commit("split by area")
        self.git("checkout", "-q", "feature")
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("D-003 -> D-004", r.stdout)
        self.assertIn("D-004 -> D-005", r.stdout)


if __name__ == "__main__":
    unittest.main()
