#!/usr/bin/env python3
"""PreToolUse hook on Bash: a pull request body must show its review.

Checks every `gh pr create` (or its alias `gh pr new`), and every `gh pr edit` that sets a body, in the
command (after `cd x &&`, `;`, `|` or a new line too, and with `gh pr` flags such as `-R` before the verb).
Comments and heredoc text are skipped, and `$'...'` strings decoded, as the shell reads them; one with an
escape that bash 3.2, newer bash and zsh read differently stays one word with its `$`. stdin: the hook JSON.
Refuses (exit 2, saying what to fix):
- `gh pr create` with no body flag (`--web` and `--editor` included), or with `--fill`, `--fill-first`,
  `--fill-verbose` or `-f`;
- a `--body`/`-b` value with `$` or a backtick, or a `--body-file`/`-F` path that is `-`, relative,
  holds `$` or a backtick, or can't be read: the hook must read the body it checks, as the shell passes it;
- a body missing one of the sections Summary, Testing, Risk, Review and How to revert (`## ` headings),
  or with one of them empty, or with a template placeholder such as `<one part of the change>` left
  (comments and fenced blocks don't count, as in plan pages);
- a Review section with no table header row naming both Proof and Confidence;
- a Risk section without `Tier: Low|Medium|High`, or with a tier below the one risk_tier.py computes in
  the folder the command runs in (the session's, or the last `cd <path>` before it).
When risk_tier.py can't compute a tier, the tier comparison is skipped. Only the `gh pr` path imports
more than the standard minimum, because the hook runs on every Bash call. A command it can't split while
it names `gh pr` and the word create, new or edit is refused with the same advice. On any other error of its
own, the hook stays out of the way (exit 0).
"""
import functools
import json
import os
import re
import shlex
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../plan-feature/scripts")]  # risk_tier, check_plan
sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folders

SECTIONS = ("Summary", "Testing", "Risk", "Review", "How to revert")
TIERS = ("Low", "Medium", "High")
VERBS = {"create": "create", "new": "create", "edit": "edit"}  # `gh pr new` is gh's alias for create
FILL = {"--fill", "--fill-first", "--fill-verbose", "-f"}
REPO = {"-R", "--repo"}  # the one `gh pr` flag that takes a value
SEPARATORS = "();<>|&\n"
HEREDOC = re.compile(r"<<(-?)[ \t]*(['\"]?)\\?([A-Za-z_][A-Za-z0-9_]*)\2")
ANSI_C = re.compile(r"\$'((?:[^'\\]|\\.)*)'", re.S)
ANSI_C_ESCAPE = re.compile(r"\\(x[0-9A-Fa-f]{1,2}|[0-7]{1,3}|.)", re.S)
ANSI_C_CHARS = {"a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "n": "\n", "r": "\r", "t": "\t",
                "v": "\v", "\\": "\\", "'": "'", '"': '"', "?": "?"}
USE_FILE = ("write the body with review-change from merge-branch's assets/pr-body.md, "
            "then pass it as --body-file <absolute path>")


def ansi_c_char(match):
    """The character one backslash escape in `$'...'` stands for. KeyError for an escape that bash 3.2,
    newer bash and zsh read differently (`\\c`, `\\u`, `\\U`, `\\x` with no digit, an unknown letter)."""
    s = match.group(1)
    if s[0] == "x" and len(s) > 1:
        return chr(int(s[1:], 16))
    if s[0] in "01234567":
        return chr(int(s, 8) & 0xFF)  # the shells keep one byte
    return ANSI_C_CHARS[s]


