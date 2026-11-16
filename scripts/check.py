#!/usr/bin/env python3
"""Run every automated check of this repo: its one check command (D-030).

Agents run it before a change is done, and CI runs it on every pull request
(.github/workflows/checks.yml). Every check runs, even after a failure, so one run
shows every problem. Exit code 1 if any check fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
    ("kb_check", [sys.executable, ".claude/skills/maintain-kb/scripts/kb_check.py", "docs/kb"]),
]

if __name__ == "__main__":
    failed = [name for name, cmd in CHECKS if subprocess.run(cmd, cwd=ROOT).returncode != 0]
    for name in failed:
        print(f"check failed: {name}")
    print(f"check: {len(CHECKS) - len(failed)} of {len(CHECKS)} passed")
    sys.exit(1 if failed else 0)
