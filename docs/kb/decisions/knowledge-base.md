---
summary: Decisions on the knowledge base: where it lives, its rules, its hooks, search and archiving.
last_verified: 2026-11-17
---

# Decisions: Knowledge base

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`.

## D-005: The knowledge base is an in-repo markdown wiki in `docs/kb/` (2026-11-16)
- **Why:** it is readable, git-tracked and reviewable, needs no infrastructure, and is the cheapest option per session (only INDEX is always loaded). It also matches how Claude Code already finds things, with grep and file reads. This is the LLM Wiki pattern (Karpathy).
- **Rejected:** built-in auto memory alone (stored outside the repo, not reviewable, index capped at ~200 lines, no structure). Vector or auto-capture memory such as claude-mem (background token cost, opaque storage, outdated facts resurface, extra infrastructure).
- **Revisit:** done: a live search over the same files, for KBs that outgrow INDEX plus grep (D-042).
- **Status:** active

## D-006: Adopt the KB anti-drift and scaling rules (2026-11-16)
- **Why:** keep the KB accurate and small so nothing is lost and nothing goes stale. The rules: store the why, not the what; one home per fact; state pages describe the present; never delete (archive instead); code wins; size caps; edit rather than rewrite. They live in the maintain-kb skill, their one home.
- **Rejected:** an append-only KB with no structure (it bloats and contradicts itself).
- **Status:** active

## D-007: One maintain-kb skill covering init, update and lint (2026-11-16)
- **Why:** only one skill description is loaded per session, and the rarely used operations (init, lint) sit in `references/`, which load only when needed.
- **Rejected:** three separate skills (three descriptions loaded in every session).
- **Status:** active

## D-010: Remind about KB updates with one hook script on PreCompact, SessionStart and SessionEnd (2026-11-16)
- **Why:** facts discussed but never written down are lost at compaction or session end. PreCompact output steers the summary to keep KB-worthy facts. SessionStart after a compaction asks for an Update while the full transcript still exists. SessionEnd leaves a marker that the next SessionStart turns into an offer. The script stays silent, costing no tokens, unless there is unrecorded work.
- **Rejected:** a Stop hook (it fires after every turn: too noisy). Relying on the user to remember (the gap this closes).
- **Status:** active

## D-011: The KB holds product and domain knowledge in `domain.md` (2026-11-16)
- **Why:** the KB is the second brain for everything an engineer keeps in their head that the code doesn't show: product, specs, domain rules, terms, config values and their reasons, not only architecture and decisions. One page to start, split by subtopic when it grows (rule 6).
- **Rejected:** separate product and domain pages from day one (more always-indexed entries before there is content to fill them).
- **Status:** active

## D-014: One KB, in the repo; no local-only section, no project facts in auto memory (2026-11-16)
- **Why:** a second home for project facts breaks the one-home rule, so Claude's auto memory only points to the KB. Facts drift between the two, and the local half is missing on other machines, in cloud sessions and in CI. Personal notes already have built-in homes: `CLAUDE.local.md` (one project, gitignored) and `~/.claude/CLAUDE.md` (all projects). Secrets never go in either; they belong in env files or a secrets manager.
- **Rejected:** a gitignored `docs/kb/local/` section (drift, guessing where a fact goes). A KB outside the repo (not versioned with the code, so `covers` checks break, and other clones don't get it). A separate KB repo, unless knowledge is shared across many repos.
- **Status:** active

## D-039: Decisions that no longer apply are archived, even when nothing supersedes them (2026-11-16)
- **Why:** an active decision that is done, obsolete or folded into another still loads with the decisions page and reads as a live rule. It moves to `archive/decisions.md` with a Status line saying why, so its history stays. First applied in the lean audit: D-009 merged into D-014, D-013 and D-018 obsolete.
- **Rejected:** archiving only superseded decisions (dead entries pile up on the active page).
- **Status:** active

## D-042: The KB is searched by a live ranking script; no stored search index (2026-11-17)
- **Why:** the user's future projects are huge, and at hundreds of pages INDEX plus grep breaks down: grep returns dozens of unranked hits, and the index grows levels to read (D-005's Revisit). maintain-kb's `kb_search.py` reads every page when it runs and ranks its `##` sections with BM25, printing the top 5 with their best matching lines, about 10 lines (D-004). It is never out of date and needs no refresh, the user's hard constraint (as for code in D-041). Measured with the standard library only: about 0.5 s for 300 pages and under 2 s for 1,000 pages of 200 lines. One way to find a KB fact: INDEX first, then the search when INDEX names no page. The rule is a line in the KB section of `CLAUDE.md`, so every session follows it. Grep only lists every occurrence of an exact string. INDEX keeps its cap and section index pages (maintain-kb rule 6).
- **Rejected:** a SQLite FTS5 index rebuilt automatically when a page changes (still a stored copy with more code, FTS5 is missing from some Python builds, and its speed pays only at many thousands of pages). Section indexes plus grep, with no tool (unranked hits, and several index levels per lookup). Vector or embedding search (D-005: infrastructure, plus a model to install or pay for). The rule on the conventions page only (that page isn't loaded every session, so grep would stay the habit).
- **Status:** active

## D-059: Decisions live on one page per area (2026-11-17)
- **Why:** `decisions.md` was at 230 of its 250 lines with nine decisions to come (maintain-kb rule 6). The areas: foundation, knowledge base, skills and tools, git and PRs, quality, planning; a new area gets a new page. Numbers stay unique across pages. kb_check and merge-branch's renumber script read every page in `decisions/` plus `archive/decisions.md`. Their read of a lone `decisions.md`, kept so a branch made before the split renumbered right, was dropped on 2026-11-17 once no such branch was left.
- **Rejected:** a separate session for the split first (it blocks this stage, and the split is mechanical). Splitting by number range (readers look for an area, not a number). Compacting old entries (rule 4: never delete knowledge).
- **Status:** active

## D-076: Short log bullets, and no staleness warning for uncommitted work (2026-11-17)
- **Why:** this repo's log reached 40 KB in a month, with bullets up to 690 characters that repeat the decisions and PRs. Each bullet is now one line of at most 200 characters, and kb_check warns on longer ones in the newest entry only, so history stays as written. kb_check no longer warns that covered code has uncommitted changes: that is every change in progress, so the warning was noise that taught agents to skip warnings; once committed after `last_verified`, the code is still flagged.
- **Rejected:** a log entry per PR in the PR body only (the KB must stand without GitHub). Checking every entry (it would rewrite history). Keeping the uncommitted warning (no case it catches that the commit check misses for long).
- **Status:** active
