---
summary: How the workflow is assembled from native Claude Code mechanisms, and where each piece lives.
covers: CLAUDE.md, .claude/**
last_verified: 2026-11-16
---

# Architecture

## Building blocks
The workflow is built from Claude Code's own mechanisms, so Claude follows it automatically (D-001). Each kind of guidance goes to the cheapest mechanism that works (D-004, D-008):

| Mechanism | Holds | Token cost |
|---|---|---|
| `CLAUDE.md` | short always-on rules, plus the import of the KB index | every session, so keep it minimal |
| Skills (`.claude/skills/<name>/`) | multi-step procedures | the description every session; the body only when the skill runs |
| Hooks (`.claude/settings.json`) | deterministic "every time X, do Y" behaviour | none, unless a hook prints context for Claude |
| Knowledge base (`docs/kb/`) | project memory: product and domain, decisions, state, history | INDEX every session; other pages on demand |

## Repo layout
- `CLAUDE.md` holds the four golden rules (D-016, D-017), imports `docs/kb/INDEX.md` and holds the KB rules. The setup skill will install the same golden rules into every target project.
- `.claude/skills/make-skill/` turns a procedure from the conversation into a skill, or decides it belongs in `CLAUDE.md` or a hook instead.
- `.claude/skills/maintain-kb/` handles the KB's init, update and lint operations. `scripts/kb_check.py` runs the mechanical checks, `scripts/kb_hook.py` is the KB reminder hook (D-010), and `assets/` holds the page templates and the hook settings that init installs.
- `.claude/skills/find-or-build-tool/` finds an existing tool or proposes one to build when a capability is missing (D-016).
- `.claude/skills/audit-project/` finds dead code, competing patterns, deprecated leftovers and KB drift, and cleans up what the user approves. It runs at the end of each feature or roadmap stage, and before maintain-kb init in an existing codebase (D-017). It marks where it stopped with an `Audit clean at <commit>` line in the log.
- `tools/<name>/` and `.mcp.json` will hold tools built by find-or-build-tool. None exist yet.
- `.claude/settings.json` wires `kb_hook.py` to PreCompact, SessionStart and SessionEnd. The hook leaves its session-end marker, `kb-pending.json`, next to the transcripts in `~/.claude/projects/<project>/`, so nothing is written to the repo.
- `docs/kb/` is this knowledge base.

## Distribution (planned)
The workflow will be packaged as a setup skill that installs it into any new project (D-002). Skills are always installed per project, so each project can adapt its copies (D-015). Until the setup skill exists, everything lives in this repo as project-level files.
