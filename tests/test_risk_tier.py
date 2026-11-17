"""Regression tests for the risk tier script (review-change/scripts/risk_tier.py)."""
import subprocess
import sys
import unittest
from pathlib import Path

from test_overlap import RepoCase

SCRIPT = Path(__file__).resolve().parents[1] / ".claude/skills/review-change/scripts/risk_tier.py"
CONVENTIONS = "docs/kb/conventions.md"


def page(low="`docs/**`, `**/README.md`", high="`.github/**`, `**/*_hook.py`, `src/a?.py`"):
    return ("# Conventions\n\n## One way to do each job\n"
            "- **Tests:** unittest.\n"
            "- **Risk tiers:** the tier script reads the lists below.\n"
            f"  - **Low:** {low}\n"
            f"  - **High:** {high}\n"
            "- **Merge on green:** off\n  - **High:** `src/**` (another entry's line: not read)\n")


class TierRepoCase(RepoCase):
    """A clone on a feature branch, whose main has a conventions page with tier lists."""

    def setUp(self):
        super().setUp()
        self.set_page(page())
        self.write(self.main, ".github/workflows/ci.yml", "on: push\n")
        self.git(self.main, "add", ".")
        self.git(self.main, "commit", "-qm", "conventions")
        self.git(self.main, "push", "-q", "origin", "main")
        self.git(self.main, "switch", "-q", "-c", "feature")

    def set_page(self, text):
        self.write(self.main, CONVENTIONS, text)

    def on_main(self, text):
        """Commit a conventions page on main and push it, then come back to the feature branch."""
        self.git(self.main, "switch", "-q", "main")
        self.set_page(text)
        self.git(self.main, "commit", "-qam", "page")
        self.git(self.main, "push", "-q", "origin", "main")
        self.git(self.main, "switch", "-q", "feature")

    def commit(self, *names):
        for name in names:
            self.write(self.main, name, "x\n")
        self.git(self.main, "add", ".")
        self.git(self.main, "commit", "-qm", "change")

    def run_script(self, cwd=None, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or self.main,
                              capture_output=True, text=True)

    def tier(self, cwd=None):
        r = self.run_script(cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.split("\n")[0], r.stdout


class RiskTierTest(TierRepoCase):
    def test_nothing_changed_is_low(self):
        self.assertEqual(self.tier()[0], "Low")

    def test_low_when_every_path_matches_low(self):
        self.commit("docs/a.md", "README.md", "lib/deep/README.md")  # **/ matches zero folders too
        tier, out = self.tier()
        self.assertEqual(tier, "Low")
        self.assertIn("Low: README.md matches **/README.md", out)

    def test_medium_for_a_path_in_no_list(self):
        self.commit("docs/a.md", "src/main.py")
        tier, out = self.tier()
        self.assertEqual(tier, "Medium")
        self.assertIn("Medium: src/main.py is in no list", out)
        self.assertNotIn("docs/a.md", out)

    def test_high_wins_over_the_others(self):
        self.commit("docs/a.md", "src/main.py", "tools/guard_hook.py")
        tier, out = self.tier()
        self.assertEqual(tier, "High")
        self.assertEqual(out.strip().split("\n")[1:], ["High: tools/guard_hook.py matches **/*_hook.py"])

    def test_star_and_question_mark_stay_in_one_folder(self):
        self.commit("src/ab.py", "src/a/b.py", "src/abc.py", "x_hook.py/y")
        tier, out = self.tier()
        self.assertEqual(tier, "High")
        self.assertIn("High: src/ab.py matches src/a?.py", out)
        for path in ("src/a/b.py", "src/abc.py", "x_hook.py/y"):
            self.assertNotIn(f"High: {path}", out)

    def test_trailing_double_star_matches_everything_below(self):
        self.write(self.main, ".github/workflows/ci.yml", "on: pull_request\n")
        self.assertIn("High: .github/workflows/ci.yml matches .github/**", self.tier()[1])

    def test_uncommitted_and_untracked_files_count(self):
        self.write(self.main, "a.txt", "changed\n")
        self.assertEqual(self.tier()[0], "Medium")
        self.git(self.main, "checkout", "--", "a.txt")
        self.write(self.main, "new_hook.py", "x\n")  # untracked
        self.assertEqual(self.tier()[0], "High")

    def test_a_rename_out_of_a_high_path_stays_high(self):
        self.git(self.main, "mv", ".github/workflows/ci.yml", "docs/ci.yml")  # staged, not committed
        self.assertEqual(self.tier()[0], "High")
        self.git(self.main, "commit", "-qm", "move")
        tier, out = self.tier()
        self.assertEqual(tier, "High")
        self.assertIn("High: .github/workflows/ci.yml matches .github/**", out)

    def test_lists_come_from_the_target_not_the_branch(self):
        self.set_page(page(low="`docs/**`, `.github/**`", high=""))  # the branch tries to lower its tier
        self.commit(".github/workflows/new.yml")
        self.assertEqual(self.tier()[0], "High")

    def test_working_copy_lists_when_the_target_has_no_entry(self):
        self.on_main("# Conventions\n")
        self.set_page(page())
        self.commit("tools/x_hook.py")
        self.assertEqual(self.tier()[0], "High")

    def test_an_empty_list_matches_nothing(self):
        self.on_main(page(low="(none yet)"))
        self.commit("README.md")
        self.assertEqual(self.tier()[0], "Medium")

    def test_missing_entry_or_line_is_an_error(self):
        self.on_main("# Conventions\n")
        self.set_page("# Conventions\n")
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertIn("no Risk tiers entry", r.stderr)
        self.git(self.main, "checkout", "--", CONVENTIONS)
        self.on_main(page().replace("  - **High:**", "  - **Hi:**"))
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertIn("no High line", r.stderr)

    def test_no_target_is_an_error(self):
        self.git(self.main, "remote", "set-head", "origin", "--delete")
        r = self.run_script()
        self.assertEqual(r.returncode, 1)
        self.assertIn("no target branch", r.stderr)

    def test_an_explicit_target(self):
        self.commit("src/main.py")
        r = self.run_script(None, "main")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("Medium\n"))

    def test_runs_from_a_subfolder(self):
        self.commit("src/ab.py")
        self.assertEqual(self.tier(self.main / "docs")[0], "High")


if __name__ == "__main__":
    unittest.main()
