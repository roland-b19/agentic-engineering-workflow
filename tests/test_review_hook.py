"""Regression tests for the PR body hook (review-change/scripts/review_hook.py) and the body template."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_risk_tier import TierRepoCase

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude/skills/review-change/scripts/review_hook.py"
TEMPLATE = ROOT / ".claude/skills/merge-branch/assets/pr-body.md"
sys.path.insert(0, str(HOOK.parent))
sys.dont_write_bytecode = True
from review_hook import SECTIONS  # noqa: E402

ALONE = "must be just `gh pr create|edit"


def body(tier="Medium", drop=None, review_table="| Change | Proof | Confidence |\n|---|---|---|\n| a | test | High |"):
    parts = {
        "Summary": "Adds a thing.",
        "Testing": "| Command | Result |\n|---|---|\n| python3 scripts/check.py | 3 tests OK |",
        "Risk": f"Tier: {tier}\nMedium: src/main.py is in no list",
        "Review": review_table + "\n\nNo findings.",
        "How to revert": "`git revert -m 1 <merge commit>`",
    }
    return "\n\n".join(f"## {name}\n{text}" for name, text in parts.items() if name != drop) + "\n"


class HookCase:
    """Runs the hook with self.cwd as the session's folder and self.root as a scratch folder."""

    def body_file(self, text, name="body.md"):
        path = self.root / name
        path.write_text(text)
        return str(path)

    def run_hook(self, command, tool="Bash"):
        data = {"hook_event_name": "PreToolUse", "tool_name": tool, "cwd": str(self.cwd),
                "tool_input": {"command": command}}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(data), capture_output=True, text=True)

    def assert_refused(self, command, reason):
        r = self.run_hook(command)
        self.assertEqual(r.returncode, 2, f"not refused: {command}")
        self.assertIn(reason, r.stderr)

    def assert_passes(self, command):
        r = self.run_hook(command)
        self.assertEqual(r.returncode, 0, r.stderr)


