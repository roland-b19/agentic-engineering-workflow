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
- **Easy to change:** a change replaces a decision (superseded, never deleted), migrates every usage (golden rule 1) and passes the tests. Installed projects will get it through the setup skill's update mode (D-019, D-020).
- **Rules can't be misread:** follow the rule-writing standard in make-skill step 5, so different agents reach the same answer from the same rule (D-017).

## One way to do each job
Golden rule 1 applies to this repo too. Follow these, and change one only through the user (D-017).
- **New feature:** planned and designed in a new session, which then builds it (golden rule 6, D-022). In this repo, each new workflow stage is a new feature.
- **New skill or subagent:** make-skill, into `.claude/skills/<name>/` or `.claude/agents/<name>.md` (D-015, D-023).
- **KB changes:** follow the maintain-kb rules: Update right after each change that alters a fact (golden rule 5), Init to build a KB, Lint to clean one up, and a fix right away when a page contradicts the code.
- **Mechanical steps:** a Python 3 script with only the standard library, in the skill's `scripts/` folder. A skill runs its own files by repo path (`python3 .claude/skills/<name>/scripts/x.py`), never by its base directory (D-032). The one check command is the exception: it lives where setup step 2 puts it, here `scripts/check.py`.
- **Hooks:** wired in `.claude/settings.json`, running a script that lives in the skill it belongs to. The skill ships the entry as `assets/hook-settings.json`, and `tests/test_synced_copies.py` checks that the live entry matches it.
- **Built tools:** `tools/<name>/`, plus `.mcp.json` for an MCP server (D-016).
- **Data tools** (MCP server or CLI for logs, databases, analytics, Slack): set up with find-or-build-tool, per project, read-only, used only when the task needs the data, with large reads in a subagent (D-031).
- **Tests:** `tests/test_<name>.py` with the standard library's `unittest`, one file per script or check (D-020). Writing and running them follows the verify skill: committed tests are the gate, run in tiers, and Claude looks at a running app only when the user asks (D-033, D-034).
- **Parallel writing:** the main folder has at most one session that changes files. Every other writing session works in its own worktree (the desktop app's Worktree toggle, or `claude --worktree <name>`), and so does a subagent that writes while another writer runs (`isolation: worktree`). Read-only sessions share the main folder. A new worktree starts from `origin/main`, so what a worktree session needs must be merged first, or its brief names what is missing (D-027).
- **Getting a change into main:** always through a GitHub pull request, never a commit on main. A main-folder session creates its branch in place (`git switch -c claude/<topic>`) before its first commit. When the change is done, its own session runs merge-branch part A: it commits, pushes and opens the PR without asking (D-029). Part B merges it when the user says so (D-027, D-028, D-026).
- **Merge on green:** off in this repo; the user says when to merge. A project that turns it on writes "on" here, and merge-branch then merges once CI is green (D-028).
- **Checks (golden rule 4):** the verify skill has run at the change's tier, and `python3 scripts/check.py` passes (the one check command: unit tests and kb_check; it is every tier here, since this repo has no end-to-end tests; the verify Stop hook runs it when Claude stops, CI runs it on every PR, and a new automated check is added to it, never only to CI), and `/simplify` and `/code-review` have run on the change (D-017, D-030, D-034). kb_check's covered-code warning means re-verify that page against the code and set its `last_verified` to today. Findings go on the PR only when the user asks (`/code-review --comment`).

Deprecated patterns: none.

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it), or the workflow files silently stay out of git. It then also needs `.claude/worktrees/` ignored, or every worktree shows up as untracked files.
- Worktrees (facts in domain): a change to skills, hooks or settings made in one takes effect only after its PR is merged and local main updated; gitignored files a project needs (such as `.env`) go in `.worktreeinclude`, and large dependency folders in `worktree.symlinkDirectories` or the project's install command runs in the new worktree. This repo needs neither.
- Four sets of copies that nothing keeps in sync: each skill's hooks in `.claude/settings.json` and in that skill's `assets/hook-settings.json` (maintain-kb, verify), the KB section of `CLAUDE.md` and `assets/claude-md-snippet.md`, `.github/workflows/checks.yml` and the CI template in `.claude/skills/merge-branch/references/setup-github.md` (all but the template's stack-setup placeholders), and the decision-parsing constants (`COMMENT`, `DECISION`, `DECISION_FILES`) in `kb_check.py` and `renumber_decisions.py`. Change both in the same commit; `tests/test_synced_copies.py` fails when they differ.
