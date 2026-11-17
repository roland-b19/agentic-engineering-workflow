#!/usr/bin/env python3
"""Show where each part of a plan's work split stands, and what to do next.

Usage: python3 parts_status.py docs/kb/plans/<feature>.md

Reads the plan page's work split. The feature is the page's file name without `.md`; a part's slug
is `<feature>-<part letter in lower case>`. A branch belongs to a part when the last segment of its
name, without a leading `worktree-`, equals the slug or starts with the slug and `-` (so the desktop
app's `claude/<slug>-<suffix>` and the terminal's `worktree-<slug>` both match).
Branches come from git (local and `origin`), PRs from `gh pr list`; when a part has several PRs, the
highest number counts, and a part with a PR shows the PR's state rather than its branch's.
Prints one line per part, then `Next:` lines: parts to start, the part to merge next (strictly in
table order), PRs closed without merging that the user must settle, or that the feature can be
finished. When `gh` fails, prints the git-only states and no `Next:` lines.
Exit code 1 only when the page has no work split.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# The table is read the way the plan check reads it, and git is called the way merge-branch calls it.
sys.path.insert(0, str(HERE.parents[1] / "merge-branch/scripts"))
sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folders
from check_plan import COMMENT, FENCE, sections, split_rows  # noqa: E402
from overlap import git  # noqa: E402

FAIL_CONCLUSIONS = {"FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE"}
FAIL_STATES = {"FAILURE", "ERROR"}
PASS = {"SUCCESS", "NEUTRAL", "SKIPPED"}
GH_FIELDS = "number,url,state,headRefName,statusCheckRollup"


def slug(feature, part):
    return f"{feature}-{part.lower()}"


def belongs(branch, part_slug):
    """True when the branch name is one of this part's branches."""
    last = branch.rsplit("/", 1)[-1]
    last = last[len("worktree-"):] if last.startswith("worktree-") else last
    return last == part_slug or last.startswith(part_slug + "-")


def ci_state(rollup):
    """fail, pending, pass or none, from a PR's statusCheckRollup items."""
    if not rollup:
        return "none"
    states = []
    for item in rollup:
        if "conclusion" in item or "status" in item:  # a check run
            if item.get("status") != "COMPLETED":
                states.append("pending")
            else:
                c = item.get("conclusion") or ""
                states.append("fail" if c in FAIL_CONCLUSIONS else "pass" if c in PASS else "pending")
        else:  # a status context
            s = item.get("state") or ""
            states.append("fail" if s in FAIL_STATES else "pass" if s in PASS else "pending")
    return "fail" if "fail" in states else "pending" if "pending" in states else "pass"


def report(feature, rows, branches, prs):
    """The output lines. branches: names, local ones first; prs: gh's dicts, or None when gh failed."""
    lines, merged, info = [], set(), {}
    for part, _, _, _ in rows:
        s = slug(feature, part)
        mine = [p for p in (prs or []) if belongs(p["headRefName"], s)]
        pr = max(mine, key=lambda p: p["number"]) if mine else None
        branch = next((b for b in branches if belongs(b, s)), None)
        info[part] = (pr, branch)
        if pr and pr["state"] == "MERGED":
            merged.add(part)
    for part, _, _, needs in rows:
        pr, branch = info[part]
        waiting = [n for n in needs or [] if n not in merged]
        if pr and pr["state"] == "MERGED":
            state = f"merged (#{pr['number']})"
        elif pr and pr["state"] == "OPEN":
            state = f"PR #{pr['number']} open, CI {ci_state(pr.get('statusCheckRollup'))}"
        elif pr:
            state = f"PR #{pr['number']} closed without merging"
        elif branch:
            state = f"in progress ({branch})"
        elif waiting:
            state = f"waiting for {', '.join(waiting)}"
        else:
            state = "not started"
        lines.append(f"{part}  {state}")
    if prs is None:
        lines.append("gh failed, so merged parts can't be told apart: no next actions")
        return lines
    nxt = []
    if len(merged) == len(rows):
        nxt.append("all parts merged: finish the feature")
    else:
        start = [p for p, _, _, needs in rows
                 if info[p] == (None, None) and all(n in merged for n in needs or [])]
        if start:
            nxt.append(f"start: {', '.join(start)}")
        first = next(p for p, _, _, _ in rows if p not in merged)
        pr = info[first][0]
        if pr and pr["state"] == "OPEN":
            nxt.append(f"merge next: {first} (#{pr['number']}, CI {ci_state(pr.get('statusCheckRollup'))})")
        elif not (pr and pr["state"] == "CLOSED"):
            nxt.append(f"merge waits for {first}")
        nxt += [f"ask the user: {p}'s PR #{pr['number']} was closed without merging"
                for p, (pr, _) in info.items() if pr and pr["state"] == "CLOSED"]
    return lines + ["Next:"] + [f"  {n}" for n in nxt]


def list_branches(cwd):
    out = git(cwd, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin") or ""
    local = [r[len("refs/heads/"):] for r in out.split() if r.startswith("refs/heads/")]
    remote = [r[len("refs/remotes/"):] for r in out.split()
              if r.startswith("refs/remotes/") and r != "refs/remotes/origin/HEAD"]
    return local + remote


def list_prs(cwd):
    """gh's PRs, or None (after a message on stderr) when gh fails."""
    try:
        r = subprocess.run(["gh", "pr", "list", "--state", "all", "--limit", "200", "--json", GH_FIELDS],
                           cwd=cwd, capture_output=True, text=True, check=False)
    except OSError as e:
        print(f"gh failed: {e}", file=sys.stderr)
        return None
    if r.returncode != 0:
        print(f"gh failed: {r.stderr.strip()}", file=sys.stderr)
        return None
    return json.loads(r.stdout)


def main():
    if len(sys.argv) != 2:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    page = Path(sys.argv[1])
    text = page.read_text(encoding="utf-8")
    split = sections(FENCE.sub("", COMMENT.sub("", text))).get("Work split")
    rows = split_rows(split) if split else []
    if not rows:
        print(f"{page}: no work split", file=sys.stderr)
        return 1
    cwd = str(page.resolve().parent)
    print("\n".join(report(page.stem, rows, list_branches(cwd), list_prs(cwd))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
