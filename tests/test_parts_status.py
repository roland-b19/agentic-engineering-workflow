"""Regression tests for the work split status script (plan-feature/scripts/parts_status.py)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".claude/skills/plan-feature/scripts/parts_status.py"
sys.path.insert(0, str(SCRIPT.parent))
sys.dont_write_bytecode = True
import parts_status  # noqa: E402
from parts_status import belongs, ci_state, list_branches, list_prs, report  # noqa: E402
from test_overlap import RepoCase  # noqa: E402

ROWS = [("A", ["src/api/"], []), ("B", ["src/ui/"], ["A"]), ("C", ["docs/"], [])]


def pr(number, branch, state="OPEN", rollup=None):
    return {"number": number, "state": state, "headRefName": branch, "statusCheckRollup": rollup or []}


def check_run(status="COMPLETED", conclusion="SUCCESS"):
    return {"__typename": "CheckRun", "status": status, "conclusion": conclusion}


class BelongsTest(unittest.TestCase):
    def test_matching_names(self):
        for branch in ("claude/ps-spike-a-6cc78a",  # the desktop app's form, seen in the plan's spike
                       "origin/claude/ps-spike-a-6cc78a", "worktree-ps-spike-a", "ps-spike-a"):
            with self.subTest(branch=branch):
                self.assertTrue(belongs(branch, "ps-spike-a"))

    def test_other_names(self):
        for branch in ("claude/ps-spike-ab", "claude/x-ps-spike-a", "claude/ps-spike-b-6cc78a", "ps-spike"):
            with self.subTest(branch=branch):
                self.assertFalse(belongs(branch, "ps-spike-a"))


class CiStateTest(unittest.TestCase):
    def test_states(self):
        cases = {
            "none": [],
            "pass": [check_run(), check_run(conclusion="SKIPPED"), {"state": "SUCCESS"}],
            "pending": [check_run(), check_run(status="IN_PROGRESS", conclusion="")],
            "fail": [check_run(status="IN_PROGRESS", conclusion=""), check_run(conclusion="STARTUP_FAILURE")],
        }
        for expected, rollup in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(ci_state(rollup), expected)

    def test_status_contexts_and_unknown_values(self):
        self.assertEqual(ci_state([{"state": "ERROR"}]), "fail")
        self.assertEqual(ci_state([{"state": "EXPECTED"}]), "pending")
        self.assertEqual(ci_state([check_run(conclusion="SOMETHING_NEW")]), "pending")


class ReportTest(unittest.TestCase):
    def test_nothing_started(self):
        self.assertEqual(report("f", ROWS, [], []), [
            "A  not started", "B  waiting for A", "C  not started",
            "Next:", "  start: A, C", "  merge waits for A"])

    def test_parts_under_way(self):
        prs = [pr(3, "claude/f-a-111", "CLOSED"), pr(5, "claude/f-a-222", rollup=[check_run()])]
        lines = report("f", ROWS, ["claude/f-c-333", "origin/claude/f-c-333"], prs)
        self.assertEqual(lines, [
            "A  PR #5 open, CI pass", "B  waiting for A", "C  in progress (claude/f-c-333)",
            "Next:", "  merge next: A (#5, CI pass)"])

    def test_merged_part_unblocks_the_next(self):
        prs = [pr(5, "claude/f-a-222", "MERGED"), pr(6, "worktree-f-c", rollup=[check_run(status="QUEUED")])]
        self.assertEqual(report("f", ROWS, [], prs), [
            "A  merged (#5)", "B  not started", "C  PR #6 open, CI pending",
            "Next:", "  start: B", "  merge waits for B"])

    def test_closed_pr_goes_to_the_user(self):
        prs = [pr(5, "claude/f-a-222", "MERGED"), pr(7, "claude/f-b-444", "CLOSED")]
        lines = report("f", ROWS, [], prs)
        self.assertIn("B  PR #7 closed without merging", lines)
        self.assertEqual(lines[-3:], ["Next:", "  start: C", "  ask the user: B's PR #7 was closed without merging"])

    def test_restarted_part_leaves_its_closed_pr(self):
        prs = [pr(5, "claude/f-a-222", "MERGED"), pr(7, "claude/f-b-444", "CLOSED")]
        lines = report("f", ROWS, ["claude/f-b-444", "claude/f-b-555", "origin/claude/f-b-444"], prs)
        self.assertIn("B  in progress (claude/f-b-555)", lines)
        self.assertNotIn("closed without merging", "\n".join(lines))

    def test_all_merged(self):
        prs = [pr(n, f"claude/f-{p}-1", "MERGED") for n, p in ((1, "a"), (2, "b"), (3, "c"))]
        self.assertEqual(report("f", ROWS, [], prs)[-2:], ["Next:", "  all parts merged: finish the feature"])

    def test_no_gh(self):
        lines = report("f", ROWS, ["claude/f-a-1"], None)
        self.assertEqual(lines, ["A  in progress (claude/f-a-1)", "B  waiting for A", "C  not started",
                                 "gh failed, so merged parts can't be told apart: no next actions"])


class ListBranchesTest(RepoCase):
    def test_local_first_then_origin_without_head(self):
        self.git(self.main, "branch", "claude/f-a-1")
        self.assertEqual(list_branches(self.main), ["claude/f-a-1", "main", "origin/main"])


class ListPrsTest(unittest.TestCase):
    def run_gh(self, prs, returncode=0, since=None):
        done = subprocess.CompletedProcess([], returncode, stdout=__import__("json").dumps(prs), stderr="boom")
        with mock.patch.object(parts_status.subprocess, "run", return_value=done) as run, \
                mock.patch("sys.stderr"):
            return list_prs(".", since), run.call_args.args[0]

    def test_prs_since_the_approval_date(self):
        prs, cmd = self.run_gh([pr(1, "claude/f-a-1")], since="2026-11-17")
        self.assertEqual(prs, [pr(1, "claude/f-a-1")])
        self.assertEqual(cmd[-2:], ["--search", "created:>=2026-11-16"])

    def test_no_date_no_search(self):
        self.assertNotIn("--search", self.run_gh([])[1])

    def test_gh_error(self):
        self.assertIsNone(self.run_gh([], returncode=1)[0])

    def test_full_page_counts_as_failure(self):
        # a full page may have left out an old merged part's PR, which would read as not started
        self.assertIsNone(self.run_gh([pr(n, "x") for n in range(parts_status.GH_LIMIT)])[0])


class MainTest(unittest.TestCase):
    def run_on(self, text):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "f.md"
            page.write_text(text, encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), str(page)], capture_output=True, text=True)

    def test_page_without_work_split(self):
        r = self.run_on("# Plan: f\n\n## Steps\n1. [ ] x\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no work split", r.stderr)

    def test_broken_work_split(self):
        # B lacks its "needs merged first" column, which would otherwise read as "needs nothing"
        r = self.run_on("# Plan: f\n\n## Work split\n| Part | Steps | Owns | Needs merged first |\n"
                        "|---|---|---|---|\n| A | 1 | `a/` | — |\n| B | 2 | `b/` |\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("needs 4 columns", r.stderr)


if __name__ == "__main__":
    unittest.main()
