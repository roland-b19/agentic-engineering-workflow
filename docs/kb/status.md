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

## Open questions
- How to test the workflow itself, for example on a throwaway project.
- Where skills should live for cross-project use before the setup skill exists (project folder or `~/.claude/skills/`).
- How to package everything as the setup skill (D-002).
- Whether to add a gitignored, local-only KB section for personal notes. Recommended against for project facts (answered 2026-11-16); waiting on the user.
- The KB reminder hook has only been pipe-tested. Confirm it fires in a real session after a compaction and after a session end.
