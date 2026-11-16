---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-11-16
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: `docs/kb/` with product and domain knowledge, maintain-kb, and the KB reminder hook |
| Capturing repeatable work as skills | done: make-skill (first used to build maintain-kb) |
| Clean project and hand-off readiness | done: golden rules in `CLAUDE.md`, one-way conventions, audit-project (D-017). Automatic enforcement waits for the testing, review and CI stages |
| Missing capabilities (find or build a tool) | done: golden rule 3 and find-or-build-tool (D-016) |
| Token and usage optimization | principle adopted (D-004); dedicated research not started |
| Requirements and spec | not started |
| Planning | not started |
| Implementation | not started |
| Testing and verification | not started |
| Code review | not started |
| CI and PRs | not started |
| Deploy | not started |
| Parallel agents and sessions | not started |

More stages may be added as the research goes on.

## Next steps
- Run audit-project on this repo (the stages finished so far have not been audited).
- The user brings research for the next stage.
- Once several stages exist, test the workflow on a throwaway project.

## Open questions
- How to package everything as the setup skill (D-002). To be decided near the end of the project. It must also install the golden rules into the target project's `CLAUDE.md`, plus audit-project and find-or-build-tool, and run audit-project before maintain-kb init in an existing codebase.
