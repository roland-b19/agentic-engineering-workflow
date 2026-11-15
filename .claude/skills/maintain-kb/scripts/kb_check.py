#!/usr/bin/env python3
"""Mechanical checks for a markdown knowledge base.

Prints only problems plus one summary line, to keep token cost low.
Exit code 1 if there are errors.

Checks: INDEX exists and is under its line cap; every page is reachable from
INDEX; no broken relative links; pages have summary/last_verified frontmatter;
pages over the size cap; stale last_verified; covered code changed since
last_verified (git); past log months without a rollup summary.
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
COMMENT = re.compile(r"<!--.*?-->", re.S)
EXEMPT = ("log", "archive")  # history folders: no frontmatter, need not be indexed


def frontmatter(text):
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    fm = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fm[key.strip()] = value.strip()
    return fm


def git(args, cwd):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("kb", nargs="?", default="docs/kb")
    ap.add_argument("--index-max", type=int, default=60)
    ap.add_argument("--page-max", type=int, default=250)
    ap.add_argument("--stale-days", type=int, default=60)
    a = ap.parse_args()

    kb = Path(a.kb).resolve()
    index = kb / "INDEX.md"
    if not index.is_file():
        print(f"ERROR {a.kb}/INDEX.md: missing")
        print("kb_check: 1 errors, 0 warnings")
        return 1

    errors, warns = [], []
    today = dt.date.today()
    repo = git(["rev-parse", "--show-toplevel"], kb)
    files = sorted(kb.rglob("*.md"))
    links = {}

    for p in files:
        rel = p.relative_to(kb).as_posix()
        text = p.read_text(encoding="utf-8")
        lines = text.count("\n") + (0 if text.endswith("\n") else 1)

        prose = INLINE_CODE.sub("", FENCE.sub("", COMMENT.sub("", text)))
        targets = set()
        for t in LINK.findall(prose):
            if t.startswith("#") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t):
                continue
            dest = (p.parent / t.split("#")[0]).resolve()
            if not dest.exists():
                errors.append(f"ERROR {rel}: broken link -> {t}")
            elif dest.suffix == ".md":
                targets.add(dest)
        links[p] = targets

        if p == index:
            if lines > a.index_max:
                errors.append(f"ERROR INDEX.md: {lines} lines > {a.index_max}; move detail into pages or section indexes")
            continue
        if rel.split("/")[0] in EXEMPT:
            continue

        fm = frontmatter(text)
        for key in ("summary", "last_verified"):
            if not fm.get(key):
                errors.append(f"ERROR {rel}: frontmatter missing '{key}'")
        if lines > a.page_max:
            warns.append(f"WARN {rel}: {lines} lines > {a.page_max}; split by subtopic")

        lv = fm.get("last_verified")
        if not lv:
            continue
        try:
            verified = dt.date.fromisoformat(lv)
        except ValueError:
            errors.append(f"ERROR {rel}: last_verified '{lv}' is not YYYY-MM-DD")
            continue
        age = (today - verified).days
        if age > a.stale_days:
            warns.append(f"WARN {rel}: last verified {age} days ago; re-verify")
        covers = [c.strip() for c in fm.get("covers", "").split(",") if c.strip()]
        if covers and repo:
            specs = [f":(glob){c}" for c in covers]
            since = (verified + dt.timedelta(days=1)).isoformat()
            changed = git(["log", "-1", "--format=%cs", f"--since={since}", "--", *specs], repo)
            if changed:
                warns.append(f"WARN {rel}: covered code committed on {changed}, after last_verified {lv}; re-verify")
            if git(["status", "--porcelain", "--", *specs], repo):
                warns.append(f"WARN {rel}: covered code has uncommitted changes; re-verify")

    seen, stack = set(), [index]
    while stack:
        p = stack.pop()
        if p not in seen:
            seen.add(p)
            stack.extend(links.get(p, ()))
    for p in files:
        rel = p.relative_to(kb).as_posix()
        if p not in seen and rel.split("/")[0] not in EXEMPT:
            errors.append(f"ERROR {rel}: not reachable from INDEX.md; add it to the index")

    current_month = today.strftime("%Y-%m")
    log_dir = kb / "log"
    for p in sorted(log_dir.glob("*.md")) if log_dir.is_dir() else []:
        if p.stem < current_month and "## Summary" not in p.read_text(encoding="utf-8"):
            warns.append(f"WARN log/{p.name}: past month has no '## Summary'; roll it up (see references/lint.md)")

    for msg in errors + warns:
        print(msg)
    print(f"kb_check: {len(errors)} errors, {len(warns)} warnings ({len(files)} files)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
