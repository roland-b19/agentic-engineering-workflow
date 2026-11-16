# claude-code-setup

## Golden rules
1. **One way to do each thing.** Before writing code, find how this project already does it (KB conventions first, then the code) and do it the same way. If you find two or more ways, ask the user which one wins before writing the code. To change a pattern, propose it to the user first. Once agreed, migrate every usage in the same change. If the migration would touch more than 20 files, ask the user whether to migrate now or track it; to track it, mark the old pattern deprecated in the KB conventions, list its remaining usages in the KB status, and never use it in new code.
2. **Leave nothing dead.** Every change removes the code, files, dependencies, config, comments and docs it made unused, after searching for every kind of reference (strings, config, scripts, public APIs), not only imports.
3. **Never stop at "I can't".** When the current tools, access or skills can't do something, run the find-or-build-tool skill.
4. **Done means hand-off ready.** The checks on the KB conventions page pass, nothing dead is left, every new fact or decision is in the KB, and a new agent with no chat history could continue from the repo alone. When a feature or roadmap stage is finished, run the audit-project skill.

## Knowledge base
@docs/kb/INDEX.md

- `docs/kb/` is this project's memory. Before working on an area, read the page the index points to.
- Code wins: if the KB contradicts the code, fix the KB right away.
- Project facts go in the KB via the maintain-kb skill, never in auto memory.
