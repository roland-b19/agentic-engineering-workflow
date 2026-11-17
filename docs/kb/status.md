---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-11-17
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: maintain-kb, the KB reminder hook (D-005 to D-011) and live KB search (D-042) |
| Capturing repeatable work as skills and subagents | done: make-skill (D-008, D-023) |
| Clean project and hand-off readiness | done (D-017); optional dead-code tools, one free tool per stack, in audit-project's `references/dead-code.md` (D-058) |
| Missing capabilities (find or build a tool) | done: golden rule 3 and find-or-build-tool (D-016) |
| Token and usage optimization | done: the principle (D-004) is enough; the user wants no further research |
| Requirements and spec | per project, nothing in the workflow (D-050) |
| Planning | done: the plan-feature skill, one plan page per feature, a fresh-context review and the user's approval (D-022, D-043 to D-047); not yet tried on a real feature |
| Implementation | nothing to add: it follows a complete plan (D-050) |
| Testing and verification | done for now (D-033 to D-036); the per-stack setup pages are not yet tried on a real project |
| Code review | done: the review-change skill, local reviews by risk tier with a proof and confidence table in each PR, at most 3 rounds, a hook on the PR body, and a learning loop in the KB log (D-051 to D-059); [plan](archive/plans/code-review.md); not yet tried on another project |
| CI and PRs | done (D-026, D-028, D-029, D-051, D-056); `main` here is protected |
| Deploy | per project: each project makes its own skill with make-skill (D-050) |
| Parallel agents and sessions | started: every writer in its own git worktree, reaching main through a PR, with hooks that guard the main folder, warn on overlap and require `Owns:` in briefs (D-026, D-028, D-048); plans split work by file ownership and merge order (D-046); launching, tracking and orchestrating sessions not designed |
| Install and update | planned: a personal skill clones this repo and follows `setup/SETUP.md`; a script copies what `setup/manifest.json` ships, and updates merge three ways with a generated changelog (D-060 to D-063); [plan](plans/workflow-installer.md) |

More stages may be added as the research goes on.

## Next steps
- The user brings research for the next stage. Each stage starts in a new session (golden rule 6) and takes the research in with change-decision (D-040).
- Once several stages exist, test the workflow on a throwaway project, including a verify setup for a web app (Playwright) and a mobile app, and a language server: does Claude use the LSP tool only for exact locations, and how many tokens does it save (D-041)? Does Claude reach for kb_search when INDEX names no page, and do its top 5 hold the answer (D-042)? Plan one feature with plan-feature: does review-plan find real gaps, and can a new session build from the plan page alone (D-045)? Run review-change on its PR: does the tier fit, and do the tables read well on a phone (D-052, D-053)? Install the workflow there with the install-workflow personal skill, and run one update after a later change here (D-060 to D-063).
- After the code review PR merges and local main is updated, confirm in a new session that the PR body hook fires: a `gh pr create --fill` is refused.
- The PR body hook reads shell syntax by hand, and each review round found new edge cases (2026-11-17 log). If another one turns up, consider a narrower contract instead: accept only `gh pr create|edit ... --body-file <absolute path>` as the whole command, and refuse anything else that names `gh pr` with create, new or edit.
- After this change merges and local main is updated, confirm in a new session that the guard hook fires: an edit in the main folder is refused, and a start_session brief without `Owns:` is refused in the desktop app (the MCP tool matcher is untested there).
- Once no branch from before the decisions split (D-059) is open, drop kb_check's legacy read of a single decisions page from `is_decision_file`.

## Open questions
- None.
