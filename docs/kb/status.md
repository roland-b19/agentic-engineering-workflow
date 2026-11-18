---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-11-18
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: maintain-kb, the KB reminder hook (D-005 to D-011) and live KB search (D-042), short log bullets (D-076) |
| Capturing repeatable work as skills and subagents | done: make-skill (D-008, D-023) |
| Clean project and hand-off readiness | done (D-017); optional dead-code tools, one free tool per stack, in audit-project's `references/dead-code.md` (D-058) |
| Missing capabilities (find or build a tool) | done: golden rule 3 and find-or-build-tool (D-016) |
| Token and usage optimization | done: the principle (D-004) is enough; the user wants no further research |
| Requirements and spec | per project, nothing in the workflow (D-050) |
| Planning | done: the plan-feature skill, one plan page per feature, a fresh-context review for complex plans and the user's approval (D-022, D-043, D-044, D-046, D-047, D-074); not yet tried on a real feature |
| Implementation | nothing to add: it follows a complete plan (D-050) |
| Testing and verification | done for now (D-034 to D-036, D-073); the per-stack setup pages are not yet tried on a real project |
| Code review | done: the review-change skill, local reviews by risk tier with a proof and confidence table in each PR, at most 3 rounds, a hook on the PR body, and a learning loop in the KB log (D-051 to D-059); [plan](archive/plans/code-review.md); not yet tried on another project |
| CI and PRs | done (D-026, D-028, D-029, D-051, D-056); `main` here is protected |
| Deploy | per project: each project makes its own skill with make-skill (D-050) |
| Parallel agents and sessions | done: every writer in its own git worktree, reaching main through a PR, with hooks that guard the main folder, warn on overlap and require `Owns:` in briefs (D-026, D-028, D-048); plans split work by file ownership and merge order (D-046); a plan's parts run as sessions, tracked from git and GitHub and merged in order by the planning session (D-060 to D-068); [plan](archive/plans/parallel-sessions.md); not yet tried on a real plan |
| Install and update | built, and installed in one real project (life-tracker, its PR 133), where it worked but for one bug, fixed; update not yet tried on a real project: a personal skill clones this repo and follows `setup/SETUP.md`; a script copies what `setup/manifest.json` ships, and updates merge three ways with a generated changelog (D-069 to D-072); [plan](archive/plans/workflow-installer.md) |

More stages may be added as the research goes on.

## Next steps
- The user brings research for the next stage. Each stage starts in a new session (golden rule 6); a change to a decision follows golden rules 1 and 5 (D-075).
- Once several stages exist, test the workflow on a throwaway project, including a verify setup for a web app (Playwright) and a mobile app, and a language server: does Claude use the LSP tool only for exact locations, and how many tokens does it save (D-041)? Does Claude reach for kb_search when INDEX names no page, and do its top 5 hold the answer (D-042)? Plan one feature with plan-feature: does the complexity test call review-plan when it should, does the review find real gaps, and can a new session build from the plan page alone (D-074)? At that feature's end, does verify run only its end-to-end specs (D-073)? Run review-change on its PR: does the tier fit, and do the tables read well on a phone (D-052, D-053)? Give one plan a work split of two or three parts: do the parts start, report, ask and merge in order, and does `parts_status.py` read their branches right (D-060 to D-068)? Install the workflow there with the install-workflow personal skill, and run one update after a later change here (D-069 to D-072).
- Before the trial: copy the personal skill as `setup/README.md` says, only when the user says everything is ready for it (the user's choice, 2026-11-17).
- After the trial: cut the work-split pieces (`parts_status.py`, `work-split.md`, `brief.md`, the brief check in the guard hook) that the trial showed no use for (the user's choice, 2026-11-17).

## Open questions
- None.