def shell_text(command):
    """The command as the shell reads its commands: continued lines joined, comments and heredoc text
    dropped (they are data), and each `$'...'` decoded into a quoted word. It tracks quotes, so a `<<`
    inside quotes, in `$((...))` or `((...))`, or a here-string `<<<`, starts no heredoc, and a heredoc
    ends only on a line that is exactly its word (`<<-`: after leading tabs)."""
    out, i, quote, heredocs = [], 0, None, []
    while i < len(command):
        c = command[i]
        if command.startswith("\\\n", i) and quote != "'":  # a line continuation
            i += 2
            continue
        if quote:
            if c == "\\" and quote == '"':
                out.append(command[i:i + 2])
                i += 2
                continue
            if c == quote:
                quote = None
        elif c == "\\":
            out.append(command[i:i + 2])
            i += 2
            continue
        elif c == "$" and (match := ANSI_C.match(command, i)):  # shlex has no `$'...'`; unclosed, it fails to split below
            try:
                text = ANSI_C_ESCAPE.sub(ansi_c_char, match.group(1)).split("\0")[0]  # the shell ends it at a NUL
            except KeyError:  # the session's shell decides: keep it as one word with its `$`, which is refused
                text = match.group(0)
            out.append(shlex.quote(text))
            i = match.end()
            continue
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or command[i - 1] in " \t\n;&|()"):
            end = command.find("\n", i)
            i = len(command) if end < 0 else end
            continue
        elif command.startswith("((", i) or command.startswith("$((", i):  # arithmetic: `<<` is a shift
            end = command.find("))", i)
            end = len(command) if end < 0 else end + 2
            out.append(command[i:end])
            i = end
            continue
        elif command.startswith("<<<", i):
            out.append("<<<")
            i += 3
            continue
        elif match := HEREDOC.match(command, i):
            heredocs.append((match.group(3), match.group(1)))
            out.append(match.group(0))
            i = match.end()
            continue
        elif c == "\n" and heredocs:
            out.append(c)
            i += 1
            for word, dash in heredocs:  # their texts follow one after another
                while i < len(command):
                    end = command.find("\n", i)
                    end = len(command) if end < 0 else end
                    line, i = command[i:end], end + 1
                    if (line.lstrip("\t") if dash else line) == word:
                        break
            heredocs = []
            continue
        out.append(c)
        i += 1
    return "".join(out)


def is_separator(token):
    return bool(token) and all(c in SEPARATORS for c in token)


def commands(command):
    """(verb, args, folder) for each `gh pr create|new|edit`: folder is the last `cd <path>` before it, or ""."""
    lex = shlex.shlex(shell_text(command), posix=True, punctuation_chars=SEPARATORS)
    lex.whitespace, lex.whitespace_split = " \t\r", True  # a new line ends a command, as `;` does
    lex.commenters = ""  # shell_text dropped the comments; a `#` inside a word stays
    tokens = list(lex)
    found, folder = [], ""
    for i, token in enumerate(tokens):
        starts = i == 0 or is_separator(tokens[i - 1])
        if starts and token == "cd" and i + 1 < len(tokens) and not is_separator(tokens[i + 1]):
            folder = os.path.join(folder, os.path.expanduser(tokens[i + 1]))
        elif tokens[i:i + 2] == ["gh", "pr"]:
            j = i + 2
            while j < len(tokens) and tokens[j].startswith("-") and not is_separator(tokens[j]):
                j += 2 if tokens[j] in REPO else 1  # `gh pr -R owner/repo create` works too
            if j < len(tokens) and tokens[j] in VERBS:
                args = []
                for arg in tokens[j + 1:]:
                    if is_separator(arg):
                        break
                    args.append(arg)
                found.append((VERBS[tokens[j]], args, folder))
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
        elif arg.startswith("-b") and len(arg) > 2:
            body = arg[2:]
        elif arg.startswith("-F") and len(arg) > 2:
            body_file = arg[2:]
    return body, body_file, fill


@functools.lru_cache(maxsize=None)  # one computation for every `gh pr` command in a Bash call
def computed_tier(cwd):
    from risk_tier import TierError, compute
    try:
        return compute(cwd)[0]
    except (TierError, OSError):
        return None


def body_problems(body, cwd):
    from check_plan import COMMENT, FENCE, INLINE_CODE, PLACEHOLDER, sections
    uncommented = FENCE.sub("", COMMENT.sub("", body))
    found = sections(uncommented)
    problems = [f"the body has no `## {name}` section" if name not in found
                else f"the `## {name}` section is empty" for name in SECTIONS
                if not found.get(name, "").strip()]
    problems += [f"template placeholder {m} left" for m in
                 sorted(set(PLACEHOLDER.findall(INLINE_CODE.sub("", uncommented))))]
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
    elif "$" in body or "`" in body:
        return [f"the hook can't read a body built by the shell (`$` or a backtick); {USE_FILE}"]
    return body_problems(body, cwd)


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") != "Bash":
        return 0
    command = data.get("tool_input", {}).get("command", "")
    if not re.search(r"\bgh\s+pr\b", command) or not re.search(r"\b(create|new|edit)\b", command):
        return 0
    cwd = data.get("cwd") or os.getcwd()
    try:
        found = commands(command)
    except ValueError:
        print(f"review_hook: the command can't be split to check the PR body; {USE_FILE}", file=sys.stderr)
        return 2
    problems = [p for verb, args, folder in found for p in check(verb, args, os.path.join(cwd, folder))]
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
