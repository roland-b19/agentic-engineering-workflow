"""Regression tests for the plan check script (plan-feature/scripts/check_plan.py)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / ".claude/skills/plan-feature/scripts/check_plan.py"
TEMPLATE = ROOT / ".claude/skills/plan-feature/assets/plan.md"
sys.path.insert(0, str(CHECK.parent))
sys.dont_write_bytecode = True
from check_plan import split_rows  # noqa: E402

SPLIT = """
## Work split
| Part | Steps | Owns (only this part changes) | Needs merged first |
|---|---|---|---|
{rows}
"""


def plan(steps="1. [ ] Add the exporter — files: `src/export.py` (create); tests: `tests/test_export.py`",
         status="Status: draft", extra=""):
    return f"""---
summary: Plan for export: CSV export.
last_verified: 2026-11-17
---

# Plan: export

## Goal
Users can export their data as CSV.

## Scope
- In: CSV export of one table.
- Out: Excel files.

## Done criteria
- [ ] `export --csv` writes a file — checked by `tests/test_export.py`

## Decisions
- D-001: CSV only.

## Steps
{steps}

## Cleanup and docs
- Update the CLI help page.
{extra}
## Approval
{status}
"""


class CheckPlanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.page = Path(self.tmp.name) / "export.md"

    def run_check(self, *pages):
        r = subprocess.run([sys.executable, str(CHECK), *map(str, pages)], capture_output=True, text=True)
        return r.returncode, r.stdout

    def check(self, text):
        self.page.write_text(text)
        return self.run_check(self.page)

    def assert_error(self, text, message):
        code, out = self.check(text)
        self.assertEqual(code, 1, out)
        self.assertIn(message, out)

    def test_complete_plan_passes(self):
        self.assertEqual(self.check(plan()), (0, "check_plan: 0 errors (1 plans)\n"))

    def test_missing_plan_file(self):
        code, out = self.run_check(self.page.with_name("nope.md"))
        self.assertEqual(code, 1)
        self.assertIn("not a plan page file", out)

    def test_template_fails(self):
        code, out = self.check(TEMPLATE.read_text())
        self.assertEqual(code, 1)
        self.assertIn("template placeholder <feature> left", out)

    def test_missing_section(self):
        self.assert_error(plan().replace("## Scope", "## Range"), "missing section '## Scope'")

    def test_empty_section(self):
        self.assert_error(plan().replace("- Update the CLI help page.", ""), "section '## Cleanup and docs' is empty")

    def test_unfinished_marker(self):
        self.assert_error(plan(extra="Which format? TBD\n"), "unfinished marker 'TBD' left")

    def test_markers_in_code_and_comments_pass(self):
        extra = "Run `grep TODO`.\n<!-- TBD <x> -->\n```\n## Steps\nTBD\n```\n"
        self.assertEqual(self.check(plan(extra=extra))[0], 0)

    def test_step_without_tests(self):
        self.assert_error(plan(steps="1. [ ] Add the exporter — files: `src/export.py` (create)"), "lacks tests:")

    def test_step_continued_on_indented_lines_passes(self):
        steps = "1. [ ] Add the exporter — files: `src/export.py` (create);\n   tests: `tests/test_export.py`"
        self.assertEqual(self.check(plan(steps=steps))[0], 0)

    def test_autolink_is_not_a_placeholder(self):
        self.assertEqual(self.check(plan(extra="Spec: <https://example.com/csv>\n"))[0], 0)

    def test_html_tags_are_not_placeholders(self):
        extra = '<details open>\n<summary>Notes</summary>\n<img src="x.png" alt="x"><br/>\n</details>\n'
        self.assertEqual(self.check(plan(extra=extra))[0], 0)
        self.assert_error(plan(extra="Owner: <a person on the team>\n"), "placeholder <a person on the team>")

    def test_no_steps(self):
        self.assert_error(plan(steps="Build it."), "no numbered steps")

    def test_done_criteria_need_checkboxes(self):
        self.assert_error(plan().replace("- [ ] `export", "- `export"), "done criteria are not")

    def test_bad_status(self):
        self.assert_error(plan(status="Status: approved"), "no valid 'Status:")

    def test_approved_and_done_status_pass(self):
        for status in ("Status: approved 2026-11-17", "Status: done 2026-11-18"):
            with self.subTest(status=status):
                self.assertEqual(self.check(plan(status=status))[0], 0)

    def test_valid_work_split_passes(self):
        rows = "| A | 1 | `src/api/` | — |\n| B | 2 | `src/ui/`, `tests/ui/` | A |"
        self.assertEqual(self.check(plan(extra=SPLIT.format(rows=rows)))[0], 0)

    def test_split_with_one_part(self):
        self.assert_error(plan(extra=SPLIT.format(rows="| A | 1 | `src/` | — |")), "fewer than two parts")

    def test_split_overlapping_files(self):
        rows = "| A | 1 | `src/api/` | — |\n| B | 2 | `src/api/routes.py` | A |"
        self.assert_error(plan(extra=SPLIT.format(rows=rows)), "parts A and B both own")

    def test_split_needs_later_part(self):
        rows = "| A | 1 | `src/api/` | B |\n| B | 2 | `src/ui/` | — |"
        self.assert_error(plan(extra=SPLIT.format(rows=rows)), "part A needs B, which is not listed above it")

    def test_split_part_listed_twice(self):
        rows = "| A | 1 | `src/api/` | — |\n| A | 2 | `src/ui/` | — |"
        self.assert_error(plan(extra=SPLIT.format(rows=rows)), "part A is listed twice")

    def test_split_part_owns_nothing(self):
        rows = "| A | 1 | src/api | — |\n| B | 2 | `src/ui/` | — |"
        self.assert_error(plan(extra=SPLIT.format(rows=rows)), "part A owns no files")

    def test_split_rows(self):
        body = SPLIT.format(rows="| A | 1–2 | `src/api/` | — |\n| B | 3 | `src/ui/`, `tests/ui/` | A, none |\n| C | 4 | `x/` |")
        self.assertEqual(split_rows(body), [("A", "1–2", ["src/api/"], []),
                                            ("B", "3", ["src/ui/", "tests/ui/"], ["A"]),
                                            ("C", "4", ["x/"], None)])


if __name__ == "__main__":
    unittest.main()
