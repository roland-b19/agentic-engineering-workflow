"""Regression tests for the KB search script (maintain-kb/scripts/kb_search.py)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SEARCH = Path(__file__).resolve().parents[1] / ".claude/skills/maintain-kb/scripts/kb_search.py"


def page(summary, body):
    return f"---\nsummary: {summary}\nlast_verified: 2026-11-17\n---\n\n# Title\n{body}"


class SearchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.kb = Path(self.tmp.name) / "kb"
        self.write("INDEX.md", "# KB\nPayments payments payments.\n")
        self.write("payments.md", page("How refunds and payouts work.",
                                       "Intro text.\n\n## Refunds\nA refund goes back to the card.\n\n"
                                       "## Payouts\nPayouts run nightly.\n"))
        self.write("auth.md", page("Login and sessions.", "## Sessions\nSessions expire after a day.\n"))

    def write(self, rel, text):
        path = self.kb / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def search(self, *args, kb=None, expect=0):
        r = subprocess.run([sys.executable, str(SEARCH), "--kb", str(kb or self.kb), *args],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, expect, r.stderr)
        return r.stdout.splitlines()

    def first(self, *args):
        return self.search(*args)[0].split(str(self.kb) + "/")[1]

    def test_points_to_the_matching_section_and_line(self):
        self.assertEqual(self.first("refund"), "payments.md:9  Refunds -- How refunds and payouts work.")
        self.assertEqual(self.search("refund")[1], "    10: A refund goes back to the card.")

    def test_plurals_match(self):
        self.assertTrue(self.first("payout").startswith("payments.md:12  Payouts"))
        self.assertTrue(self.first("refunds").startswith("payments.md:9  Refunds"))

    def test_plurals_of_words_ending_in_e(self):
        self.write("cases.md", page("Edge handling.", "## Case\nOne case.\n"))
        self.assertTrue(self.first("cases").startswith("cases.md:7  Case"))

    def test_heading_outranks_body_mention(self):
        self.write("cards.md", page("Card data.", "## Storage\nWe never store session data for cards.\n"))
        self.assertTrue(self.first("sessions").startswith("auth.md:7  Sessions"))

    def test_summary_shown_once_per_page(self):
        out = self.search("payouts refund")
        headings = [line for line in out if not line.startswith("    ")]
        self.assertEqual(sum("-- How refunds" in line for line in headings), 1, out)

    def test_index_is_skipped(self):
        self.assertNotIn("INDEX.md", "\n".join(self.search("payments")))

    def test_history_only_with_flag(self):
        self.write("log/2026-11.md", "# Log\n## 2026-11-17 Migration\nMoved ledgers.\n")
        self.write("archive/decisions.md", "# Archive\n## D-001: Ledgers in CSV\nOld.\n")
        self.assertIn("nothing matches 'ledgers'", self.search("ledgers")[0])
        out = "\n".join(self.search("--history", "ledgers"))
        self.assertIn("log/2026-11.md:2", out)
        self.assertIn("archive/decisions.md:2", out)

    def test_ids_and_file_names_match_whole_or_in_parts(self):
        self.write("decisions.md", page("Decisions.", "## D-041: Use kb_check.py\nText.\n"))
        self.assertTrue(self.first("D-041").startswith("decisions.md:7  D-041"))
        self.assertTrue(self.first("kb_check").startswith("decisions.md:7"))

    def test_comments_and_fences_make_no_sections(self):
        self.write("auth.md", page("Login.", "<!--\n## D-001: example\n-->\n```\n## not a heading\n```\n"
                                   "## Tokens\nRotate example tokens.\n"))
        out = self.search("example")
        self.assertEqual(len(out), 2, out)  # the commented example matches nothing
        self.assertTrue(out[0].endswith("auth.md:13  Tokens -- Login."), out)
        self.assertEqual(self.first("heading"), "auth.md:6  Title -- Login.")  # fenced, so not a section

    def test_top_limits_results(self):
        self.assertEqual(len([ln for ln in self.search("--top", "1", "sessions payouts") if not ln.startswith(" ")]), 1)

    def test_stop_words_only(self):
        self.assertIn("nothing matches", self.search("the and of")[0])

    def test_missing_folder(self):
        self.assertIn("no knowledge base folder", self.search("x", kb=self.kb / "nope", expect=1)[0])


if __name__ == "__main__":
    unittest.main()
