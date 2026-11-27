---
summary: Decisions on the knowledge base: where it lives, its rules, its hooks, search and archiving.
last_verified: 2026-11-17
---

# Decisions: Knowledge base

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-005: The knowledge base is an in-repo markdown wiki in `docs/kb/` (2026-11-16)
- **Why:** it is readable, git-tracked and reviewable, needs no infrastructure, and is the cheapest option per session (only INDEX is always loaded). It also matches how Claude Code already finds things, with grep and file reads. This is the LLM Wiki pattern (Karpathy).
- **Rejected:** built-in auto memory alone (stored outside the repo, not reviewable, index capped at ~200 lines, no structure). Vector or auto-capture memory such as claude-mem (background token cost, opaque storage, outdated facts resurface, extra infrastructure).
- **Status:** active

## D-006: Adopt the KB anti-drift and scaling rules (2026-11-16)
- **Why:** keep the KB accurate and small so nothing is lost and nothing goes stale. The rules: store the why, not the what; one home per fact; state pages describe the present; delete what is obsolete, git history keeps it (D-082); code wins; size caps; edit rather than rewrite. They live in the maintain-kb skill, their one home.
- **Rejected:** an append-only KB with no structure (it bloats and contradicts itself).
- **Status:** active

## D-007: One maintain-kb skill covering init, update and lint (2026-11-16)
- **Why:** only one skill description is loaded per session, and the rarely used operations (init, lint) sit in `references/`, which load only when needed.
- **Rejected:** three separate skills (three descriptions loaded in every session).
- **Status:** active

## D-011: The KB holds product and domain knowledge in `domain.md` (2026-11-16)
- **Why:** the KB is the second brain for everything an engineer keeps in their head that the code doesn't show: product, specs, domain rules, terms, config values and their reasons, not only architecture and decisions. One page to start, split by subtopic when it grows (rule 6).
- **Rejected:** separate product and domain pages from day one (more always-indexed entries before there is content to fill them).
- **Status:** active

## D-014: One KB, in the repo; no local-only section, no project facts in auto memory (2026-11-16)
- **Why:** a second home for project facts breaks the one-home rule, so Claude's auto memory only points to the KB. Facts drift between the two, and the local half is missing on other machines, in cloud sessions and in CI. Personal notes already have built-in homes: `CLAUDE.local.md` (one project, gitignored) and `~/.claude/CLAUDE.md` (all projects). Secrets never go in either; they belong in env files or a secrets manager.
- **Rejected:** a gitignored `docs/kb/local/` section (drift, guessing where a fact goes). A KB outside the repo (not versioned with the code, so `covers` checks break, and other clones don't get it). A separate KB repo, unless knowledge is shared across many repos.
- **Status:** active


## D-059: Decisions live on one page per area (2026-11-17)
- **Why:** `decisions.md` was at 230 of its 250 lines with nine decisions to come (maintain-kb rule 6). The areas: foundation, knowledge base, skills and tools, git and PRs, quality, planning; a new area gets a new page. Numbers stay unique across pages. kb_check and merge-branch's renumber script read every page in `decisions/` plus `archive/decisions.md`. Their read of a lone `decisions.md`, kept so a branch made before the split renumbered right, was dropped on 2026-11-17 once no such branch was left.
- **Rejected:** a separate session for the split first (it blocks this stage, and the split is mechanical). Splitting by number range (readers look for an area, not a number). Compacting old entries (rule 4: never delete knowledge).
- **Status:** active

## D-082: Obsolete KB content is deleted, not archived; git history keeps it (2026-11-27)
- **Why:** the user wants nothing old or unused left, in this repo or in installed projects. A superseded or obsolete decision, a finished plan page and a removed fact are deleted; the decision that replaces one names it ("supersedes D-NNN"), and `git log` keeps the text. A new decision takes the next number after the highest `D-NNN` any decisions page names, so a deleted number is never reused. Supersedes D-039 (archive decisions that no longer apply). Installed projects drop their `docs/kb/archive/` and `docs/kb/log/` on their next update.
- **Rejected:** keeping `archive/decisions.md` so rejected alternatives stay searchable (old text in every grep; the active decisions keep their own rejected lists). Moving the log into the archive (it would stay as old content).
- **Status:** active
