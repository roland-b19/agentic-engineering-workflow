# claude-code-setup — knowledge base

A portable, project-agnostic agentic engineering workflow for Claude Code: rules, skills and a knowledge base that Claude follows automatically, end to end, in any coding project.

## Current state
Foundation phase, cut to its core: the knowledge base, planning, testing, PRs and CI, and a model and effort for each subagent and session. Built and installed in one real project, update not yet tried there; details in [status](status.md).

## Pages
- [domain](domain.md) — what the workflow is and for whom, plus the Claude Code behaviour every design depends on
- [architecture](architecture.md) — how the workflow is built from Claude Code mechanisms, and where each piece lives
- decisions (D-NNN), with reasons and rejected alternatives, by area: [foundation](decisions/foundation.md), [knowledge base](decisions/knowledge-base.md), [skills and tools](decisions/skills-and-tools.md), [git and PRs](decisions/git-and-prs.md), [quality](decisions/quality.md) and [planning](decisions/planning.md)
- [conventions](conventions.md) — how we work together, and design principles for workflow pieces
- [status](status.md) — roadmap of workflow stages, next steps, open questions
