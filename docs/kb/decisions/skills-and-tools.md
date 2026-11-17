---
summary: Decisions on skills, subagents, missing tools, data tools, code search and changing decisions.
last_verified: 2026-11-17
---

# Decisions: Skills and tools

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`.

## D-008: Capture repeatable work with `/make-skill`, which first picks the right mechanism (2026-11-16)
- **Why:** a one-line rule belongs in `CLAUDE.md`, deterministic automation belongs in a hook, and only multi-step procedures become skills. Choosing first keeps context lean.
- **Rejected:** making every repeated thing a skill.
- **Status:** active

## D-015: Skills live in each project's `.claude/skills/`, not in `~/.claude/skills/` (2026-11-16)
- **Why:** a skill often needs small changes to fit a project, and a project copy can change without affecting other projects. The installer puts the copies in place and updates them (D-069 to D-071); its few-line entry point is the one personal skill (D-069).
- **Rejected:** personal skills in `~/.claude/skills/`, or linking them to this repo (one project's tweak would change every project).
- **Status:** active

## D-016: Missing capabilities go through a golden rule plus the find-or-build-tool skill (2026-11-16)
- **Why:** being blocked must never end a task. Golden rule 3 makes Claude reach for the skill, and the skill makes every search, vetting and build follow the same steps and limits: search freely, install or build only after the user's yes, free only, the user enters every secret, and community tools only after a source review. Built tools live in the project, not in separate repos for now; they can be reused in other projects later.
- **Rejected:** a rule only (each agent would search and vet differently). A Stop hook that catches "I can't" (brittle text matching, and it costs something every turn).
- **Status:** active

## D-023: make-skill also captures repeated work as subagents, in each project's `.claude/agents/` (2026-11-16)
- **Why:** some repeated work is better done in a separate context. make-skill already picks the mechanism (D-008), so subagents are one more row in its table, not a parallel system. A subagent is chosen only when a separate context pays for itself: lots of reading where only the conclusion matters, an independent review, restricted tools, a cheaper model, or parallel work. It must also need no user input once started, because subagents can't ask the user anything. Skills stay the default. When the main session also runs the steps, they live in a skill, and the agent is a thin wrapper that preloads it with `skills:`, so every instruction has one home. The frontmatter rules live in make-skill's `references/subagent.md`; the reasons behind them: an explicit tools list keeps an agent to its job, `model: inherit` avoids a quality drop unless cost is the point, no `memory` keeps project facts in the KB (D-014), and only agents that can't change files skip `CLAUDE.md`, so every agent that edits follows the golden rules. Agents live in each project for the reasons in D-015. The skill keeps its name: it already covers more than skills, and a rename would cost a migration for little gain.
- **Rejected:** a separate make-agent skill (a second capture flow and one more description in every session). A skill with `context: fork` as the way to run a procedure in isolation (it can set a model, but its `allowed-tools` only pre-approves tools and restricts none, and it runs in the background by default). Two ways side by side would break golden rule 1. Always loading `CLAUDE.md` into read-only agents (it costs the rules and the KB index on every run, and they change nothing those rules guard). Renaming make-skill to capture-work (a migration across the KB for a better name only).
- **Status:** active

## D-031: Data tools are per project, read-only, and used only when needed (2026-11-16)
- **Why:** MCP servers and CLIs for logs, databases, analytics and Slack can flood the context (D-004) and touch production data. find-or-build-tool already finds and installs them; it now also makes data access read-only, connects only the servers a project uses, and records usage rules on the project's conventions page: use only when needed, small results, large reads in a subagent (D-023).
- **Rejected:** a separate skill for data tools (it would duplicate find-or-build-tool). Servers connected globally for every project (their tools cost context everywhere). Rules in `CLAUDE.md` (they matter only in projects that have data tools, D-012).
- **Status:** active

## D-032: Skills point to their own files by repo path (2026-11-16)
- **Why:** a skill that an agent preloads with `skills:` may not know its base directory (domain), and one form for every skill keeps golden rule 1. Every skill lives in the project's `.claude/skills/` (D-015), so `.claude/skills/<name>/...` works in every project and worktree, for scripts, references and assets alike; in a worktree it runs that worktree's copy.
- **Rejected:** `<this skill's base directory>/...` (breaks in a preloaded skill). Both forms, by case (two ways to do one job).
- **Status:** active

## D-037: Skills name no project decisions or KB sections (2026-11-16)
- **Why:** skills ship to other projects (D-015), where this repo's `D-NNN` numbers mean another decision or nothing, and merge-branch's renumber script would rewrite them as references. A skill keeps the few words of reason it needs; the full reason stays in this repo's decisions. Pointers to KB pages every project has (conventions, status) are fine.
- **Rejected:** keeping the IDs as links to the reasons (wrong in every other project).
- **Status:** active

## D-040: Decisions and patterns change through the change-decision skill (2026-11-16)
- **Why:** research keeps changing the workflow, and each change must take the same path so nothing is half-migrated: split the research into claims, compare each with the active decisions, offer options with a recommendation, wait for the user's OK, record through maintain-kb, migrate every usage (golden rule 1), then the checks, a milestone audit and a PR. The loop fits any project (every project has a decisions page), so the skill is generic and ships with the others; in this repo the project is the workflow. It calls maintain-kb for how decisions are written and superseded, and audit-project as the final safety net, but runs its own search for the changed decision's usages first, because the audit covers only what changed since the last audit and doesn't know which decision moved. Golden rule 6 decides where the work runs; the skill is how. Writing new skills stays with make-skill, and installed projects get their changelog from the installer (D-071).
- **Rejected:** a skill for this repo only (the installer would need an exception, and target projects need the same loop). The name `adopt-research` (wouldn't fire on "switch from X to Y") or `change-workflow` (odd in an app project). Repeating maintain-kb's supersede rules in the skill (two homes). Relying on audit-project alone to find usages (it doesn't know what changed).
- **Status:** active

## D-041: Code is found by live search, plus a language server per language for exact locations; no stored code index (2026-11-16)
- **Why:** both read the code as it is at the moment of the question, so they are never out of date and need no refresh command the user could forget. Plain search (Grep, Glob, file reads), guided by the KB architecture page, answers "where is X handled". Where a project has a language server plugin, Claude Code's read-only LSP tool gives exact answers (a definition, every caller, the line to edit) in a few hundred tokens instead of several file reads (D-004). It is used only when an exact location is needed, so it costs nothing otherwise. Its automatic error reports stay on: they come only after an edit to a file the server handles, list only new issues, and catch type errors before the tests run. The installer proposes the official plugin and its language server binary for each language a target project uses (D-069). This repo has none: about a thousand lines of Python, the rest Markdown.
- **Rejected:** a stored code index such as CodeGraph or vector search (a second copy of the code that drifts after a branch switch, a pull or edits made while it isn't running; the user declined CodeGraph). Turning the error reports off through our own copies of the plugins (hand-synced copies, and the instant error check is lost). No rule on when to use the LSP tool (agents would differ, golden rule 1). A language server in this repo now (too little code to pay for it). The rule in `CLAUDE.md` (D-012).
- **Status:** active
