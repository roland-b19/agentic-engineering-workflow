---
summary: How the workflow is assembled from native Claude Code mechanisms, and where each piece lives.
covers: CLAUDE.md, .claude/**, tests/**, scripts/**, .github/**, .gitattributes, .gitignore
last_verified: 2026-11-17
---

# Architecture

## Building blocks
The workflow is built from Claude Code's own mechanisms, so Claude follows it automatically (D-001). Each kind of guidance goes to the cheapest mechanism that works (D-004, D-008):

| Mechanism | Holds | Token cost |
|---|---|---|
| `CLAUDE.md` | short always-on rules, plus the import of the KB index | every session, so keep it minimal |
| Skills (`.claude/skills/<name>/`) | multi-step procedures | the description every session; the body only when the skill runs |
| Subagents (`.claude/agents/<name>.md`) | procedures that need no user input and pay for a separate context (D-023) | the description every session; the body only when it runs, in a fresh context (see domain) |
| Hooks (`.claude/settings.json`) | deterministic "every time X, do Y" behaviour | none, unless a hook prints context for Claude |
| Knowledge base (`docs/kb/`) | project memory: product and domain, decisions, state, history | INDEX every session; other pages on demand |

## Repo layout
- `CLAUDE.md` holds the six golden rules (D-016, D-017, D-021, D-022, D-029, D-047), imports `docs/kb/INDEX.md`, and points to the KB rules, which live in maintain-kb (D-006).
- `.claude/skills/make-skill/` turns a procedure from the conversation into a skill or a subagent, or decides it belongs in `CLAUDE.md`, the KB or a hook instead (D-008, D-023). The subagent rules sit in its `references/subagent.md`, so skill-only runs don't load them.
- `.claude/skills/maintain-kb/` handles the KB's init, update and lint operations. `scripts/kb_check.py` runs the mechanical checks, `scripts/kb_search.py` ranks KB sections for a query, read live from the pages (D-042), `scripts/kb_hook.py` is the KB reminder hook (D-010), and `assets/` holds the page templates and the hook settings that init installs.
- `.claude/skills/find-or-build-tool/` finds an existing tool or proposes one to build when a capability is missing (D-016). It sets up data tools read-only and per project, and records their usage rules (D-031).
- `.claude/skills/audit-project/` finds dead code, competing patterns, deprecated leftovers and KB drift, and cleans up what the user approves. It runs at the end of each feature or roadmap stage, and before maintain-kb init in an existing codebase (D-017). It marks where it stopped with an `Audit clean at <commit>` line in the log. It also lists merged branches and leftover worktrees, because a session archived without merging leaves its branch behind.
- `.claude/skills/plan-feature/` plans a new feature with the user before it is built: dialogue in the main session, the plan on its own page `docs/kb/plans/<feature>.md`, the user's approval, then the build, split across worktree sessions when the plan has a work split (D-043 to D-047). The checklist a plan must pass sits in `references/checklist.md`, the page template in `assets/plan.md`, and `scripts/check_plan.py` checks a plan's structure and work split; kb_check imports it for every page under `plans/`, so the one check command covers plans. `.claude/agents/review-plan.md` is the read-only subagent that reviews a plan with no chat history (D-045).
- `.claude/skills/change-decision/` takes research or an idea in and changes the project's decisions: it compares each claim with the active decisions, offers options with a recommendation, and on the user's OK records the change through maintain-kb, migrates every usage, and finishes with the checks, a milestone audit-project run and merge-branch (D-040).
- `.claude/skills/merge-branch/` takes a finished change into main through a GitHub PR: part A commits, brings the branch up to date and opens the PR; part B, in `references/merge.md` so PR-only runs don't load it, merges it and removes the branch and worktree (D-028, D-048). `scripts/renumber_decisions.py` gives the branch's new decisions numbers after `origin/main`'s (D-026); it imports kb_check's decision patterns. `references/setup-github.md` sets a project up for PRs once: its one check command, the CI workflow template, and branch protection (D-030). `scripts/guard_hook.py` is the guard hook that keeps writing sessions out of the main folder, warns on the first edit of a file other work also changes, and checks start_session briefs for an `Owns:` line; `scripts/overlap.py` lists the files this branch shares with the target and other worktrees, and the hook imports it. `assets/hook-settings.json` is the hook's settings entry (D-048).
- `.claude/skills/verify/` holds the testing procedure: tiers, test-writing rules, looks at the running app only on request (how, in `references/look.md`), and in `references/` the setup steps plus one page per project type (web, mobile, API, CLI) (D-033 to D-036). `scripts/verify_hook.py` is the Stop hook that runs the fast checks, and `assets/hook-settings.json` is its settings entry, with a placeholder for each project's one check command.
- `scripts/check.py` is the repo's one check command: it runs the unit tests and kb_check. `.github/workflows/checks.yml` runs it in a job named `checks` on every PR, and the verify Stop hook runs it locally. `main`'s branch protection requires that job, on a branch up to date with `main`, and holds for admins too (D-030, D-034).
- `tests/` holds the regression tests for the workflow's scripts and the check that the hand-synced copies match (D-020).
- `.claude/settings.json` wires `kb_hook.py` to PreCompact, SessionStart and SessionEnd, `verify_hook.py` with `python3 scripts/check.py` to Stop, and `guard_hook.py` to PreToolUse (edits, Bash, start_session), PostToolUse (edits and Bash) and PostToolUseFailure (Bash). The KB hook finds its KB from the session's `cwd`, because in a worktree `CLAUDE_PROJECT_DIR` may not name it (domain). All three keep their state next to the transcripts in `~/.claude/projects/<project>/`, so nothing is written to the repo.
- `.gitattributes` merges `docs/kb/log/*.md` with git's union driver, and `.gitignore` ignores `.claude/worktrees/` (D-026, D-048).
- `docs/kb/` is this knowledge base.
