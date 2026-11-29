---
summary: Decisions on skills, subagents, missing tools, data tools, code search and changing decisions.
last_verified: 2026-11-29
---

# Decisions: Skills and tools

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-015: Skills live in each project's `.claude/skills/`, not in `~/.claude/skills/` (2026-11-16)
- **Why:** a skill often needs small changes to fit a project, and a project copy can change without affecting other projects. The installer puts the copies in place and updates them (D-069 to D-071); its few-line entry point is the one personal skill (D-069).
- **Rejected:** personal skills in `~/.claude/skills/`, or linking them to this repo (one project's tweak would change every project).
- **Status:** active

## D-032: Skills point to their own files by repo path (2026-11-16)
- **Why:** a skill that an agent preloads with `skills:` may not know its base directory (domain), and one form for every skill keeps golden rule 1. Every skill lives in the project's `.claude/skills/` (D-015), so `.claude/skills/<name>/...` works in every project and worktree, for scripts, references and assets alike; in a worktree it runs that worktree's copy.
- **Rejected:** `<this skill's base directory>/...` (breaks in a preloaded skill). Both forms, by case (two ways to do one job).
- **Status:** active

## D-037: Skills name no project decisions or KB sections (2026-11-16)
- **Why:** skills ship to other projects (D-015), where this repo's `D-NNN` numbers mean another decision or nothing, and merge-branch's renumber script would rewrite them as references. A skill keeps the few words of reason it needs; the full reason stays in this repo's decisions. Pointers to KB pages every project has (conventions, status) are fine.
- **Rejected:** keeping the IDs as links to the reasons (wrong in every other project).
- **Status:** active

## D-041: Code is found by live search, plus a language server per language for exact locations; no stored code index (2026-11-16)
- **Why:** both read the code as it is at the moment of the question, so they are never out of date and need no refresh command the user could forget. Plain search (Grep, Glob, file reads), guided by the KB architecture page, answers "where is X handled". Where a project has a language server plugin, Claude Code's read-only LSP tool gives exact answers (a definition, every caller, the line to edit) in a few hundred tokens instead of several file reads (D-004). It is used only when an exact location is needed, so it costs nothing otherwise. Its automatic error reports stay on: they come only after an edit to a file the server handles, list only new issues, and catch type errors before the tests run. The installer proposes the official plugin and its language server binary for each language a target project uses (D-069). This repo has none: about a thousand lines of Python, the rest Markdown.
- **Rejected:** a stored code index such as CodeGraph or vector search (a second copy of the code that drifts after a branch switch, a pull or edits made while it isn't running; the user declined CodeGraph). Turning the error reports off through our own copies of the plugins (hand-synced copies, and the instant error check is lost). No rule on when to use the LSP tool (agents would differ, golden rule 1). A language server in this repo now (too little code to pay for it). The rule in `CLAUDE.md` (D-012).
- **Status:** active

## D-075: Decisions and patterns change through golden rules 1 and 5 and maintain-kb's Update; there is no change-decision skill (2026-11-17)
- **Why:** the user found the skill not needed: golden rule 5 already asks the user's OK before a rule or convention changes, maintain-kb's Update supersedes and deletes the old decision, golden rule 1 migrates every usage in the same change, and golden rule 2 removes what a change leaves unused. The skill was a second path over the same rules, and its description loaded in every session.
- **Rejected:** keeping the change-decision skill (D-040; the user's choice).
- **Status:** active

## D-077: Each subagent and new session runs on the model and effort its task needs, from a table in `CLAUDE.md` (2026-11-27)
- **Why:** subagents and sessions took the main session's model (Opus) and effort, so a file search cost as much as a design decision. The user wants speed and less usage without losing quality. The workflow runs on a Claude subscription, not the API, and every subagent draws on the same account limits; a smaller model uses less of them (API prices: Sonnet about half of Opus, Haiku about a fortieth). A short "Model and effort" table in `CLAUDE.md`, shipped to every project, maps kinds of task to Haiku, Sonnet or Opus at low, medium or high effort. Being in `CLAUDE.md` is also what allows the Agent tool's `effort`, which Claude sets only when `CLAUDE.md` or a skill asks. Our own agents pin `model` and `effort` in their frontmatter; skills name both at each call of a built-in agent (Explore, general-purpose) and each `start_session`. Effort must be set whenever the model differs from the caller's, because it carries over only on the same model. A new session can't go above its caller's model or effort, so when the table asks for more, it runs at the caller's level and Claude says so. Rules: agents that write code use at least Sonnet; an independent review never runs on Haiku; a wrong or failed result is retried once on the next model at the same effort (Haiku, Sonnet, Opus), and after Opus the user decides. The main session's model stays the user's choice; `setup/README.md` recommends Opus at high effort.
- **Rejected:** `model: inherit` everywhere (D-023; every search ran on Opus). A `CLAUDE_CODE_SUBAGENT_MODEL` setting as a safety net (a second way, and one more thing for the installer to set). A pick-model skill (it would have to trigger before every Agent call, and skill triggers are unreliable). A project `Explore` agent that overrides the built-in one (it would replace the built-in's tuned prompt). Fable, and the xhigh and max efforts (the user's choice: not used). The workflow choosing the main session's model (the user picks it per session).
- **Status:** active

## D-083: A session does only its model's work itself; every other step goes to a subagent, bundled skills' agents included (2026-11-29)
- **Why:** refines D-077. In the life-tracker project, sessions started by another session ran wholly on Opus at high effort. Their subagents did get a model and effort, but each session treated itself as "the main session" and built approved plans itself (about 220 Opus turns per session, no build subagents), and `/simplify` launched its 4 agents without a model or effort. So every session, the user's too, keeps only the work the table puts on its model (talking with the user, decisions, judging results, commits and PRs) and gives every other step (building an approved plan, running the checks, reviews) to a subagent on that step's row. Agents that a skill launches, bundled skills included, get a model and effort too. The user still chooses the model and effort of the session they open.
- **Rejected:** switching a session's model per phase with `set_session_model` (a session can't change its own model, and the session that started it may be idle). Leaving the building in the session (costs the most usage).
- **Status:** active
