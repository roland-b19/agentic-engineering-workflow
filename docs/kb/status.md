---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-12-09
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: maintain-kb, an in-repo KB found through INDEX and grep, obsolete content deleted (D-005 to D-007, D-011, D-014, D-059, D-082) |
| Capturing repeatable work as skills and subagents | the skill-creator skill, nothing in the workflow (D-078) |
| Token and usage optimization | done: the principle (D-004); each subagent and new session runs on the model and effort its task needs, from the table in `CLAUDE.md` (D-077), and a session gives the steps that aren't its model's work to subagents (D-083); the workflow cut to its core so it runs faster (D-078 to D-081) |
| Requirements and spec | per project, nothing in the workflow |
| Planning | done: the plan-feature skill, one plan page per feature, planned in the session where it comes up, reviewed only when the user asks, and the user's approval (D-043, D-044, D-047, D-081); not yet tried on a real feature |
| Implementation | nothing to add: it follows a complete plan |
| Testing and verification | done: the verify skill, checks once before the PR and in CI, test files run in parallel (D-035, D-036, D-079); the per-stack setup pages are not yet tried on a real project |
| Code review | done: one `/code-review medium` before each PR, its findings in the PR body (D-080) |
| CI and PRs | done (D-029, D-051); `main` here is protected |
| Code search | done: live search, and a language server per language for exact locations, no stored index (D-041) |
| Unattended runs | done: auto mode and the user's word, no special mechanism (D-049) |
| Deploy | per project: each project makes its own skill |
| Install and update | built, and installed in one real project (life-tracker, its PR 133), where it worked but for one bug, fixed; update not yet tried on a real project: a personal skill clones this repo and follows `setup/SETUP.md`; a script copies what `setup/manifest.json` ships, and updates merge three ways with a generated changelog (D-069 to D-071) |

More stages may be added as the research goes on.

## Next steps
- The user brings research for the next stage. A new stage is planned with plan-feature (golden rule 6); a change to a decision follows golden rules 1 and 5 (D-075).
- Test the workflow in life-tracker, where it is installed (the user's choice, 2026-11-18, instead of a throwaway project): a verify setup for a web app (Playwright) and a mobile app; a language server: does Claude use the LSP tool only for exact locations, and how many tokens does it save (D-041)? Plan one feature with plan-feature: can a new session build from the plan page alone? Do subagents and sessions get the model and effort the table gives, skills' agents included, and does a session started from another one give build steps, checks and reviews to subagents (D-077, D-083)? Run one update there with the install-workflow personal skill: does it remove the old hooks, log and archive (D-069 to D-071, D-078)?
- Remove `drop_dead_hooks` from `setup/setup.py` once every installed project has been updated past it.

## Open questions
- None.
