"""The workflow's live files and the copies that its skills install must match."""
import json
import re
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".claude/skills/maintain-kb/assets"
PLACEHOLDER = "<the one check command>"  # the part of an asset's command each project fills in


def hooks_of(settings, skill):
    """(event, matcher, hook) for every hook in the settings that runs one of this skill's scripts."""
    marker = f".claude/skills/{skill}/scripts/"
    return [(event, entry.get("matcher"), hook)
            for event, entries in settings.get("hooks", {}).items()
            for entry in entries for hook in entry["hooks"] if marker in hook.get("command", "")]


class SyncedCopiesTest(unittest.TestCase):
    def test_hook_settings_match(self):
        # Each skill ships its hooks as assets/hook-settings.json; the live settings must hold exactly those.
        live = json.loads((ROOT / ".claude/settings.json").read_text())
        for asset in sorted(ROOT.glob(".claude/skills/*/assets/hook-settings.json")):
            skill = asset.parents[1].name
            with self.subTest(skill=skill):
                shipped = hooks_of(json.loads(asset.read_text()), skill)
                installed = hooks_of(live, skill)
                self.assertEqual(len(installed), len(shipped))
                for (event, matcher, hook), (s_event, s_matcher, s_hook) in zip(installed, shipped):
                    pattern = re.escape(s_hook["command"]).replace(re.escape(PLACEHOLDER), ".+")
                    self.assertRegex(hook["command"], f"^{pattern}$")
                    self.assertEqual((event, matcher, {**hook, "command": ""}),
                                     (s_event, s_matcher, {**s_hook, "command": ""}))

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
                 if line.strip() and "Stack setup" not in line and PLACEHOLDER not in line]
        missing = [line for line in fixed if line not in live]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
