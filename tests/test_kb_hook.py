"""Regression tests for the KB reminder hook (maintain-kb/scripts/kb_hook.py)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude/skills/maintain-kb/scripts/kb_hook.py"
AFTER, BEFORE = "2099-01-01T00:00:00Z", "2000-01-01T00:00:00Z"  # relative to the KB's change time


def user(text, ts=AFTER):
    return {"type": "user", "timestamp": ts, "message": {"content": [{"type": "text", "text": text}]}}


def edit(path, ts=AFTER):
    return {"type": "assistant", "timestamp": ts,
            "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": path}}]}}


class HookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "project"
        index = self.project / "docs/kb/INDEX.md"
        index.parent.mkdir(parents=True)
        index.write_text("# KB\n")
        os.utime(index, (1_000_000_000, 1_000_000_000))  # 2001: between BEFORE and AFTER
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        self.marker = self.transcripts / "kb-pending.json"

    def transcript(self, entries, name="t.jsonl"):
        path = self.transcripts / name
        path.write_text("".join(json.dumps(e) + "\n" for e in entries))
        return str(path)

    def run_hook(self, event, transcript, project_dir=None, **extra):
        data = {"hook_event_name": event, "transcript_path": transcript, "cwd": str(self.project), **extra}
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project_dir or self.project)}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(data),
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_precompact_silent_below_prompt_threshold(self):
        self.assertEqual(self.run_hook("PreCompact", self.transcript([user("a"), user("b")])), "")

    def test_precompact_speaks_at_prompt_threshold(self):
        out = self.run_hook("PreCompact", self.transcript([user("a"), user("b"), user("c")]))
        self.assertIn("Knowledge base", out)

    def test_app_written_entries_are_not_prompts(self):
        for text in ("<command-name>/x</command-name>", "<local-command-stdout>ok",
                     "<task-notification>done", "<bash-input>ls", "[Request interrupted by user]"):
            with self.subTest(text=text):  # three of a kind would reach the threshold if counted
                self.assertEqual(self.run_hook("PreCompact", self.transcript([user(text)] * 3)), "")

    def test_typed_prompts_count_but_meta_entries_do_not(self):
        typed = {"type": "user", "timestamp": AFTER, "message": {"content": "a typed prompt"}}
        self.assertIn("Knowledge base", self.run_hook("PreCompact", self.transcript([typed] * 3)))
        meta = [{**typed, "isMeta": True}] * 3 + [{**typed, "isCompactSummary": True}]
        self.assertEqual(self.run_hook("PreCompact", self.transcript(meta)), "")

    def test_changed_files_in_git_are_work(self):
        # Edits made through Bash or by subagents show no Edit in the transcript, only in git status.
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        old = self.project / "old.py"
        old.write_text("x = 1\n")
        os.utime(old, (900_000_000, 900_000_000))  # 1998: before the KB changed
        self.assertEqual(self.run_hook("PreCompact", self.transcript([])), "")  # untracked KB + old file
        (self.project / "app.py").write_text("x = 1\n")
        self.assertIn("Knowledge base", self.run_hook("PreCompact", self.transcript([])))

    def test_entries_before_kb_change_are_ignored(self):
        entries = [user(t, BEFORE) for t in "abc"] + [edit("/x/app.py", BEFORE)]
        self.assertEqual(self.run_hook("PreCompact", self.transcript(entries)), "")

    def test_code_edit_is_work_but_kb_edit_is_not(self):
        self.assertEqual(self.run_hook("PreCompact", self.transcript([edit("/p/docs/kb/status.md")])), "")
        self.assertIn("Knowledge base", self.run_hook("PreCompact", self.transcript([edit("/p/app.py")])))

    def test_silent_without_kb(self):
        (self.project / "docs/kb/INDEX.md").unlink()
        self.assertEqual(self.run_hook("PreCompact", self.transcript([edit("/p/app.py")])), "")

    def test_worktree_session_uses_the_worktree_kb(self):
        # The main folder's KB is older than the work below; the worktree's own KB was updated
        # after it, so there is nothing to record.
        worktree = self.project / ".claude/worktrees/wt"
        index = worktree / "docs/kb/INDEX.md"
        index.parent.mkdir(parents=True)
        index.write_text("# KB\n")
        os.utime(index, (4_102_444_900, 4_102_444_900))  # just after AFTER
        out = self.run_hook("PreCompact", self.transcript([edit("/p/app.py")]), cwd=str(worktree / "src"))
        self.assertEqual(out, "")

    def test_subfolder_cwd_finds_the_checkout_kb(self):
        out = self.run_hook("PreCompact", self.transcript([edit("/p/app.py")]),
                            project_dir=self.root / "elsewhere", cwd=str(self.project / "src/deep"))
        self.assertIn("Knowledge base", out)

    def test_cwd_outside_the_checkout_uses_the_project_dir(self):
        notes = self.root / "notes"
        notes.mkdir()
        out = self.run_hook("PreCompact", self.transcript([edit("/p/app.py")]), cwd=str(notes))
        self.assertIn("Knowledge base", out)

    def test_compact_start_asks_for_update(self):
        out = self.run_hook("SessionStart", self.transcript([edit("/p/app.py")]), source="compact")
        ctx = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(ctx["hookEventName"], "SessionStart")
        self.assertIn("maintain-kb Update", ctx["additionalContext"])

    def test_session_end_marker_becomes_offer_once(self):
        t = self.transcript([edit("/p/app.py")])
        self.assertEqual(self.run_hook("SessionEnd", t), "")
        self.assertEqual(json.loads(self.marker.read_text()), [t])
        new = self.transcript([], "new.jsonl")
        out = self.run_hook("SessionStart", new, source="startup")
        self.assertIn(t, json.loads(out)["hookSpecificOutput"]["additionalContext"])
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.run_hook("SessionStart", new, source="startup"), "")

    def test_session_end_without_work_leaves_no_marker(self):
        self.run_hook("SessionEnd", self.transcript([user("a")]))
        self.assertFalse(self.marker.exists())

    def test_marker_keeps_last_three_sessions(self):
        for i in range(5):
            self.run_hook("SessionEnd", self.transcript([edit("/p/app.py")], f"s{i}.jsonl"))
        self.assertEqual([Path(p).name for p in json.loads(self.marker.read_text())],
                         ["s2.jsonl", "s3.jsonl", "s4.jsonl"])

    def test_bad_or_stale_marker_is_silent_and_removed(self):
        new = self.transcript([], "new.jsonl")
        for content in ("not json", '{"a": 1}', '[1, "/missing/transcript.jsonl"]'):
            self.marker.write_text(content)
            self.assertEqual(self.run_hook("SessionStart", new, source="startup"), "")
            self.assertFalse(self.marker.exists())


if __name__ == "__main__":
    unittest.main()
