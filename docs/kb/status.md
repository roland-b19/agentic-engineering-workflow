---
summary: Roadmap of workflow stages and their status, next steps, and open questions.
last_verified: 2026-11-16
---

# Status

## Workflow stages
| Stage | Status |
|---|---|
| Memory and context (knowledge base) | done: `docs/kb/` with product and domain knowledge, maintain-kb, and the KB reminder hook |
| Capturing repeatable work as skills | done: make-skill |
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
- The user brings research for the next stage.
- Once several stages exist, test the workflow on a throwaway project.

## Open questions
- How to package everything as the setup skill (D-002). To be decided near the end of the project. Until it exists, everything lives in this repo as project-level files. Known requirements:
  - install every skill into the target project's `.claude/skills/`, so each project can adapt its copies (D-015)
  - install the golden rules into the target project's `CLAUDE.md`
  - in an existing codebase, run audit-project before maintain-kb init
  - add `!.claude/` to the target's `.gitignore` when the user's global git ignore excludes `.claude/` (conventions gotcha)
