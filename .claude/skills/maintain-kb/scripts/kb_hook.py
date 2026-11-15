#!/usr/bin/env python3
"""Knowledge-base reminder hook. One script for four hook events (stdin: hook JSON).

PreCompact      -> stdout becomes extra compaction instructions: keep KB-worthy facts in the summary.
SessionStart    -> source "compact": if work since the last KB edit isn't recorded, tell Claude to run Update.
                   other sources: if an earlier session ended with unrecorded work, tell Claude to offer Update.
SessionEnd      -> if this session has unrecorded work, leave a marker for the next session.

Silent (no output, no tokens) when there is nothing to record. Never fails the session.
"""
import json
import os
import re
import sys

KB = "docs/kb/"
EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
WRITE_TO_KB = re.compile(r"(>>?|\btee\b|\bsed -i\b[^|;&]*|\bmv\b[^|;&]*|\bcp\b[^|;&]*)\s*\S*" + re.escape(KB))
PROMPTS_THRESHOLD = 3  # user prompts after the last KB edit that count as unrecorded work


def touches_kb(name, inp):
    if name in EDIT_TOOLS:
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        return KB in path, True
    if name == "Bash":
        cmd = inp.get("command", "")
        # a write whose target is in the KB: "> docs/kb/x", "tee docs/kb/x", "sed -i ... docs/kb/x"
        return bool(WRITE_TO_KB.search(cmd)), False
    return False, False


def unrecorded(transcript):
    """Return (edits, prompts) made after the last KB edit in the transcript."""
    edits = prompts = 0
    try:
        f = open(transcript, encoding="utf-8")
    except OSError:
        return 0, 0
    with f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            msg = d.get("message") or {}
            content = msg.get("content")
            if d.get("type") == "user" and not d.get("isMeta") and not d.get("isCompactSummary"):
                if isinstance(content, str) or (
                    isinstance(content, list)
                    and any(isinstance(c, dict) and c.get("type") == "text" for c in content)
                ):
                    prompts += 1
            elif d.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    kb, is_edit = touches_kb(c.get("name", ""), c.get("input") or {})
                    if kb:
                        edits = prompts = 0
                    elif is_edit:
                        edits += 1
    return edits, prompts


def has_work(transcript):
    edits, prompts = unrecorded(transcript)
    return edits > 0 or prompts >= PROMPTS_THRESHOLD


def kb_exists(cwd):
    return os.path.isfile(os.path.join(cwd, KB, "INDEX.md"))


def say_context(text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    event = data.get("hook_event_name")
    transcript = data.get("transcript_path") or ""
    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if not kb_exists(cwd):
        return
    marker = os.path.join(os.path.dirname(transcript), "kb-pending.json") if transcript else ""

    if event == "PreCompact":
        print("Knowledge base: keep in the summary every decision (with its reason and rejected "
              "alternatives), user correction or preference, domain or product fact, and open "
              "question not yet written to docs/kb.")

    elif event == "SessionStart" and data.get("source") == "compact":
        if has_work(transcript):
            say_context(
                "Context was just compacted. Before continuing, run the maintain-kb Update for the "
                "work since the last KB update, using the summary. For details the summary lost, "
                f"search the full pre-compaction transcript: {transcript}"
            )

    elif event == "SessionStart":
        if not marker or not os.path.isfile(marker):
            return
        try:
            with open(marker, encoding="utf-8") as f:
                pending = [p for p in json.load(f) if os.path.isfile(p)]
            os.remove(marker)
        except (OSError, ValueError):
            return
        if pending:
            say_context(
                "An earlier session ended without updating the knowledge base. In your first reply, "
                "tell the user and offer to run the maintain-kb Update from its transcript: "
                + ", ".join(pending)
            )

    elif event == "SessionEnd":
        if not marker or not has_work(transcript):
            return
        try:
            with open(marker, encoding="utf-8") as f:
                pending = json.load(f)
        except (OSError, ValueError):
            pending = []
        if transcript not in pending:
            pending = (pending + [transcript])[-3:]
        with open(marker, "w", encoding="utf-8") as f:
            json.dump(pending, f)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a reminder must never break a session
        pass
