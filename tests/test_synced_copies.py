"""The workflow's live files and the copies that its skills install must match."""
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


if __name__ == "__main__":
    unittest.main()
