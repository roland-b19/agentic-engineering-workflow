# Lint: keep the KB accurate and lean

Run a lint when the user asks for one, on the first update of a new month (the check script flags the past month as needing a rollup), or when the check reports 5 or more warnings. Nothing is deleted; anything removed moves to `archive/`.

1. **Mechanical checks.** Run `python3 .claude/skills/maintain-kb/scripts/kb_check.py docs/kb` and fix every ERROR: a missing INDEX, broken links, pages not reachable from INDEX, missing or malformed frontmatter, INDEX or a page over its cap, a decision number used twice (renumber one, as merge-branch does), and leftover merge conflict markers.
2. **Stale pages** are flagged because their covered code changed or they were verified long ago. Read the page and the code it covers, fix what's wrong, and set `last_verified`. If more than 3 pages are stale, have a subagent verify them against the code and apply its findings, so the code reads stay out of this context.
3. **Contradictions and duplicates.** Using the INDEX summaries, open the pages whose topics overlap. Keep each fact in one home and replace the copies with links.
4. **Bloat.**
   - Move obsolete content to `archive/<page>.md` under a dated heading.
   - Split pages over 250 lines by subtopic.
   - If INDEX is over 55 lines, group its entries into section index pages (rule 6).
5. **Decisions.** Move superseded entries from `decisions.md` to `archive/decisions.md`, keeping their "superseded by" marker.
6. **Log rollup.** For each past month the script flags, add a `## Summary` section at the top of that month's file with 3–5 bullets: the main outcomes and the decisions by ID. The entries stay below it.
7. Re-run the script until there are 0 errors, then report what changed in 3–5 lines.
