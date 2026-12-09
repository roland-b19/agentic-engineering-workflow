#!/usr/bin/env python3
"""Run every automated check of this repo: its one check command.

Agents run it before a change is done, and CI runs it on every pull request
(.github/workflows/checks.yml). Each test file and the KB check run as their own
process, all at once, so the run takes as long as the slowest one. Every check runs,
even after a failure, so one run shows every problem: a failing check's output is
printed, in a fixed order; a passing check's lines that begin with WARN are printed too.
Exit code 1 if any check fails.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def checks():
    """(name, command) for each test file, then the KB check."""
    tests = [(f"tests/{f.name}", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", f.name])
             for f in sorted((ROOT / "tests").glob("test_*.py"))]
    return tests + [("kb_check", [sys.executable, ".claude/skills/maintain-kb/scripts/kb_check.py", "docs/kb"])]


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


if __name__ == "__main__":
    todo = checks()
    with ThreadPoolExecutor(max_workers=len(todo)) as pool:
        results = list(pool.map(run, [cmd for _, cmd in todo]))
    failed = [name for (name, _), r in zip(todo, results) if r.returncode != 0]
    for (name, _), r in zip(todo, results):
        if r.returncode != 0:
            print(f"--- {name}\n{r.stdout}{r.stderr}", end="" if (r.stdout + r.stderr).endswith("\n") else "\n")
        else:
            print("".join(f"{line}\n" for line in r.stdout.splitlines() if line.startswith("WARN")), end="")
    for name in failed:
        print(f"check failed: {name}")
    print(f"check: {len(todo) - len(failed)} of {len(todo)} passed")
    sys.exit(1 if failed else 0)
