# claude-code-setup — knowledge base

A portable, project-agnostic agentic engineering workflow for Claude Code: rules, skills and a knowledge base that Claude follows automatically, end to end, in any coding project.

## Current state
Foundation phase, cut to its core (D-078): the knowledge base (maintain-kb), planning (plan-feature, D-043, D-044, D-047, D-081), testing (verify, D-079), PRs and CI (merge-branch, D-029, D-051) with one `/code-review medium` before each PR (D-080), live code search with language servers (D-041), and a model and effort for each subagent and new session from the table in `CLAUDE.md`, with sessions handing other models' work to subagents (D-077, D-083). Settled: unattended runs use auto mode and the user's word (D-049). Built and installed in one real project, update not yet tried there: the installer, a personal skill that installs and updates the workflow in other projects from this repo (D-069 to D-071). Details: [status](status.md).

## Pages
- [domain](domain.md) — what the workflow is and for whom, plus the Claude Code behaviour every design depends on
- [architecture](architecture.md) — how the workflow is built from Claude Code mechanisms, and where each piece lives
- decisions (D-NNN), with reasons and rejected alternatives, by area: [foundation](decisions/foundation.md), [knowledge base](decisions/knowledge-base.md), [skills and tools](decisions/skills-and-tools.md), [git and PRs](decisions/git-and-prs.md), [quality](decisions/quality.md) and [planning](decisions/planning.md)
- [conventions](conventions.md) — how we work together, and design principles for workflow pieces
- [status](status.md) — roadmap of workflow stages, next steps, open questions
