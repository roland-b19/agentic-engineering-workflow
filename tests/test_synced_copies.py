"""The workflow's live files and the copies that its skills install must match."""
import ast
import json
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".claude/skills/maintain-kb/assets"


class SyncedCopiesTest(unittest.TestCase):
    def test_hook_settings_match(self):
        live = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]
        installed = json.loads((ASSETS / "hook-settings.json").read_text())["hooks"]
        self.assertEqual(live, installed)

    def test_claude_md_kb_section_matches_snippet(self):
        claude_md = (ROOT / "CLAUDE.md").read_text()
        snippet = (ASSETS / "claude-md-snippet.md").read_text().strip()
        heading = snippet.splitlines()[0]
        section = claude_md[claude_md.index(heading):].split("\n## ")[0].strip()
        self.assertEqual(section, snippet)

    def test_ci_workflow_follows_the_setup_template(self):
        setup = (ROOT / ".claude/skills/merge-branch/references/setup-github.md").read_text()
        template = textwrap.dedent(setup.split("```yaml\n")[1].split("```")[0])
        live = iter((ROOT / ".github/workflows/checks.yml").read_text().splitlines())
        # The template's lines must appear in the live file, in order and at the same indentation.
        # Its stack-setup comment and check command are placeholders a project replaces.
        fixed = [line for line in template.splitlines()
                 if line.strip() and "Stack setup" not in line and "<the one check command>" not in line]
        missing = [line for line in fixed if line not in live]
        self.assertEqual(missing, [])

    def test_decision_parsing_matches_in_both_scripts(self):
        def constants(rel):
            lines = (ROOT / ".claude/skills" / rel).read_text().splitlines()
            return {name: line.split(" = ", 1)[1] for line in lines
                    for name in ("COMMENT", "DECISION", "DECISION_FILES") if line.startswith(name + " = ")}
        kb_check = constants("maintain-kb/scripts/kb_check.py")
        renumber = constants("merge-branch/scripts/renumber_decisions.py")
        self.assertEqual(len(kb_check), 3, f"kb_check.py defines only {sorted(kb_check)}")
        self.assertEqual(len(renumber), 3, f"renumber_decisions.py defines only {sorted(renumber)}")
        for name in ("COMMENT", "DECISION"):
            self.assertEqual(kb_check[name], renumber[name], name)
        kb_files = ["docs/kb/" + f for f in ast.literal_eval(kb_check["DECISION_FILES"])]
        self.assertEqual(kb_files, list(ast.literal_eval(renumber["DECISION_FILES"])))


if __name__ == "__main__":
    unittest.main()
