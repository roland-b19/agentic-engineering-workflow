# claude-code-setup — knowledge base

A portable, project-agnostic agentic engineering workflow for Claude Code: rules, skills, hooks and a knowledge base that Claude follows automatically, end to end, in any coding project.

## Current state
Foundation phase. Done: the knowledge base, make-skill, find-or-build-tool, audit-project (last run: the end of the parallel sessions stage), CI and PRs with merge-branch, testing with verify, live code search with language servers (D-041), live KB search (D-042), planning with plan-feature (D-043, D-044, D-046, D-047, D-074), code review with review-change (D-051 to D-059), and parallel sessions, a plan's parts run as sessions and merged in order (D-048, D-060 to D-068; not yet tried on a real plan). Settled: unattended runs use auto mode and the user's word; requirements, spec and deploy are per project (D-049, D-050). In planning: model and effort per subagent and session (D-077), and the workflow cut to its core for speed: no hooks, no review-change, no parallel-session parts, no find-or-build-tool, audit-project, make-skill, KB search or per-change log (D-078 to D-081). Built and installed in one real project, update not yet tried there: the installer, a personal skill that installs and updates the workflow in other projects from this repo (D-069 to D-072). Details: [status](status.md).

## Pages
- [domain](domain.md) — what the workflow is and for whom, plus the Claude Code behaviour every design depends on
- [architecture](architecture.md) — how the workflow is built from Claude Code mechanisms, and where each piece lives
- decisions (D-NNN), with reasons and rejected alternatives, by area: [foundation](decisions/foundation.md), [knowledge base](decisions/knowledge-base.md), [skills and tools](decisions/skills-and-tools.md), [git and PRs](decisions/git-and-prs.md), [quality](decisions/quality.md) and [planning](decisions/planning.md)
- [conventions](conventions.md) — how we work together, and design principles for workflow pieces
- [status](status.md) — roadmap of workflow stages, next steps, open questions

## History
Session logs: `log/YYYY-MM.md` (newest: 2026-11). Superseded and removed content: `archive/`.
