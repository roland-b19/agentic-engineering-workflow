---
summary: How the user and Claude work together on this project, and design principles for workflow pieces.
last_verified: 2026-11-16
---

# Conventions

## Working together
- The user brings research (articles, experienced engineers) through the chat, and we turn it into workflow pieces.
- When asked for options, give 2–3, each with strengths and tradeoffs, and a recommendation. Do your own research rather than agreeing with the user's first idea.
- Don't build a topic until the user says their questions on it are done.
- At the end of a session, the user says "update the knowledge base" (maintain-kb). To capture a process, they say "turn what we did into a skill" (make-skill).

## Design principles for workflow pieces
- **Portable:** nothing is tied to one stack or machine. Stack-specific parts are optional add-ons, because target projects are coding projects of all kinds.
- **Auto-followed:** prefer mechanisms Claude loads by itself (D-001).
- **Token-lean:** see D-004.
- **Flexible rules:** see D-003.
- **Lean `CLAUDE.md`:** it holds only what Claude needs in almost every session and would get wrong without it; everything else goes to the KB, a skill or a hook (D-012).

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it). The setup skill must check for this, or the workflow files silently stay out of git.
