# claude-code-setup

## Golden rules
1. **One way to do each thing.** Before writing code, find how this project already does it (KB conventions first, then the code) and do it the same way. If you find two or more ways, ask the user which one wins before writing the code. To change a pattern, propose it to the user first, then migrate every usage in the same change. If that would touch more than 20 files, ask whether to migrate now or track it: mark the old pattern deprecated in the KB conventions, list its remaining usages in the KB status, and never use it in new code.
2. **Leave nothing dead.** Every change removes the code, files, dependencies, config, comments and docs it made unused. Prove it unused by searching every kind of reference (string lookups, reflection, config, routes, templates, build and CI scripts, public APIs), not only imports.
3. **Never stop at "I can't".** When the current tools, access or skills can't do something, run the find-or-build-tool skill.
4. **Done means hand-off ready.** The checks on the KB conventions page pass, and a new agent with no chat history could continue from the repo alone. Then open the change's pull request with the merge-branch skill, without asking, and get CI green. Never commit to or push the default branch, never force-push without the user's OK, and merge only as merge-branch allows. When a feature or roadmap stage is finished, run the audit-project skill.
5. **Update as you go, never later.** When a change makes a rule, skill, KB page, convention, test or doc wrong or incomplete, update it right away, in the same change. Changing a rule or a convention needs the user's OK first.
6. **New features start with a plan, in a new session.** A new feature is a change that adds or changes what the product or workflow does and needs a design choice or decision the user hasn't made yet. Bug fixes, small tweaks and follow-ups to the current work are not. Offer a new session with a short brief (the feature and the KB pages to read); if the user says to do it here, do it in this session. The session that builds the feature first plans and designs it with the user and records the agreed design in the KB (choices in decisions, the plan in status).

## Knowledge base
@docs/kb/INDEX.md

- `docs/kb/` is this project's memory. Before working on an area, read the page the index points to. When it points to none, find one with `python3 .claude/skills/maintain-kb/scripts/kb_search.py <words>`.
- Code wins: if the KB contradicts the code, fix the KB right away.
- Project facts go in the KB via the maintain-kb skill, never in auto memory.
