---
summary: Active project decisions with their reasons and rejected alternatives.
last_verified: 2026-11-16
---

# Decisions

Newest at the bottom. Superseded decisions move to `archive/decisions.md`.

<!-- Entry format:
## D-001: <decision> (<YYYY-MM-DD>)
- **Why:** <reason>
- **Rejected:** <alternative> (<why not>)
- **Status:** active
-->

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

## D-005: The knowledge base is an in-repo markdown wiki in `docs/kb/` (2026-11-16)
- **Why:** it is readable, git-tracked and reviewable, needs no infrastructure, and is the cheapest option per session (only INDEX is always loaded). It also matches how Claude Code already finds things, with grep and file reads. This is the LLM Wiki pattern (Karpathy).
- **Rejected:** built-in auto memory alone (stored outside the repo, not reviewable, index capped at ~200 lines, no structure). Vector or auto-capture memory such as claude-mem (background token cost, opaque storage, outdated facts resurface, extra infrastructure).
- **Revisit:** add a search index on top of the same files if the KB outgrows INDEX plus grep (hundreds of pages).
- **Status:** active

## D-006: Adopt the KB anti-drift and scaling rules (2026-11-16)
- **Why:** keep the KB accurate and small so nothing is lost and nothing goes stale. The rules: store the why, not the what; one home per fact; state pages describe the present; never delete (archive instead); code wins; size caps; edit rather than rewrite. They live in the maintain-kb skill, their one home.
- **Rejected:** an append-only KB with no structure (it bloats and contradicts itself).
- **Status:** active

## D-007: One maintain-kb skill covering init, update and lint (2026-11-16)
- **Why:** only one skill description is loaded per session, and the rarely used operations (init, lint) sit in `references/`, which load only when needed.
- **Rejected:** three separate skills (three descriptions loaded in every session).
- **Status:** active

## D-008: Capture repeatable work with `/make-skill`, which first picks the right mechanism (2026-11-16)
- **Why:** a one-line rule belongs in `CLAUDE.md`, deterministic automation belongs in a hook, and only multi-step procedures become skills. Choosing first keeps context lean.
- **Rejected:** making every repeated thing a skill.
- **Status:** active

## D-009: Claude's auto memory holds no project facts; the KB is the single source (2026-11-16)
- **Why:** one home per fact. Auto memory now only points to the KB.
- **Status:** active

## D-010: Remind about KB updates with one hook script on PreCompact, SessionStart and SessionEnd (2026-11-16)
- **Why:** facts discussed but never written down are lost at compaction or session end. PreCompact output steers the summary to keep KB-worthy facts. SessionStart after a compaction asks for an Update while the full transcript still exists. SessionEnd leaves a marker that the next SessionStart turns into an offer. The script stays silent, costing no tokens, unless there is unrecorded work.
- **Rejected:** a Stop hook (it fires after every turn: too noisy). Relying on the user to remember (the gap this closes).
- **Status:** active

## D-011: The KB holds product and domain knowledge in `domain.md` (2026-11-16)
- **Why:** the KB is the second brain for everything an engineer keeps in their head that the code doesn't show: product, specs, domain rules, terms, config values and their reasons, not only architecture and decisions. One page to start, split by subtopic when it grows (rule 6).
- **Rejected:** separate product and domain pages from day one (more always-indexed entries before there is content to fill them).
- **Status:** active

## D-012: `CLAUDE.md` stays minimal: only always-needed rules plus the KB import (2026-11-16)
- **Why:** it loads in every session, so every line costs tokens on every turn and dilutes the rules that matter. The test for a line is whether Claude needs it in almost every session and would get it wrong without it. Enforced in make-skill step 1 and maintain-kb init.
- **Rejected:** putting project facts or procedures in `CLAUDE.md` (they belong in the KB or a skill and load on demand).
- **Status:** active

## D-013: The project is a private GitHub repo (2026-11-16)
- **Why:** history and review for every workflow change, and git is what lets the KB check flag stale pages through `covers`.
- **Status:** active
