# claude-code-setup — knowledge base

A portable, project-agnostic agentic engineering workflow for Claude Code: rules, skills, hooks and a knowledge base that Claude follows automatically, end to end, in any coding project.

## Current state
Foundation phase. Done: the knowledge base, make-skill, find-or-build-tool, audit-project (last run: the lean audit), CI and PRs with merge-branch, testing with verify, change-decision for changing the workflow, live code search with language servers (D-041), live KB search (D-042), and planning with plan-feature (D-043 to D-047). Settled: unattended runs use auto mode and the user's word; requirements, spec and deploy are per project (D-049, D-050). Started: code review, in its own session; parallel sessions (guard rails: every writer in its own worktree, enforced by hooks, D-048). Details: [status](status.md).

## Pages
- [domain](domain.md) — what the workflow is and for whom, plus the Claude Code behaviour every design depends on
- [architecture](architecture.md) — how the workflow is built from Claude Code mechanisms, and where each piece lives
- [decisions](decisions.md) — active decisions (D-NNN) with reasons and rejected alternatives
- [conventions](conventions.md) — how we work together, and design principles for workflow pieces
- [status](status.md) — roadmap of workflow stages, next steps, open questions

## History
Session logs: `log/YYYY-MM.md` (newest: 2026-11). Superseded and removed content: `archive/`.
