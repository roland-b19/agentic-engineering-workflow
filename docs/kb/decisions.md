---
summary: Active project decisions with their reasons and rejected alternatives.
last_verified: 2026-11-16
---

# Decisions

Newest at the bottom. Superseded decisions move to `archive/decisions.md`.

<!-- Entry format:
## D-001: <decision> (<YYYY-MM-DD>)
- **Why:** <reason>
- **Rejected:** <alternative> (<why not>)
- **Status:** active
-->

## D-001: Build the workflow from native Claude Code mechanisms (2026-11-16)
- **Why:** `CLAUDE.md`, skills, hooks and settings load automatically, so Claude follows the workflow without being told to.
- **Rejected:** a standalone guide Claude is pointed at (it isn't followed automatically and has to be re-read).
- **Status:** active

## D-002: Package the workflow as a setup skill later (2026-11-16)
- **Why:** one simple install into any new project, adapted to its stack.
- **Rejected:** copying files by hand (error-prone, and copies drift apart).
- **Status:** active

## D-003: Clear rules, not rigid gates; process scales with task size (2026-11-16)
- **Why:** the user wants a set of rules Claude follows without the workflow being too strict. A one-line fix shouldn't go through feature-sized ceremony.
- **Rejected:** strict mandatory gates for every task (too heavy for small tasks).
- **Status:** active

## D-004: Token efficiency is a design principle for every stage (2026-11-16)
- **Why:** everything loaded costs tokens on every turn, and too much context degrades quality. So: minimal always-loaded context, progressive disclosure (load detail only when needed), and scripts for mechanical steps. The user explicitly wants usage optimized to the max.
- **Rejected:** loading everything up front ("more context is always better").
- **Status:** active

## D-005: The knowledge base is an in-repo markdown wiki in `docs/kb/` (2026-11-16)
- **Why:** it is readable, git-tracked and reviewable, needs no infrastructure, and is the cheapest option per session (only INDEX is always loaded). It also matches how Claude Code already finds things, with grep and file reads. This is the LLM Wiki pattern (Karpathy).
- **Rejected:** built-in auto memory alone (stored outside the repo, not reviewable, index capped at ~200 lines, no structure). Vector or auto-capture memory such as claude-mem (background token cost, opaque storage, outdated facts resurface, extra infrastructure).
- **Revisit:** add a search index on top of the same files if the KB outgrows INDEX plus grep (hundreds of pages).
- **Status:** active

## D-006: Adopt the KB anti-drift and scaling rules (2026-11-16)
- **Why:** keep the KB accurate and small so nothing is lost and nothing goes stale. The rules: store the why, not the what; one home per fact; state pages describe the present; never delete (archive instead); code wins; size caps; edit rather than rewrite. They live in the maintain-kb skill, their one home.
- **Rejected:** an append-only KB with no structure (it bloats and contradicts itself).
- **Status:** active

## D-007: One maintain-kb skill covering init, update and lint (2026-11-16)
- **Why:** only one skill description is loaded per session, and the rarely used operations (init, lint) sit in `references/`, which load only when needed.
- **Rejected:** three separate skills (three descriptions loaded in every session).
- **Status:** active

## D-008: Capture repeatable work with `/make-skill`, which first picks the right mechanism (2026-11-16)
- **Why:** a one-line rule belongs in `CLAUDE.md`, deterministic automation belongs in a hook, and only multi-step procedures become skills. Choosing first keeps context lean.
- **Rejected:** making every repeated thing a skill.
- **Status:** active

## D-009: Claude's auto memory holds no project facts; the KB is the single source (2026-11-16)
- **Why:** one home per fact. Auto memory now only points to the KB.
- **Status:** active

## D-010: Remind about KB updates with one hook script on PreCompact, SessionStart and SessionEnd (2026-11-16)
- **Why:** facts discussed but never written down are lost at compaction or session end. PreCompact output steers the summary to keep KB-worthy facts. SessionStart after a compaction asks for an Update while the full transcript still exists. SessionEnd leaves a marker that the next SessionStart turns into an offer. The script stays silent, costing no tokens, unless there is unrecorded work.
- **Rejected:** a Stop hook (it fires after every turn: too noisy). Relying on the user to remember (the gap this closes).
- **Status:** active

## D-011: The KB holds product and domain knowledge in `domain.md` (2026-11-16)
- **Why:** the KB is the second brain for everything an engineer keeps in their head that the code doesn't show: product, specs, domain rules, terms, config values and their reasons, not only architecture and decisions. One page to start, split by subtopic when it grows (rule 6).
- **Rejected:** separate product and domain pages from day one (more always-indexed entries before there is content to fill them).
- **Status:** active

## D-012: `CLAUDE.md` stays minimal: only always-needed rules plus the KB import (2026-11-16)
- **Why:** it loads in every session, so every line costs tokens on every turn and dilutes the rules that matter. The test for a line is whether Claude needs it in almost every session and would get it wrong without it. Enforced in make-skill step 1 and maintain-kb init.
- **Rejected:** putting project facts or procedures in `CLAUDE.md` (they belong in the KB or a skill and load on demand).
- **Status:** active

## D-013: The project is a private GitHub repo (2026-11-16)
- **Why:** history and review for every workflow change, and git is what lets the KB check flag stale pages through `covers`.
- **Status:** active

## D-014: One KB, in the repo; no local-only section (2026-11-16)
- **Why:** a second home for project facts breaks the one-home rule. Facts drift between the two, and the local half is missing on other machines, in cloud sessions and in CI. Personal notes already have built-in homes: `CLAUDE.local.md` (one project, gitignored) and `~/.claude/CLAUDE.md` (all projects). Secrets never go in either; they belong in env files or a secrets manager.
- **Rejected:** a gitignored `docs/kb/local/` section (drift, guessing where a fact goes). A KB outside the repo (not versioned with the code, so `covers` checks break, and other clones don't get it). A separate KB repo, unless knowledge is shared across many repos.
- **Status:** active

## D-015: Skills live in each project's `.claude/skills/`, not in `~/.claude/skills/` (2026-11-16)
- **Why:** a skill often needs small changes to fit a project, and a project copy can change without affecting other projects. The setup skill (D-002) will put the copies in place.
- **Rejected:** personal skills in `~/.claude/skills/`, or linking them to this repo (one project's tweak would change every project).
- **Status:** active

## D-016: Missing capabilities go through a golden rule plus the find-or-build-tool skill (2026-11-16)
- **Why:** being blocked must never end a task. Golden rule 3 makes Claude reach for the skill, and the skill makes every search, vetting and build follow the same steps and limits. Limits: search freely, install or build only after the user's yes. Free only, with no risk of a bill; paid options only when the user asks for them in that project. Accounts are allowed with the user's approval, and the user always enters passwords, keys and codes. Official vendor tools may be recommended freely. Community tools need a source review (for large tools, at least install scripts, access, data destinations and credential handling, reporting what was and wasn't read) plus approval. Built tools live in the project: a script inside a skill, a CLI in `tools/<name>/`, or an MCP server in `tools/<name>/` registered in `.mcp.json`. No separate repos for now; they can be reused in other projects later.
- **Rejected:** a rule only (each agent would search and vet differently). A Stop hook that catches "I can't" (brittle text matching, and it costs something every turn).
- **Status:** active

## D-017: Keep the project clean with golden rules, one-way conventions and audits; automatic enforcement comes later (2026-11-16)
- **Why:** dead code and competing patterns get copied by the next agent, so quality drifts between agents. Three layers: golden rules in `CLAUDE.md` (one way, nothing dead, done means hand-off ready); the project's one way to do each job written on the KB conventions page; and checks: `/simplify` and `/code-review` per change, the audit-project skill when a feature or roadmap stage is finished or on request. A pattern change is proposed to the user first and migrated in the same change. When the migration would touch more than 20 files, the user chooses between migrating now and tracking it: the old pattern is marked deprecated in conventions ("don't use in new code; use X") and its remaining usages are listed in status. Existing codebases are cleaned first and the KB is built from the clean result. The cleanup plan needs the user's approval, only provably unused code is removed, and untested areas get tests capturing current behaviour before they are restructured.
- **Rejected:** automatic enforcement now (linters, dead-code tools, CI gates). It is stack-specific and belongs to the testing, review and CI stages (D-003). Building the KB before cleaning an existing codebase (the KB would document the mess as the way).
- **Status:** active

## D-018: The fresh-agent hand-off test is a one-time check of the workflow itself (2026-11-16)
- **Why:** it proves that a new agent with no chat history can continue from the repo alone and answer the hard cases the same way. Running it once in this project validates the design; repeating it would cost tokens for no new information.
- **Rejected:** shipping it as a skill or rerunning it at milestones (the audit and golden rule 4 already cover ongoing hand-off readiness).
- **Status:** active

## D-019: Installed projects get workflow changes through a versioned update mode in the setup skill (2026-11-16)
- **Why:** agentic engineering keeps changing, so the workflow will too. Each project has its own copy of the skills (D-015), so a change made here doesn't reach it. This repo gets a version number and a changelog, the setup skill records which version it installed in the target project, and its update mode shows what changed since that version and merges it in, keeping the project's own adaptations. The user will use the workflow in other projects only once it's finished, so this is built together with the setup skill, not before.
- **Rejected:** linking projects to this repo's skills (D-015). Re-running setup to copy everything again (overwrites each project's adaptations, and nothing records what changed).
- **Status:** active

## D-020: The workflow's scripts have regression tests (2026-11-16)
- **Why:** they make changing the workflow safe. `tests/` holds standard-library `unittest` tests for `kb_hook.py` and `kb_check.py`, plus a test that the hand-synced file pairs still match. Writing them found a bug: an unreadable session-end marker was never removed.
- **Rejected:** one-off fixtures in a scratch folder (lost after one use). pytest (an install for no gain at this size). Tests inside each skill's folder (the synced-copies test is repo-wide, and one place to run them keeps the check to one command).
- **Status:** active

## D-021: Rules and knowledge are updated in the same change that makes them wrong (2026-11-16)
- **Why:** anything updated "later" drifts, and the next agent copies the drift. Golden rule 5 makes every change update the rules, skills, KB pages, conventions, tests and docs it made wrong or incomplete, right away. The maintain-kb Update now runs right after such a change instead of at the end of the task. The KB reminder hook and the milestone audit stay as safety nets that catch what slips through.
- **Rejected:** a Stop hook that checks after every turn (it can't tell a change that needs a KB update from one that doesn't, so it would nag and cost tokens on most turns). Updating at the end of the task (details are lost and drift builds up in between).
- **Status:** active

## D-022: New features are planned and designed in a new session, which then builds them (2026-11-16)
- **Why:** a fresh session starts with a clean context, isn't anchored on the work that came before, and starts only from the KB and a short brief, so every feature also tests the hand-off. A new feature is any change that adds or changes what the product or workflow does. Bug fixes, small tweaks and follow-ups to the current work stay in the current session. The session that plans the feature builds it too, while the design is fresh. The agreed design goes into the KB, so nothing depends on chat history. In the desktop app Claude proposes the session itself; elsewhere it gives the user the brief to start one with. How the planning itself is done is left to the planning stage.
- **Rejected:** a planning subagent (it can't ask the user questions, so the design would be made without them). A separate fresh session for building (one more hand-off, and details from the design talk get lost). Planning every change in a new session (slow and costly for small fixes).
- **Status:** active

## D-023: make-skill also captures repeated work as subagents, in each project's `.claude/agents/` (2026-11-16)
- **Why:** some repeated work is better done in a separate context. make-skill already picks the mechanism (D-008), so subagents are one more row in its table, not a parallel system. A subagent is chosen only when a separate context pays for itself: lots of reading where only the conclusion matters, an independent review, restricted tools, a cheaper model, or parallel work. It must also need no user input once started, because subagents can't ask the user anything. Skills stay the default. When the main session also runs the steps, they live in a skill, and the agent is a thin wrapper that preloads it with `skills:`, so every instruction has one home. The frontmatter rules live in make-skill's `references/subagent.md`; the reasons behind them: an explicit tools list keeps an agent to its job, `model: inherit` avoids a quality drop unless cost is the point, no `memory` keeps project facts in the KB (D-009), and only agents that can't change files skip `CLAUDE.md`, so every agent that edits follows the golden rules. Agents live in each project for the reasons in D-015. The skill keeps its name: it already covers more than skills, and a rename would cost a migration for little gain.
- **Rejected:** a separate make-agent skill (a second capture flow and one more description in every session). A skill with `context: fork` as the way to run a procedure in isolation (it can set a model, but its `allowed-tools` only pre-approves tools and restricts none, and it runs in the background by default). Two ways side by side would break golden rule 1. Always loading `CLAUDE.md` into read-only agents (it costs the rules and the KB index on every run, and they change nothing those rules guard). Renaming make-skill to capture-work (a migration across the KB for a better name only).
- **Status:** active

## D-024: Parallel writing sessions work in git worktrees; the main folder has at most one writer (2026-11-16)
- **Why:** two sessions writing in one folder overwrite each other's files and mix their changes in one diff. A worktree gives a session its own folder on its own branch of the same repo. The rule is a count, so every agent reads it the same way: the main folder has at most one session that changes files, and every other writing session, plus any subagent that writes while another writer runs (`isolation: worktree`), works in its own worktree. Read-only sessions and subagents share the main folder. Working one session at a time needs no worktree and no merge. New worktrees branch from local main (`worktree.baseRef: "head"` in `.claude/settings.json`), so commits that aren't pushed yet are included. Uncommitted work never is, so the starting session commits first (with the user's OK) or its brief names what is missing.
- **Rejected:** a worktree for every writing session (solo work would need a merge every time). No worktrees yet (no parallel writing). Branching from origin/main, Claude Code's default (local commits that aren't pushed are silently missing; confirmed in a test worktree).
- **Status:** active

## D-025: A branch's own session merges it with the merge-branch skill, then removes its worktree and branch (2026-11-16)
- **Why:** the session that made the change knows it best, so it resolves the conflicts. Once the user says to merge, it commits, merges local main into its branch, runs the checks, and fast-forwards main. If main moved in the meantime, the fast-forward fails and the session merges again, so two merges can't overwrite each other. Merging main in rewrites no history, so it also works for pushed branches. Then it deletes the branch and leaves the worktree for removal by the tool that made it (golden rule 2). audit-project's dead scan also lists merged branches, leftover worktrees and stale worktree entries, because the desktop app keeps a session's branch after archiving it. Unmerged or abandoned work is removed only after the user's OK.
- **Rejected:** rebasing onto main (conflicts can come up once per commit, and pushed branches need a force-push). GitHub pull requests (they belong to the CI and PRs stage, not designed yet). Leaving cleanup to the app's archive and 30-day sweep (branches are never deleted).
- **Status:** active

## D-026: Branches update the KB as usual; KB conflicts are resolved at merge (2026-11-16)
- **Why:** golden rule 5 must hold on every branch, so facts are recorded while they are fresh. At merge time: the branch's new decisions are renumbered after main's highest D-number, with every reference, by a script in merge-branch. Log files use git's built-in union merge (`.gitattributes`), so log entries appended on both sides never conflict. Status and INDEX are rewritten to cover both changes. kb_check reports duplicate decision numbers and leftover conflict markers as errors, so a bad merge can't pass the checks.
- **Rejected:** only main writes the KB, with branches keeping hand-off notes (it breaks rule 5 and gives facts a second home). Branch-tagged decision IDs reserved up front (the KB holds odd IDs until the merge, and they still need renumbering). Union merge for every KB page (it silently mixes two edits to the same lines without a conflict).
- **Status:** active

## D-027: Committed tests are the "done" gate; Claude looks at the running app only when the user asks (2026-11-16)
- **Why:** committed tests give the same answer on every run, cost tokens only when they fail, stay in the repo for the next session and for CI, and survive a hand-off. They run in tiers (the table is in the verify skill), so the slow end-to-end tests run only for the flows a change touches until a feature is finished. Claude looks at the running app (built-in browser, Claude in Chrome, iOS Simulator tool) only when the user asks: the user wants it that way, and each look costs thousands of tokens and leaves nothing behind. The desktop app's Preview auto-verify makes such a look after every edit (domain), so projects turn it off. If browser automation is ever needed outside the desktop app, prefer Microsoft's Playwright CLI to Playwright MCP (reported to use about 4x fewer tokens; not verified here).
- **Rejected:** checks driven by Claude through a browser as the gate (results vary between runs, high token cost, nothing is kept). The full end-to-end suite on every change (slow; the user chose the affected tests per change). Playwright MCP installed by default (the built-in browser covers the looks the user asks for, and MCP fills the context with tool schemas and page state). Claude running reviews or tests in GitHub Actions (rejected by the user; CI belongs to the CI and PRs stage).
- **Status:** active

## D-028: The verify skill holds the testing procedure; a Stop hook enforces the fast checks (2026-11-16)
- **Why:** a project skill named `verify` is run by Claude Code itself before each commit (except docs-only or test-only changes, v2.1.286+), and it replaces the bundled `/verify`, which drives the running app against D-027. Its per-stack setup notes sit in `references/` and load only for the stack at hand (D-004). The Stop hook is the automatic enforcement D-017 left for this stage. It runs the fast checks only when the git working state differs from the last green run, so it is silent and costs no tokens when nothing changed or the checks pass. When they fail it blocks the stop (exit code 2) and hands Claude the end of the output. It blocks only once per failing state: if Claude stops again without changing anything (for example to ask the user), it lets it stop, so it never loops. The fast-check command's one home is that hook's entry in `.claude/settings.json`. End-to-end tests stay out of the hook, because they are too slow for every stop.
- **Rejected:** rules on the conventions page only (no per-stack setup guide, and no run before commits). No hook (a skipped check would be caught only at review). A PostToolUse hook after every edit (tests would run many times per turn). A git pre-commit hook (Claude commits only when the user asks, so it fires too late). A separate config file for the command (one more file, when the settings file already holds the hook).
- **Status:** active

## D-029: Screenshot comparison tests are opt-in per project (2026-11-16)
- **Why:** they catch visual regressions that functional tests miss, but their baseline images differ across operating systems and fonts, so they also fail for reasons unrelated to the change. The verify setup offers them for projects whose UI matters most. Baselines are committed, and Claude updates one only after the user has seen the diff image.
- **Rejected:** on by default for every UI project (more failures unrelated to the change). Never (UI-heavy projects lose a cheap regression check). Claude comparing screenshots by eye (token cost, and the result varies between runs).
- **Status:** active

## D-030: One free default tool set per stack, and every tier is one headless command (2026-11-16)
- **Why:** a default per stack makes setup quick and the same across projects, and each default is the tool its ecosystem already uses, chosen for reliable runs. The fast checks are the linter, the type checker and the unit tests, chained in one project command. Web: Playwright Test for end-to-end (auto-waiting, all three browser engines, traces on failure), with `@axe-core/playwright` scanning every page a flow visits and failing on serious and critical issues; Chromium in the fast and affected runs, all three engines in the full suite. Mobile: XCUITest for native iOS, Detox for React Native, Maestro for Flutter or one test set across iOS and Android. APIs: HTTP tests against the real server, with responses validated against the OpenAPI spec when there is one, so the spec is the contract. CLIs: subprocess tests. Every tier runs headless with no prompts as one command, so the CI stage runs the same commands Claude does; in target projects every change reaches main through a PR, and wiring the commands into CI is that stage's job. Community tools among these (Detox, Maestro, Schemathesis, swift-snapshot-testing) go through find-or-build-tool's vetting before the install. Details per stack are in the verify skill's `references/`.
- **Rejected:** Cypress (WebKit support is experimental and one test can't drive two tabs; Playwright covers all three engines with one API). Selenium or WebDriver (no built-in auto-waiting, so more flaky specs). Appium (a slower layer over XCUITest and Espresso for what the native tools do directly). Pact for every API (consumer-driven contracts pay off only when other teams' services consume the API, so it stays an option for that case). No defaults, picking tools per project (each setup would redo the research).
- **Status:** active
