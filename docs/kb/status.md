---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-11-16
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: `docs/kb/` with product and domain knowledge, maintain-kb, and the KB reminder hook |
| Capturing repeatable work as skills and subagents | done: make-skill (D-008, D-023) |
| Clean project and hand-off readiness | done: golden rules in `CLAUDE.md`, one-way conventions, audit-project (D-017). CI runs the one check command on every PR (D-030), and the verify Stop hook runs it locally when Claude stops (D-034); dead-code tools wait for the review stage |
| Missing capabilities (find or build a tool) | done: golden rule 3 and find-or-build-tool (D-016) |
| Token and usage optimization | principle adopted (D-004); dedicated research not started |
| Requirements and spec | not started |
| Planning | started: features are planned and designed in a new session that then builds them (D-022). How the planning itself is done is not designed yet |
| Implementation | not started |
| Testing and verification | done for now: the verify skill (tiers, test-writing rules, looks at the app only on request, default tools and setup for web, mobile, API and CLI) and the Stop hook for the fast checks, used in this repo, where the hook runs `scripts/check.py` (D-033–D-036). End-to-end tests that need browsers or simulators get their own CI job next to `checks` (D-030). The per-stack setup pages are not yet tried on a real project |
| Code review | not started |
| CI and PRs | done: every change goes through a GitHub PR with CI (D-027 to D-030): merge-branch parts A and B, `scripts/check.py`, `.github/workflows/checks.yml`, and the setup steps in merge-branch's `references/setup-github.md`. `main` here is protected: merging needs a PR with a green `checks` run, for admins too |
| Deploy | not started |
| Parallel agents and sessions | started: parallel writing sessions and subagents in git worktrees, each branch reaching main through its PR with merge-branch (D-026, D-027, D-028). Used for real since the CI and PRs stage; other parts of the stage (how to split work across agents, orchestration) not designed yet |

More stages may be added as the research goes on.

## Next steps
- Use the PR flow of merge-branch on the next real changes, and fix what it gets wrong.
- The user brings research for the next stage. Each stage starts in a new session (golden rule 6).
- After the next stage, capture the loop for changing the workflow (research in, compare with the decisions, supersede, migrate every usage, audit) as a skill with make-skill.
- Once several stages exist, test the workflow on a throwaway project, including a verify setup for a web app (Playwright) and a mobile app.

## Open questions
- How to optimize token usage to the maximum, across every piece of the workflow (the token and usage optimization stage; D-004 is the principle so far). The user will come back to it.
- How to run long unattended tasks (overnight) without stopping for permissions or input. The user hasn't decided yet.
- How to package everything as the setup skill (D-002). To be decided near the end of the project. The user will use the workflow in other projects only once it's finished. Until then, everything lives in this repo as project-level files. Known requirements:
  - install every skill into the target project's `.claude/skills/` and every agent into its `.claude/agents/`, so each project can adapt its copies (D-015, D-023)
  - install the golden rules into the target project's `CLAUDE.md`
  - in an existing codebase, run audit-project before maintain-kb init
  - an update mode that brings later workflow changes, agents included, into installed projects, keeping their adaptations (D-019)
  - add `!.claude/` to the target's `.gitignore` when the user's global git ignore excludes `.claude/` (conventions gotcha), and then also `.claude/worktrees/`
  - add `docs/kb/log/*.md merge=union` to the target's `.gitattributes` (D-026)
  - set the target up for PRs with merge-branch's `references/setup-github.md`: its one check command, the CI workflow, and default-branch protection with the user's OK (D-027, D-030)
  - list the target's gitignored files a worktree needs (such as `.env`) in `.worktreeinclude`, and large dependency folders in `worktree.symlinkDirectories`