class HookCommandTest(HookCase, unittest.TestCase):
    """Refusals decided by the command alone, before any tier is computed: no repo needed."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = self.cwd = Path(tmp.name)

    def test_create_without_a_body_file_or_with_fill_is_refused(self):
        self.assert_refused("gh pr create --title t", "has no --body-file")
        self.assert_refused("gh pr create --web", "has no --body-file")
        self.assert_refused("gh pr create --editor", "has no --body-file")
        for fill in ("--fill", "--fill-first", "--fill-verbose", "-f"):
            self.assert_refused(f"gh pr create {fill}", fill)
        self.assert_refused("gh pr new --fill", "--fill")  # gh's alias for create

    def test_an_inline_body_is_refused(self):
        for flags in ("--body x", "--body=x", "-b x", "-bx"):
            self.assert_refused(f"gh pr create {flags}", "passes the body inline")
        self.assert_refused("gh pr edit 12 --body 'x'", "passes the body inline")

    def test_body_files_the_hook_cant_read_are_refused(self):
        for path in ("-", "body.md"):
            self.assert_refused(f"gh pr create --body-file {path}", "can't read the body file")
        self.assert_refused(f"gh pr create -F {self.root}/missing.md", "can't be read")

    def test_only_a_lone_plain_gh_pr_command_is_read(self):
        for command in (
            'git commit -m "mention gh pr create"',
            "echo gh pr create",
            "env GH_PROMPT_DISABLED=1 gh pr create --fill",
            "git push && gh pr create -F /tmp/b.md",
            "gh pr create -F /tmp/b.md | cat",
            "true; gh pr create -F /tmp/b.md",
            "gh pr create -F /tmp/b.md\nrm -f stale.txt",
            "gh pr create --title t \\\n  -F /tmp/b.md",
            "gh pr create -F - <<'EOF'\n## Summary\nEOF",
            'gh pr create --body "$(cat body.md)"',
            'gh pr create -b "`cat body.md`"',
            "gh pr create --body $'## Summary\\nx'",
            "gh pr create -F $HOME/b.md",
            'gh pr create -F "$HOME/b.md"',
            "gh pr create -F ~/b.md",
            "gh pr create -F /tmp/*.md",
            "gh pr create -F /tmp/{a,b}.md",
            "gh pr create -F =b.md",
            "gh pr create -F /tmp/b.md # a comment",
            "gh pr create --body 'unclosed",
            "cd sub && gh pr create -F /tmp/b.md",  # a relative cd: the tier folder could differ (CDPATH)
            "cd /tmp; gh pr create -F /tmp/b.md",
            "cd /tmp && cd /var && gh pr create -F /tmp/b.md",
            "gh pr -R create",  # `-R` takes `create` as its value: no verb is left
        ):
            self.assert_refused(command, ALONE)

    def test_the_hook_reads_the_body_file_gh_reads(self):
        good = self.body_file(body())
        self.assert_refused(f"gh pr create -F {good} -dF /tmp/bad.md", "can't tell which flags `-dF`")
        self.assert_refused(f"gh pr create --title -xy -F {good}", "can't tell which flags `-xy`")
        self.assert_refused(f"gh pr create --body-file /tmp/bad.md --title -F{good}", "pass one --body-file, not 2")

    def test_quoting_doesnt_hide_the_command(self):
        self.assert_refused('"gh" pr create --fill', "--fill")
        self.assert_refused("gh pr cr''eate --fill", "--fill")
        for command in ("gh \\\npr create --fill", "g\\h pr create --fill", "gh pr $'create' --fill"):
            self.assert_refused(command, ALONE)

    def test_other_commands_pass(self):
        self.assert_passes("git status")
        self.assert_passes("gh pr view 12 --json body")
        self.assert_passes("gh pr list --label new")  # a plain `gh pr` with another verb
        self.assert_passes("gh pr -R owner/repo checkout new")
        self.assert_passes("gh pr edit 12 --title 'New title'")
        self.assertEqual(self.run_hook("echo gh pr create", tool="Edit").returncode, 0)

    def test_flags_before_the_verb_are_read(self):
        self.assert_refused("gh pr -R owner/repo create --fill", "--fill")
        self.assert_refused("gh pr --repo=owner/repo new --web", "has no --body-file")


class ReviewHookTest(HookCase, TierRepoCase):
    """A repo whose change is Medium (src/main.py is in no tier list)."""

    def setUp(self):
        super().setUp()
        self.cwd = self.main
        self.commit("src/main.py")

    def test_a_complete_body_passes_in_every_flag_form(self):
        path = self.body_file(body())
        for flags in (f"--body-file {path}", f"--body-file={path}", f"-F {path}", f"-F{path}", f"-F '{path}'",
                      f'--body-file "{path}"'):
            self.assert_passes(f"gh pr create --title t {flags}")
        self.assert_passes(f"gh pr create --title 'it''s; a | b $x' -F {path}")  # quoted text is plain

    def test_each_missing_or_empty_section_is_named(self):
        for name in SECTIONS:
            self.assert_refused(f"gh pr create -F {self.body_file(body(drop=name))}", f"no `## {name}` section")
        empty = body().replace("Adds a thing.", "  ")
        self.assert_refused(f"gh pr create -F {self.body_file(empty)}", "`## Summary` section is empty")

    def test_review_needs_the_proof_table(self):
        path = self.body_file(body(review_table="Reviewed, looks fine."))
        self.assert_refused(f"gh pr create -F {path}", "Proof and Confidence")

    def test_risk_needs_a_tier_at_least_the_computed_one(self):
        self.assert_refused(f"gh pr create -F {self.body_file(body(tier='Low'))}",
                            "says Tier: Low, but risk_tier.py computes Medium")
        no_tier = body().replace("Tier: Medium", "Medium risk")
        self.assert_refused(f"gh pr create -F {self.body_file(no_tier)}", "no `Tier: Low|Medium|High` line")
        self.assert_passes(f"gh pr create -F {self.body_file(body(tier='High'))}")  # a higher tier is fine

    def test_a_tier_script_failure_skips_the_tier_comparison(self):
        self.git(self.main, "remote", "set-head", "origin", "--delete")
        self.assert_passes(f"gh pr create -F {self.body_file(body(tier='Low'))}")

    def test_comments_fences_and_placeholders_dont_count_as_filled(self):
        commented = body().replace("Adds a thing.", "<!-- TODO -->")
        self.assert_refused(f"gh pr create -F {self.body_file(commented)}", "`## Summary` section is empty")
        fenced = body(tier="Low") + "\n```\n## Risk\nTier: High\n```\n"
        self.assert_refused(f"gh pr create -F {self.body_file(fenced)}", "computes Medium")
        unfilled = body().replace("| a | test | High |", "| <one part of the change> | test | High |")
        self.assert_refused(f"gh pr create -F {self.body_file(unfilled)}", "placeholder <one part of the change>")
        self.assert_passes(f"gh pr create -F {self.body_file(body() + 'Revert: `git revert -m 1 <merge commit>`')}")
        self.assert_passes(f"gh pr create -F {self.body_file(body() + '<details><summary>Logs</summary></details>')}")

    def test_the_tier_is_computed_where_the_command_runs(self):
        self.cwd = self.root  # the session's folder is not the repo; the command cds into it
        low = self.body_file(body(tier="Low"))
        self.assert_refused(f"cd {self.main} && gh pr create -F {low}", "computes Medium")
        self.assert_refused(f"cd '{self.main}' && gh pr create -F {low}", "computes Medium")

    def test_edit_is_checked_when_it_sets_a_body(self):
        self.assert_refused(f"gh pr edit 12 --body-file {self.body_file(body(drop='Risk'))}", "no `## Risk`")

    def test_the_template_has_every_section_and_passes_once_filled(self):
        text = TEMPLATE.read_text().replace("Tier: <Low|Medium|High>", "Tier: Medium")
        filled = re.sub(r"<[^>\n]*>", "x", text)
        self.assert_passes(f"gh pr create -F {self.body_file(filled)}")
        for name in SECTIONS:
            self.assertIn(f"## {name}\n", text)


if __name__ == "__main__":
    unittest.main()
