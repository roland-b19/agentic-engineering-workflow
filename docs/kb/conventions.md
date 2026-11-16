---
summary: How the user and Claude work together on this project, and design principles for workflow pieces.
last_verified: 2026-11-16
---

# Conventions

## Working together
- The user brings research (articles, experienced engineers) through the chat, and we turn it into workflow pieces.
- When asked for options, give 2–3, each with strengths and tradeoffs, and a recommendation. Do your own research rather than agreeing with the user's first idea.
- Don't build a topic until the user says their questions on it are done.
- Claude runs the maintain-kb Update when a task is done (golden rule 4). The user can also ask with "update the knowledge base". To capture a process, they say "turn what we did into a skill" (make-skill).

## Design principles for workflow pieces
- **Portable:** nothing is tied to one stack or machine. Stack-specific parts are optional add-ons, because target projects are coding projects of all kinds.
- **Auto-followed:** prefer mechanisms Claude loads by itself (D-001).
- **Token-lean:** see D-004.
- **Flexible rules:** see D-003.
- **Lean `CLAUDE.md`:** it holds only what Claude needs in almost every session and would get wrong without it; everything else goes to the KB, a skill or a hook (D-012).
- **Rules can't be misread:** write each rule as a command with a test someone could check, plus a short reason. Avoid "should", "try", "where appropriate" and "if needed". Where a rule could still be read two ways, add an example. Different agents must reach the same answer from the same rule (D-017).

## One way to do each job
Golden rule 1 applies to this repo too. Follow these, and change one only through the user (D-017).
- **New skill:** make-skill, into `.claude/skills/<name>/` (D-015).
- **KB changes:** maintain-kb Update, never a free-form edit of the structure.
- **Mechanical steps:** a Python 3 script with only the standard library, in the skill's `scripts/` folder.
- **Hooks:** wired in `.claude/settings.json`, running a script that lives in the skill it belongs to.
- **Built tools:** `tools/<name>/`, plus `.mcp.json` for an MCP server (D-016).

- **Checks (golden rule 4):** `python3 .claude/skills/maintain-kb/scripts/kb_check.py docs/kb` shows 0 errors, and `/simplify` and `/code-review` have run on the change (D-017). A warning about uncommitted covered code clears on commit.

Deprecated patterns: none.

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it). The setup skill must check for this, or the workflow files silently stay out of git.
