# Init: build the knowledge base

1. If `docs/kb/` already exists, don't overwrite it. Run **Update** from SKILL.md instead. For an existing codebase, first run the audit-project skill (initial cleanup), so the KB describes clean code. Its agreed patterns go into `conventions.md` and its tracked migrations into `status.md`.
2. Create the layout from `assets/` (a page with no template of its own starts from `page.md`):
   - `INDEX.md`, `domain.md`, `architecture.md`, `decisions.md`, `conventions.md`, `status.md`
   - `log/<current YYYY-MM>.md`
   - Create `archive/` only when something first needs archiving.
   - Add the line `docs/kb/log/*.md merge=union` to the project's `.gitattributes`, creating it if it's missing, so log entries appended on two branches merge without a conflict.
3. Fill in the content. Follow the rules in SKILL.md, especially the first: store the why, not the what.
   - **New project:** take the goal, users, product and domain knowledge, scope, constraints, decisions so far (with the rejected alternatives) and the user's working preferences from the conversation. If the goal or key constraints haven't been stated, ask with AskUserQuestion (at most 4 questions).
   - **Existing codebase:** give the exploration to an Explore subagent, so file dumps stay out of this session's context. Ask it for the purpose, the main components and how they connect, entry points, build and test commands, and notable patterns. Write `architecture.md` from its summary, splitting off a topic page for any part that would push it past 250 lines, with `covers:` globs on each page. Record only what the code can't tell you. Don't guess at intent you can't derive ("why X over Y", what the product is for, domain rules): ask the user, or list it as an open question in `status.md`. `domain.md` usually needs the user, since code shows rules but rarely their reasons.
   - **Claude's auto memory** (`~/.claude/projects/<project>/memory/`): move any project facts into the KB, then reduce those memory files to a pointer to the KB, so each fact has one home.
4. Add the snippet from `assets/claude-md-snippet.md` to the project's `CLAUDE.md`, creating the file if it's missing. Keep the import line exactly `@docs/kb/INDEX.md`. `CLAUDE.md` loads in every session, so it holds only rules Claude needs in almost every session and would get wrong without them. Offer to move any other lines into the KB.
5. Install the reminder hook: merge `assets/hook-settings.json` into the project's `.claude/settings.json`, keeping any hooks already there. The hook costs no tokens unless there's unrecorded work: it keeps KB facts in compaction summaries, asks for an Update right after a compaction, and flags a session that ended without one at the next session start. Tell the user that a session started before the settings file existed won't load it until restarted.
6. Write the first log entry. If an initial cleanup ran first, include its `Audit clean at <short commit hash>` line, so the next audit starts from there. Run the check script and fix any errors.
7. Report the pages created and the open questions recorded.
