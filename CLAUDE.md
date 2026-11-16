# claude-code-setup

## Golden rules
1. **One way to do each thing.** Before writing code, find how this project already does it (KB conventions first, then the code) and do it the same way. If you find two or more ways, ask the user which one wins before writing the code. To change a pattern, propose it to the user first. Once agreed, migrate every usage in the same change. If the migration would touch more than 20 files, ask the user whether to migrate now or track it; to track it, mark the old pattern deprecated in the KB conventions, list its remaining usages in the KB status, and never use it in new code.
2. **Leave nothing dead.** Every change removes the code, files, dependencies, config, comments and docs it made unused, after proving it unused with the reference search in audit-project step 3, not only an import search.
3. **Never stop at "I can't".** When the current tools, access or skills can't do something, run the find-or-build-tool skill.
4. **Done means hand-off ready.** The checks on the KB conventions page pass, nothing dead is left, every new fact or decision is in the KB, and a new agent with no chat history could continue from the repo alone. The change is then in an open pull request with CI green: commit, push its branch and open the PR without asking, using the merge-branch skill; never commit to or push the default branch, never force-push without the user's OK, and merge only when the user says so or the KB conventions allow merging on green. When a feature or roadmap stage is finished, run the audit-project skill.
5. **Update as you go, never later.** When a change makes a rule, skill, KB page, convention, test or doc wrong or incomplete, update it in the same change, right away, not at the end of the task. Changing a rule or a convention still goes through the user first (rule 1).
6. **New features start with a plan, in a new session.** A new feature is any change that adds or changes what the product or workflow does. Bug fixes, small tweaks and follow-ups to the current work are not. Don't start a new feature in the current session: offer a new session with a short brief (the feature and the KB pages to read). In the desktop app, propose it as a new session; elsewhere, give the user the brief to start one with. That session first plans and designs the feature with the user, records the agreed design in the KB (choices in decisions, the plan in status), then builds it.

## Knowledge base
@docs/kb/INDEX.md

- `docs/kb/` is this project's memory. Before working on an area, read the page the index points to.
- Code wins: if the KB contradicts the code, fix the KB right away.
- Project facts go in the KB via the maintain-kb skill, never in auto memory.
