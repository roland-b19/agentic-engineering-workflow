---
summary: How the user and Claude work together on this project, and design principles for workflow pieces.
last_verified: 2026-11-16
---

# Conventions

## Working together
- The user brings research (articles, experienced engineers) through the chat, and we turn it into workflow pieces.
- When asked for options, give 2–3, each with strengths and tradeoffs, and a recommendation. Do your own research rather than agreeing with the user's first idea.
- Don't build a topic until the user says their questions on it are done.
- Claude runs the maintain-kb Update right after each change that alters a fact, decision, rule or convention, not at the end of the task (golden rule 5, D-021). The user can also ask with "update the knowledge base". To capture a process, they say "turn what we did into a skill" or "make this an agent" (make-skill).

## Design principles for workflow pieces
- **Portable:** nothing is tied to one stack or machine. Stack-specific parts are optional add-ons, because target projects are coding projects of all kinds.
- **Auto-followed:** build each piece from a mechanism Claude loads by itself (`CLAUDE.md`, skills, hooks, the KB index). A step the user must remember needs a reason in its decision (D-001).
- **Token-lean:** see D-004.
- **Flexible rules:** see D-003.
- **Lean `CLAUDE.md`:** see D-012.
- **Easy to change:** a change replaces a decision (superseded, never deleted), migrates every usage (golden rule 1) and passes the tests. Installed projects get it through the setup skill's update mode (D-019, D-020).
- **Rules can't be misread:** follow the rule-writing standard in make-skill step 5, so different agents reach the same answer from the same rule (D-017).

## One way to do each job
Golden rule 1 applies to this repo too. Follow these, and change one only through the user (D-017).
- **New feature:** planned and designed in a new session, which then builds it (golden rule 6, D-022). In this repo, each new workflow stage is a new feature.
- **New skill or subagent:** make-skill, into `.claude/skills/<name>/` or `.claude/agents/<name>.md` (D-015, D-023).
- **KB changes:** follow the maintain-kb rules: Update right after each change that alters a fact (golden rule 5), Init to build a KB, Lint to clean one up, and a fix right away when a page contradicts the code.
- **Mechanical steps:** a Python 3 script with only the standard library, in the skill's `scripts/` folder.
- **Hooks:** wired in `.claude/settings.json`, running a script that lives in the skill it belongs to. The skill ships the entry as `assets/hook-settings.json`, and `tests/test_synced_copies.py` checks that the live entry matches it.
- **Built tools:** `tools/<name>/`, plus `.mcp.json` for an MCP server (D-016).
- **Tests:** `tests/test_<name>.py` with the standard library's `unittest`, one file per script or check (D-020). Writing and running them follows the verify skill: committed tests are the gate, run in tiers, and Claude looks at a running app only when the user asks (D-027, D-028).
- **Parallel writing:** the main folder has at most one session that changes files. Every other writing session works in its own worktree (the desktop app's Worktree toggle, or `claude --worktree <name>`), and so does a subagent that writes while another writer runs (`isolation: worktree`). Read-only sessions share the main folder. Before starting a worktree session, commit what it needs, with the user's OK, or name what is missing in its brief (D-024).
- **Merging a branch:** the branch's own session runs merge-branch once the user says to merge (D-025, D-026).
- **Checks (golden rule 4):** the verify skill has run at the change's tier (in this repo every tier is the `unittest` suite in the verify Stop hook in `.claude/settings.json`, since there are no end-to-end tests), `python3 .claude/skills/maintain-kb/scripts/kb_check.py docs/kb` shows 0 errors, and `/simplify` and `/code-review` have run on the change (D-017). A covered-code warning means re-verify that page against the code and set its `last_verified` to today.

Deprecated patterns: none.

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it), or the workflow files silently stay out of git. It then also needs `.claude/worktrees/` ignored, or every worktree shows up as untracked files.
- Worktrees (facts in domain): a change to skills, hooks or settings made in one takes effect only after merge-branch; gitignored files a project needs (such as `.env`) go in `.worktreeinclude`, and large dependency folders in `worktree.symlinkDirectories` or the project's install command runs in the new worktree. This repo needs neither.
- Two kinds of files are copies that nothing keeps in sync: each skill's hooks in `.claude/settings.json` and in that skill's `assets/hook-settings.json` (maintain-kb, verify), and the KB section of `CLAUDE.md` and maintain-kb's `assets/claude-md-snippet.md`. Change both in the same commit; `tests/test_synced_copies.py` fails when they differ.
