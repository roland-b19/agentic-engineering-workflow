"""Regression tests for merge-branch's guard hook (merge-branch/scripts/guard_hook.py)."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from test_overlap import RepoCase

HOOK = Path(__file__).resolve().parents[1] / ".claude/skills/merge-branch/scripts/guard_hook.py"
START = "mcp__ccd_session__start_session"
BRIEF = Path(__file__).resolve().parents[1] / ".claude/skills/plan-feature/assets/brief.md"


class GuardHookCase(RepoCase):
    def setUp(self):
        super().setUp()
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        self.wt = self.worktree("feat")

    def hook(self, event, tool, tool_input, cwd, tool_use_id="t1", session="s1"):
        data = {"hook_event_name": event, "tool_name": tool, "tool_input": tool_input, "cwd": str(cwd),
                "tool_use_id": tool_use_id, "session_id": session,
                "transcript_path": str(self.transcripts / f"{session}.jsonl")}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(data), capture_output=True, text=True)

    def edit(self, path, cwd, tool="Edit", event="PreToolUse"):
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        return self.hook(event, tool, {key: str(path)}, cwd)


class MainFolderEditTest(GuardHookCase):
    def test_edit_in_the_main_folder_is_blocked(self):
        for tool, name in (("Edit", "a.txt"), ("Write", "new/dir/new.py"), ("NotebookEdit", "n.ipynb")):
            with self.subTest(tool):
                r = self.edit(self.main / name, self.main, tool)
                self.assertEqual(r.returncode, 2)
                self.assertIn("Call EnterWorktree now", r.stderr)

    def test_relative_path_is_resolved_against_the_session_folder(self):
        self.assertEqual(self.edit("a.txt", self.main).returncode, 2)
        self.assertEqual(self.edit("a.txt", self.wt).returncode, 0)

    def test_edit_in_a_worktree_is_allowed(self):
        r = self.edit(self.wt / "a.txt", self.wt)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_worktree_session_writing_into_the_main_folder_is_sent_to_its_own_path(self):
        r = self.edit(self.main / "a.txt", self.wt)
        self.assertEqual(r.returncode, 2)
        self.assertIn(f"Write to the same file in your worktree instead: {self.wt / 'a.txt'}", r.stderr)

    def test_ignored_files_and_files_outside_the_repo_are_allowed(self):
        outside = self.root / "scratch"
        outside.mkdir()
        for path in (self.main / "debug.log", outside / "notes.md", self.root / "missing/dir/x.md"):
            with self.subTest(path=path):
                self.assertEqual(self.edit(path, self.main).returncode, 0)

    def test_escape_hatch_allows_main_folder_writes(self):
        self.git(self.main, "config", "claude.mainFolderWrites", "true")
        self.assertEqual(self.edit(self.main / "a.txt", self.main).returncode, 0)


class BashTest(GuardHookCase):
    def bash(self, cwd, change=None, tool_use_id="b1"):
        before = self.hook("PreToolUse", "Bash", {"command": "..."}, cwd, tool_use_id)
        self.assertEqual(before.returncode, 0, before.stderr)
        if change:
            change()
        return self.hook("PostToolUse", "Bash", {"command": "..."}, cwd, tool_use_id)

    def test_command_that_leaves_the_main_folder_alone_passes(self):
        self.write(self.main, "b.txt", "the user's own uncommitted edit\n")
        r = self.bash(self.main, lambda: self.write(self.wt, "a.txt", "worktree work\n"))
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_new_and_changed_files_in_the_main_folder_are_reported(self):
        self.write(self.main, "b.txt", "already dirty\n")

        def change():
            self.write(self.main, "a.txt", "sed -i\n")
            self.write(self.main, "b.txt", "changed again\n")
            self.write(self.main, "new.txt", "heredoc\n")
        for cwd, where in ((self.main, "call EnterWorktree first"), (self.wt, f"under your worktree {self.wt}")):
            with self.subTest(cwd=cwd):
                self.git(self.main, "checkout", "--", "a.txt", "b.txt")
                (self.main / "new.txt").unlink(missing_ok=True)
                self.write(self.main, "b.txt", "already dirty\n")
                r = self.bash(cwd, change)
                self.assertEqual(r.returncode, 2)
                self.assertIn("touched the main folder", r.stderr)
                self.assertIn("a.txt, b.txt, new.txt", r.stderr)
                self.assertIn(where, r.stderr)

    def test_fast_forward_of_a_clean_main_folder_passes(self):
        # merge-branch's "Update local main" moves the main folder by a fast-forward only.
        self.write(self.wt, "a.txt", "merged work\n")
        self.git(self.wt, "-c", "user.email=t@e.com", "-c", "user.name=T", "commit", "-qam", "work")
        r = self.bash(self.wt, lambda: self.git(self.main, "merge", "-q", "--ff-only", "feat"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_discarded_changes_are_reported(self):
        self.write(self.main, "b.txt", "the user's uncommitted work\n")
        r = self.bash(self.wt, lambda: self.git(self.main, "checkout", "--", "b.txt"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("discarded or committed: b.txt", r.stderr)

    def test_untracked_folders_count_by_their_status_only(self):
        # A nested repo (here, a worktree that isn't ignored) shows as one untracked folder entry.
        self.write(self.main, ".gitignore", "*.log\n")
        r = self.bash(self.wt, lambda: self.write(self.wt, "c.txt", "new file in the worktree\n"))
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_failed_command_is_checked_too(self):
        self.assertEqual(self.hook("PreToolUse", "Bash", {"command": "..."}, self.main, "f1").returncode, 0)
        self.write(self.main, "a.txt", "written before the command failed\n")
        r = self.hook("PostToolUseFailure", "Bash", {"command": "..."}, self.main, "f1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("a.txt", r.stderr)

    def test_escape_hatch_and_unknown_command_pass(self):
        self.assertEqual(self.hook("PostToolUse", "Bash", {}, self.main, "never-seen").returncode, 0)
        self.git(self.main, "config", "claude.mainFolderWrites", "true")
        r = self.bash(self.main, lambda: self.write(self.main, "a.txt", "allowed\n"))
        self.assertEqual(r.returncode, 0)


class HeadsUpTest(GuardHookCase):
    def heads_up(self, path, session="s1"):
        r = self.hook("PostToolUse", "Edit", {"file_path": str(path)}, self.wt, session=session)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout else ""

    def test_first_edit_of_a_file_another_worktree_changes(self):
        other = self.worktree("other")
        self.write(other, "a.txt", "theirs\n")
        message = self.heads_up(self.wt / "a.txt")
        self.assertIn(f"a.txt is also changed by other in {other}", message)
        self.assertIn("keep to the files your brief owns", message)
        self.assertEqual(self.heads_up(self.wt / "a.txt"), "")  # once per file and session
        self.assertNotEqual(self.heads_up(self.wt / "a.txt", session="s2"), "")

    def test_file_changed_on_the_target(self):
        self.land_on_main("b.txt", "merged\n")
        self.assertIn("b.txt is also changed on origin/main since this branch started",
                      self.heads_up(self.wt / "b.txt"))

    def test_silent_without_overlap_and_for_routine_kb_files(self):
        other = self.worktree("other")
        self.write(other, "docs/kb/status.md", "theirs\n")
        self.assertEqual(self.heads_up(self.wt / "docs/kb/status.md"), "")
        self.assertEqual(self.heads_up(self.wt / "b.txt"), "")


class BriefTest(GuardHookCase):
    def start(self, **tool_input):
        return self.hook("PreToolUse", START, tool_input, self.wt)

    def test_brief_needs_an_owns_line(self):
        r = self.start(prompt="Build the thing.", initiation="user_asked")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Add an `Owns:` line", r.stderr)
        self.assertEqual(self.start(prompt="Build it.\nOwns:\nThen test it.").returncode, 2)
        for prompt in ("Build it.\nOwns: src/thing/", "Build it.\n**Owns:** src/thing/", "- owns: src/"):
            with self.subTest(prompt):
                self.assertEqual(self.start(prompt=prompt).returncode, 0)

    def test_shared_folder_only_for_read_only_sessions(self):
        r = self.start(prompt="Owns: src/thing/", use_worktree=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Only a read-only session may share it", r.stderr)
        self.assertEqual(self.start(prompt="Owns: nothing (read-only)", use_worktree=False).returncode, 0)
        self.assertEqual(self.start(prompt="Owns: src/ (not read-only)", use_worktree=False).returncode, 2)
        self.assertEqual(self.start(prompt="Owns: src/", use_worktree=True).returncode, 0)
        self.assertEqual(self.start(prompt="Owns: src/", use_worktree=False, cwd="/elsewhere").returncode, 0)

    def test_plan_feature_brief_template_passes(self):
        # A part's brief is the template with its placeholders filled; the hook must let it start.
        prompt = re.sub(r"<[^<>\n]+>", "x", BRIEF.read_text(encoding="utf-8"))
        prompt = prompt.replace("Owns: x", "Owns: `src/api/`", 1)
        self.assertTrue(prompt.startswith("Owns: `src/api/`, and this part's own entry"))
        self.assertEqual(self.start(prompt=prompt, use_worktree=True, initiation="user_asked").returncode, 0)

    def test_offer_cards_and_proposals_pass(self):
        self.assertEqual(self.start(title="Do X", initiation="offer").returncode, 0)
        self.assertEqual(self.start(proposal_id="task_1").returncode, 0)


class RobustnessTest(GuardHookCase):
    def test_bad_input_and_other_tools_stay_out_of_the_way(self):
        r = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(self.hook("PreToolUse", "Read", {"file_path": str(self.main / "a.txt")}, self.main)
                         .returncode, 0)
        self.assertEqual(self.hook("PreToolUse", "Edit", {}, self.main).returncode, 0)

    def test_no_transcript_path_keeps_state_out_of_the_repo(self):
        data = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "..."},
                "cwd": str(self.main), "tool_use_id": "t1"}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(data), capture_output=True, text=True,
                           cwd=self.main)
        self.assertEqual(r.returncode, 0)
        self.assertFalse((self.main / "parallel-guard").exists())


if __name__ == "__main__":
    unittest.main()
