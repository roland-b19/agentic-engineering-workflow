---
summary: How we work together, the project's one way to do each job, and its gotchas.
last_verified: <YYYY-MM-DD>
---

# Conventions

## Working together
<The user's working preferences: how they want options presented, what needs their word first.>

## One way to do each job
<One bullet per job: the project's one way to do it (golden rule 1).>
- **Planning a feature:** the plan-feature skill, before any building.
- **Finding code:** plain search (Grep, Glob, reads) for ideas and areas, starting from the KB architecture page. Where a language server plugin is installed, use the LSP tool only when an exact location is needed: a definition, every caller or reference before changing or removing something, or the exact line to edit; never to browse. Its automatic error reports stay on. No stored code indexes.
- **Finding KB facts:** INDEX first; when it names no page, the KB search (maintain-kb SKILL.md, Search), then read the sections it points to. Grep only to list every occurrence of an exact string, such as a decision's usages.
- **Checks:** the verify skill has run at the change's tier, <the one check command> passes, and /simplify and /code-review have run on the change; fix each finding or list it in the PR. Changes to docs or the KB only skip /simplify and /code-review.
- **Merge on green:** off

Deprecated patterns: none.

## Gotchas
<Traps a new agent would fall into, each with what to do instead.>
