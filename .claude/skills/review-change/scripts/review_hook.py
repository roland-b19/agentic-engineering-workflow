#!/usr/bin/env python3
"""PreToolUse hook on Bash: a pull request body must show its review.

Checks every `gh pr create`, and every `gh pr edit` that sets a body, in the command (after `cd x &&`,
`;`, `|` or a new line too). stdin: the hook JSON. Refuses (exit 2, saying what to fix):
- `gh pr create` with no body flag (`--web` and `--editor` included), or with `--fill`, `--fill-first`,
  `--fill-verbose` or `-f`;
- a `--body`/`-b` value with `$(` or a backtick, or a `--body-file`/`-F` path that is `-`, relative,
  holds `$(`, a backtick or `$`, or can't be read: the hook must read the body it checks;
- a body missing one of the sections Summary, Testing, Risk, Review and How to revert (`## ` headings),
  or with one of them empty;
- a Review section with no table header row naming both Proof and Confidence;
- a Risk section without `Tier: Low|Medium|High`, or with a tier below the one risk_tier.py computes.
When risk_tier.py can't compute a tier, the tier comparison is skipped. A command it can't split while
it holds `gh pr create` or `gh pr edit` is refused with the same advice. On any other error of its
own, the hook stays out of the way (exit 0).
"""
import json
import os
import re
import shlex
import subprocess
import sys

SECTIONS = ("Summary", "Testing", "Risk", "Review", "How to revert")
TIERS = ("Low", "Medium", "High")
RISK_TIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "risk_tier.py")
FILL = {"--fill", "--fill-first", "--fill-verbose", "-f"}
USE_FILE = ("write the body with review-change from merge-branch's assets/pr-body.md, "
            "then pass it as --body-file <absolute path>")


def commands(command):
    """The argument lists after each `gh pr create` or `gh pr edit`: (verb, args)."""
    lex = shlex.shlex(command, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    tokens = list(lex)
    found = []
    for i in range(len(tokens) - 2):
        if tokens[i:i + 2] == ["gh", "pr"] and tokens[i + 2] in ("create", "edit"):
            args = []
            for token in tokens[i + 3:]:
                if token and all(c in "();<>|&" for c in token):
                    break
                args.append(token)
            found.append((tokens[i + 2], args))
    return found


def body_flags(args):
    """(body text or None, body file or None, fill flag or None)."""
    body = body_file = fill = None
    it = iter(args)
    for arg in it:
        if arg in FILL:
            fill = arg
        elif arg in ("--body", "-b"):
            body = next(it, "")
        elif arg.startswith("--body="):
            body = arg[len("--body="):]
        elif arg in ("--body-file", "-F"):
            body_file = next(it, "")
        elif arg.startswith("--body-file="):
            body_file = arg[len("--body-file="):]
        elif arg.startswith("-b") and len(arg) > 2 and not arg.startswith("--"):
            body = arg[2:]
        elif arg.startswith("-F") and len(arg) > 2:
            body_file = arg[2:]
    return body, body_file, fill


def sections(body):
    """{heading: text} for every `## ` heading in the body."""
    found, current = {}, None
    for line in body.split("\n"):
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = ""
        elif current is not None:
            found[current] += line + "\n"
    return found


def computed_tier(cwd):
    try:
        r = subprocess.run([sys.executable, RISK_TIER], cwd=cwd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    tier = r.stdout.split("\n")[0].strip()
    return tier if r.returncode == 0 and tier in TIERS else None


def body_problems(body, cwd):
    found = sections(body)
    problems = [f"the body has no `## {name}` section" if name not in found
                else f"the `## {name}` section is empty" for name in SECTIONS
                if not found.get(name, "").strip()]
    review = found.get("Review", "")
    if not any(line.lstrip().startswith("|") and "Proof" in line and "Confidence" in line
               for line in review.split("\n")):
        problems.append("the Review section has no table with Proof and Confidence columns")
    tier = re.search(r"Tier:\s*\**\s*(Low|Medium|High)\b", found.get("Risk", ""))
    if not tier:
        problems.append("the Risk section has no `Tier: Low|Medium|High` line")
    else:
        needed = computed_tier(cwd)
        if needed and TIERS.index(tier.group(1)) < TIERS.index(needed):
            problems.append(f"the Risk section says Tier: {tier.group(1)}, but risk_tier.py computes {needed}; "
                            f"run review-change at {needed}")
    return problems


def check(verb, args, cwd):
    body, body_file, fill = body_flags(args)
    if verb == "create" and fill:
        return [f"`{fill}` writes the body from the commits, without the review; {USE_FILE}"]
    if body is None and body_file is None:
        return [f"`gh pr create` has no body; {USE_FILE}"] if verb == "create" else []
    if body_file is not None:
        if body_file == "-" or not os.path.isabs(body_file) or any(s in body_file for s in ("$", "`")):
            return [f"the hook can't read the body file `{body_file}`; {USE_FILE}"]
        try:
            with open(body_file, encoding="utf-8") as f:
                body = f.read()
        except OSError:
            return [f"the body file `{body_file}` can't be read; {USE_FILE}"]
    elif "$(" in body or "`" in body or body == "$":
        return [f"the hook can't read a body built by the shell; {USE_FILE}"]
    return body_problems(body, cwd)


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") != "Bash":
        return 0
    command = data.get("tool_input", {}).get("command", "")
    if not re.search(r"\bgh\s+pr\s+(create|edit)\b", command):
        return 0
    cwd = data.get("cwd") or os.getcwd()
    try:
        found = commands(command)
    except ValueError:
        print(f"review_hook: the command can't be split to check the PR body; {USE_FILE}", file=sys.stderr)
        return 2
    problems = [p for verb, args in found for p in check(verb, args, cwd)]
    if problems:
        print("review_hook: the PR body must show its review (review-change skill):\n- "
              + "\n- ".join(problems), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a broken hook must never trap a session
        sys.exit(0)
