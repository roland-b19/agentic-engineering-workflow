---
summary: Decisions on the workflow's foundations: mechanisms, principles, packaging, how rules change, and which stages stay per project.
last_verified: 2026-11-17
---

# Decisions: Foundation

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`.

## D-001: Build the workflow from native Claude Code mechanisms (2026-11-16)
- **Why:** `CLAUDE.md`, skills, hooks and settings load automatically, so Claude follows the workflow without being told to.
- **Rejected:** a standalone guide Claude is pointed at (it isn't followed automatically and has to be re-read).
- **Status:** active

## D-002: Package the workflow as a setup skill later (2026-11-16)
- **Why:** one simple install into any new project, adapted to its stack.
- **Rejected:** copying files by hand (error-prone, and copies drift apart).
- **Status:** active

## D-003: Clear rules, not rigid gates; process scales with task size (2026-11-16)
- **Why:** the user wants a set of rules Claude follows without the workflow being too strict. A one-line fix shouldn't go through feature-sized ceremony.
- **Rejected:** strict mandatory gates for every task (too heavy for small tasks).
- **Status:** active

## D-004: Token efficiency is a design principle for every stage (2026-11-16)
- **Why:** everything loaded costs tokens on every turn, and too much context degrades quality. So: minimal always-loaded context, progressive disclosure (load detail only when needed), and scripts for mechanical steps. The user explicitly wants usage optimized to the max.
- **Rejected:** loading everything up front ("more context is always better").
- **Status:** active

## D-012: `CLAUDE.md` stays minimal: only always-needed rules plus the KB import (2026-11-16)
- **Why:** it loads in every session, so every line costs tokens on every turn and dilutes the rules that matter. The test for a line is whether Claude needs it in almost every session and would get it wrong without it; make-skill and maintain-kb init apply it.
- **Rejected:** putting project facts or procedures in `CLAUDE.md` (they belong in the KB or a skill and load on demand).
- **Status:** active

## D-019: Installed projects get workflow changes through a versioned update mode in the setup skill (2026-11-16)
- **Why:** agentic engineering keeps changing, so the workflow will too. Each project has its own copy of the skills (D-015), so a change made here doesn't reach it. This repo gets a version number and a changelog, the setup skill records which version it installed in the target project, and its update mode shows what changed since that version and merges it in, keeping the project's own adaptations. The user will use the workflow in other projects only once it's finished, so this is built together with the setup skill, not before.
- **Rejected:** linking projects to this repo's skills (D-015). Re-running setup to copy everything again (overwrites each project's adaptations, and nothing records what changed).
- **Status:** active

## D-021: Rules and knowledge are updated in the same change that makes them wrong (2026-11-16)
- **Why:** anything updated "later" drifts, and the next agent copies the drift. Golden rule 5 makes every change update the rules, skills, KB pages, conventions, tests and docs it made wrong or incomplete, right away. The maintain-kb Update now runs right after such a change instead of at the end of the task. The KB reminder hook and the milestone audit stay as safety nets that catch what slips through.
- **Rejected:** a Stop hook that checks after every turn (it can't tell a change that needs a KB update from one that doesn't, so it would nag and cost tokens on most turns). Updating at the end of the task (details are lost and drift builds up in between).
- **Status:** active

## D-049: Long unattended runs use auto mode and the user's word, with no special mechanism (2026-11-17)
- **Why:** the user runs Claude Code in auto mode and says when they will be away or asleep. From that message until they are back, Claude doesn't wait, ask questions or ask permission: at each choice it takes the option it would recommend, keeps going, and lists the choices it made in the PR body and the KB log so the user can check them on return. The user's away message can also allow what normally needs their word, such as merging. The safety limits still hold: Claude never pushes the default branch or force-pushes, and anything the session's rules forbid stays forbidden.
- **Rejected:** a dedicated mechanism such as hooks that answer prompts or keep Claude working (the user sees no need; auto mode plus the message is enough). Bypass-permissions mode (it removes the safety checks auto mode keeps).
- **Status:** active

## D-050: Requirements, spec and deploy are per project; implementation needs no stage of its own (2026-11-17)
- **Why:** how a project gathers requirements, writes its spec and deploys depends on the product and its hosting, so a generic version would be a guess. Each project builds its own skill with make-skill when it needs one. Implementation starts only once planning has produced a complete, good-quality plan, and the existing pieces already cover it: the golden rules, verify, the reviews and the PR.
- **Rejected:** a generic deploy skill or requirements template in the workflow (every project differs). An implementation stage with its own rules (nothing to add beyond planning).
- **Status:** active
