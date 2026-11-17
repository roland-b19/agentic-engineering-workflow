"""Regression tests for the KB check script (maintain-kb/scripts/kb_check.py)."""
import datetime as dt
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / ".claude/skills/maintain-kb/scripts/kb_check.py"
TODAY = dt.date.today().isoformat()


def page(body="Text.\n", verified=TODAY, extra=""):
    return f"---\nsummary: A page.\nlast_verified: {verified}\n{extra}---\n\n# Page\n{body}"


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.kb = self.root / "docs/kb"
        self.write("INDEX.md", "# KB\n- [status](status.md)\n")
        self.write("status.md", page())

    def write(self, rel, text):
        path = self.kb / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def check(self):
        r = subprocess.run([sys.executable, str(CHECK), str(self.kb)], capture_output=True, text=True)
        return r.returncode, r.stdout

    def assert_finding(self, level, text):
        code, out = self.check()
        self.assertIn(text, out)
        self.assertTrue(any(line.startswith(level) and text in line for line in out.splitlines()), out)
        self.assertEqual(code, 1 if level == "ERROR" else 0, out)

    def test_clean_kb_passes(self):
        self.assertEqual(self.check(), (0, "kb_check: 0 errors, 0 warnings (2 files)\n"))

    def test_missing_index(self):
        (self.kb / "INDEX.md").unlink()
        self.assert_finding("ERROR", "INDEX.md: missing")

    def test_broken_link(self):
        self.write("status.md", page("See [x](nope.md).\n"))
        self.assert_finding("ERROR", "broken link -> nope.md")

    def test_anchor_and_web_links_are_not_broken(self):
        self.write("status.md", page("See [a](#x) and [b](https://example.com/nope.md).\n"))
        self.assertEqual(self.check()[0], 0)

    def test_links_in_code_are_ignored(self):
        self.write("status.md", page("`[x](nope.md)`\n```\n[y](gone.md)\n```\n"))
        self.assertEqual(self.check()[0], 0)

    def test_unreachable_page(self):
        self.write("orphan.md", page())
        self.assert_finding("ERROR", "orphan.md: not reachable from INDEX.md")

    def test_page_reached_through_another_page_is_reachable(self):
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [a](a.md)\n")
        self.write("a.md", page("See [b](b.md).\n"))
        self.write("b.md", page())
        self.assertEqual(self.check()[0], 0)

    def test_missing_frontmatter(self):
        self.write("status.md", "# Status\n")
        self.assert_finding("ERROR", "frontmatter missing 'summary'")

    def test_bad_date(self):
        self.write("status.md", page(verified="16/11/2026"))
        self.assert_finding("ERROR", "is not YYYY-MM-DD")

    def test_page_over_cap(self):
        self.write("status.md", page("line\n" * 250))
        self.assert_finding("ERROR", "lines > 250")

    def test_index_over_cap(self):
        self.write("INDEX.md", "# KB\n- [status](status.md)\n" + "line\n" * 60)
        self.assert_finding("ERROR", "INDEX.md: 62 lines > 60")

    def test_stale_page(self):
        self.write("status.md", page(verified=(dt.date.today() - dt.timedelta(days=61)).isoformat()))
        self.assert_finding("WARN", "last verified 61 days ago")

    def test_history_folders_are_exempt(self):
        self.write("log/2000-01.md", "## Summary\n- old\n")
        self.write("archive/status.md", "no frontmatter\n")
        self.assertEqual(self.check()[0], 0)

    def test_plan_pages_get_the_plan_checks(self):
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [plan](plans/export.md)\n")
        self.write("plans/export.md", page("## Goal\nExport data.\n"))
        self.assert_finding("ERROR", "plans/export.md: missing section '## Scope'")

    def test_plan_pages_without_plan_feature(self):
        alone = self.root / ".claude/skills/maintain-kb/scripts/kb_check.py"  # a copy with no plan-feature beside it
        alone.parent.mkdir(parents=True)
        alone.write_text(CHECK.read_text())
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [plan](plans/export.md)\n")
        self.write("plans/export.md", page())
        r = subprocess.run([sys.executable, str(alone), str(self.kb)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("plans/export.md: plan pages need the plan-feature skill", r.stdout)

    def test_past_log_month_needs_summary(self):
        self.write("log/2000-01.md", "## 2000-01-01 — Entry\n")
        self.assert_finding("WARN", "log/2000-01.md: past month has no '## Summary'")

    def test_uncommitted_covered_code_is_not_flagged(self):
        # Work in progress is the normal state; the check flags covered code once it is committed.
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.write("status.md", page(extra="covers: src/**\n"))
        (self.root / "src").mkdir()
        (self.root / "src/app.py").write_text("x = 1\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("WARN", out)

    def test_long_bullet_in_the_newest_log_entry(self):
        long = "- " + "x" * 199
        self.write(f"log/{TODAY[:7]}.md", f"# Log\n\n## Old\n{long}\n\n## New\n- short\n  {long}\n")
        self.assert_finding("WARN", f"log/{TODAY[:7]}.md: 1 bullet(s) in the newest entry over 200 characters")

    def test_long_bullets_in_older_log_entries_are_not_flagged(self):
        long = "- " + "x" * 199
        self.write(f"log/{TODAY[:7]}.md", f"# Log\n\n## Old\n{long}\n\n## New\n- {'y' * 198}\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("WARN", out)

    def test_covered_code_committed_after_last_verified(self):
        verified = (dt.date.today() - dt.timedelta(days=10)).isoformat()
        self.write("status.md", page(verified=verified, extra="covers: src/**\n"))
        (self.root / "src").mkdir()
        (self.root / "src/app.py").write_text("x = 1\n")
        for args in (["init", "-q"], ["add", "src"],
                     ["-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "src"]):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        self.assert_finding("WARN", f"status.md: covered code committed on {TODAY}, after last_verified {verified}")

    def decisions(self, body):
        self.write("decisions/general.md", page(body))
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [decisions](decisions/general.md)\n")

    def test_decision_number_used_twice(self):
        self.decisions("## D-001: A (2026-01-01)\n## D-002: B (2026-01-01)\n")
        self.write("archive/decisions.md", "## D-001: Old A (2025-01-01)\n")
        self.assert_finding("ERROR", "decision D-001 also in")

    def test_decision_number_used_twice_across_area_pages(self):
        self.decisions("## D-001: A (2026-01-01)\n")
        self.write("decisions/other.md", page("## D-001: B (2026-01-01)\n"))
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [g](decisions/general.md)\n- [o](decisions/other.md)\n")
        self.assert_finding("ERROR", "decision D-001 also in")

    def test_decision_headings_outside_decision_pages_are_not_counted(self):
        self.decisions("## D-001: A (2026-01-01)\n")
        self.write("plans_notes.md", page("## D-001: quoted (2026-01-01)\n"))
        self.write("INDEX.md", "# KB\n- [status](status.md)\n- [g](decisions/general.md)\n- [n](plans_notes.md)\n")
        self.assertEqual(self.check()[0], 0)

    def test_decision_format_example_in_comment_is_ignored(self):
        self.decisions("<!--\n## D-001: <decision>\n-->\n## D-001: A (2026-01-01)\n")
        self.assertEqual(self.check()[0], 0)

    def test_template_placeholder_left(self):
        self.write("status.md", page("Owner: <name of the owner>.\n"))
        self.assert_finding("ERROR", "status.md: template placeholder <name of the owner> left (fill it in, or put literal text in backticks)")

    def test_code_html_autolinks_and_history_are_not_placeholders(self):
        self.write("status.md", page("`<cmd>`, <https://example.com>, <me@example.com>, <!-- <y> -->\n"
                                       "<a href=/docs>docs</a> <img src=x.png>\n"
                                       '<details open>\n<summary>Notes</summary>\n<img src="x.png" alt="x"><br/>\n</details>\n'
                                       "```\n<x>\n```\n"))
        self.write(f"log/{TODAY[:7]}.md", "# Log\n\n## Entry\n- <old note>\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_conflict_markers(self):
        self.write("status.md", page("<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n"))
        self.assert_finding("ERROR", "status.md: merge conflict markers left in the page")

    def test_heading_underline_is_not_a_conflict(self):
        self.write("status.md", page("Title\n=======\n"))
        self.assertEqual(self.check()[0], 0)


if __name__ == "__main__":
    unittest.main()
