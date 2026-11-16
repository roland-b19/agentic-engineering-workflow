"""The workflow's live files and the copies that maintain-kb init installs must match."""
import json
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


if __name__ == "__main__":
    unittest.main()
