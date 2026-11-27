"""Every subagent and session runs on a model and effort from CLAUDE.md's Model and effort table (D-077)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = "Model and effort"


def frontmatter(path):
    """{key: value} from the `---` block at the top of a markdown file."""
    block = path.read_text().split("---\n")[1]
    return dict(line.split(": ", 1) for line in block.splitlines() if re.match(r"^\w+: ", line))


class ModelAndEffortTest(unittest.TestCase):
    def test_the_section_is_in_claude_md_and_shipped(self):
        self.assertIn(f"\n## {HEADING}\n", (ROOT / "CLAUDE.md").read_text())
        manifest = json.loads((ROOT / "setup/manifest.json").read_text())
        self.assertIn(HEADING, manifest["claude_md_sections"])

    def test_every_agent_pins_its_model_and_effort(self):
        agents = sorted((ROOT / ".claude/agents").glob("*.md"))
        self.assertTrue(agents)
        for agent in agents:
            with self.subTest(agent=agent.name):
                fields = frontmatter(agent)
                self.assertIn(fields.get("model"), {"haiku", "sonnet", "opus"})
                self.assertIn(fields.get("effort"), {"low", "medium", "high"})


if __name__ == "__main__":
    unittest.main()
