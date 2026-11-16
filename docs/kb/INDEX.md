# claude-code-setup — knowledge base

A portable, project-agnostic agentic engineering workflow for Claude Code: rules, skills, hooks and a knowledge base that Claude follows automatically, end to end, in any coding project. The user builds it up from articles and from studying experienced engineers.

## Current state
Foundation phase. Built so far: golden rules in `CLAUDE.md`, `/make-skill`, `/find-or-build-tool`, `/audit-project` (last run at the end of the CI and PRs stage), this knowledge base with `/maintain-kb` and its reminder hook, and parallel sessions in git worktrees. Every change reaches main through a GitHub pull request with CI, using `/merge-branch` (D-026–D-030). Testing: committed tests are the gate, run by `/verify` in tiers, with a Stop hook that runs the one check command and a default tool set per stack (D-033–D-036). Next: define the remaining workflow stages one at a time, each in a new session (golden rule 6), starting with research for the next stage. Details: [status](status.md).

## Pages
- [domain](domain.md) — what the workflow is and for whom, plus the Claude Code behaviour every design depends on
- [architecture](architecture.md) — how the workflow is built from Claude Code mechanisms, and where each piece lives
- [decisions](decisions.md) — active decisions (D-NNN) with reasons and rejected alternatives
- [conventions](conventions.md) — how we work together, and design principles for workflow pieces
- [status](status.md) — roadmap of workflow stages, next steps, open questions

## History
Session logs: `log/YYYY-MM.md` (newest: 2026-11). Superseded and removed content: `archive/`.
