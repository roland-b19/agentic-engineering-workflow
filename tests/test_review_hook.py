"""Regression tests for the PR body hook (review-change/scripts/review_hook.py) and the body template."""
import json
import re
import shlex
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

    def test_create_without_a_body_or_with_fill_is_refused(self):
        self.assert_refused("gh pr create --title t", "has no body")
        self.assert_refused("gh pr create --web", "has no body")
        self.assert_refused("gh pr create --editor", "has no body")
        for fill in ("--fill", "--fill-first", "--fill-verbose", "-f"):
            self.assert_refused(f"gh pr create {fill}", fill)
        self.assert_refused("gh pr new --fill", "--fill")  # gh's alias for create
        self.assert_refused("env GH_PROMPT_DISABLED=1 gh pr create --fill", "--fill")

    def test_a_body_built_by_the_shell_is_refused(self):
        self.assert_refused('gh pr create --body "$(cat body.md)"', "built by the shell")
        self.assert_refused("gh pr create --body $(cat body.md)", "built by the shell")
        self.assert_refused('gh pr create -b "`cat body.md`"', "built by the shell")
        self.assert_refused('gh pr create --body "## Risk\nTier: High$EXTRA"', "built by the shell")

    def test_body_files_the_hook_cant_read_are_refused(self):
        for path in ("-", "body.md", "$HOME/body.md", '"$(pwd)/body.md"'):
            self.assert_refused(f"gh pr create --body-file {path}", "can't read the body file")
        self.assert_refused(f"gh pr create -F {self.root}/missing.md", "can't be read")

    def test_other_commands_pass(self):
        self.assert_passes("git status")
        self.assert_passes("gh pr view 12 --json body")
        self.assert_passes("gh pr edit 12 --title 'New title'")
        self.assertEqual(self.run_hook("gh pr create", tool="Edit").returncode, 0)

    def test_heredoc_text_is_not_read_as_commands(self):
        self.assert_passes("git commit -F - <<'EOF'\nDon't let gh pr create --fill run\nEOF\ngit push")
        self.assert_passes("cat > notes.md <<-EOF\n\tgh pr new --web\n\tEOF")

    def test_here_strings_quoted_heredoc_marks_and_comments_hide_no_command(self):
        self.assert_refused("true <<<EOF\ngh pr create --fill", "--fill")
        self.assert_refused('git commit -m "use <<EOF"\ngh pr create --fill', "--fill")
        self.assert_refused("echo hi # don't use <<EOF\ngh pr create --fill", "--fill")
        self.assert_refused("cat <<A <<-B\nx\nA\n\tB\ngh pr create --fill", "--fill")
        self.assert_refused("echo $((x<<y))\ngh pr create --fill", "--fill")
        self.assert_passes("git commit -F - <<\\EOF\nit's gh pr create --fill\n  EOF\nEOF\ngit push")

    def test_flags_before_the_verb_are_read(self):
        self.assert_refused("gh pr -R owner/repo create --fill", "--fill")
        self.assert_refused("gh pr --repo=owner/repo new --web", "has no body")

    def test_an_unsplittable_command_is_refused(self):
        self.assert_refused("gh pr create --body 'unclosed", "can't be split")
        self.assert_refused("gh pr create --body $'unclosed\\'", "can't")  # read as `$` then a quote

    def test_ansi_c_strings_are_decoded(self):
        self.assert_refused("echo $'it\\'s'; gh pr create --fill", "--fill")
        self.assert_refused("gh pr $'create' --fill", "--fill")
        self.assert_refused("gh pr create --body $'## Summary\\nx'", "no `## Testing` section")
        for nul in ("\\0", "\\x00"):  # the shell ends the string at a NUL
            self.assert_refused(f"gh pr create --body $'## Summary\\nx{nul}\\n## Testing\\nx'", "no `## Testing` section")

    def test_ansi_c_escapes_the_shells_read_differently_are_refused(self):
        for escape in ("\\cJ", "\\u000a", "\\U0000000a", "\\x", "\\q"):  # zsh reads `\cJ` as `cJ`, bash as a new line
            self.assert_refused(f"gh pr create --body $'## Summary\\nx{escape}## Testing\\nx'", "built by the shell")
        self.assert_refused("echo $'\\q it\\'s'; gh pr create --fill", "--fill")  # still split as one word


class ReviewHookTest(HookCase, TierRepoCase):
    """A repo whose change is Medium (src/main.py is in no tier list)."""

    def setUp(self):
        super().setUp()
        self.cwd = self.main
        self.commit("src/main.py")

    def test_a_complete_body_passes_in_every_flag_form(self):
        path = self.body_file(body())
        for flags in (f"--body-file {path}", f"--body-file={path}", f"-F {path}", f"-F{path}"):
            self.assert_passes(f"gh pr create --title t {flags}")
        text = body().replace("`git revert -m 1 <merge commit>`", "Revert the merge commit.")
        for flags in ("--body {}", "--body={}", "-b {}"):
            self.assert_passes("gh pr create " + flags.format(shlex.quote(text)))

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

    def test_an_ansi_c_body_is_read_as_the_shell_passes_it(self):
        plain = body().replace("`git revert -m 1 <merge commit>`", "git revert -m 1 abc1234")  # no backticks
        text = plain.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
        self.assert_passes(f"gh pr create --body $'{text}'")
        self.assert_passes(f"gh pr create -F {self.body_file(body() + '<details><summary>Logs</summary></details>')}")

    def test_the_tier_is_computed_where_the_command_runs(self):
        self.cwd = self.root  # the session's folder is not the repo; the command cds into it
        low = self.body_file(body(tier="Low"))
        self.assert_refused(f"cd {self.main} && gh pr create -F {low}", "computes Medium")
        self.assert_refused(f"cd main\ngh pr create -F {low}", "computes Medium")

    def test_a_new_line_ends_the_command_but_a_continued_line_doesnt(self):
        self.assert_passes(f"gh pr create -F {self.body_file(body())}\nrm -f stale.txt")
        self.assert_passes(f"gh pr create --title t \\\n  --body-file {self.body_file(body())}")

    def test_edit_is_checked_when_it_sets_a_body(self):
        self.assert_refused(f"gh pr edit 12 --body-file {self.body_file(body(drop='Risk'))}", "no `## Risk`")

    def test_commands_after_cd_or_on_another_line_are_checked(self):
        self.assert_refused("cd sub && gh pr create --fill", "--fill")
        self.assert_refused("git push -u origin feature\ngh pr create --title t", "has no body")
        self.assert_refused(f"true; gh pr create -F {self.body_file(body(tier='Low'))} | cat", "computes Medium")

    def test_the_template_has_every_section_and_passes_once_filled(self):
        text = TEMPLATE.read_text().replace("Tier: <Low|Medium|High>", "Tier: Medium")
        filled = re.sub(r"<[^>\n]*>", "x", text)
        self.assert_passes(f"gh pr create -F {self.body_file(filled)}")
        for name in SECTIONS:
            self.assertIn(f"## {name}\n", text)


if __name__ == "__main__":
    unittest.main()
