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
- **Rejected:** automatic enforcement now (linters, dead-code tools, CI gates). It is stack-specific and belongs to the testing, review and CI stages (D-003); the CI stage has since added a CI gate that runs the project's one check command (D-030). Building the KB before cleaning an existing codebase (the KB would document the mess as the way).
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
- **Why:** they make changing the workflow safe. `tests/` holds standard-library `unittest` tests for the workflow's scripts, plus a test that the hand-synced copies still match. Writing them found a bug: an unreadable session-end marker was never removed.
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

## D-026: Branches update the KB as usual; KB conflicts are resolved at merge (2026-11-16)
- **Why:** golden rule 5 must hold on every branch, so facts are recorded while they are fresh. At merge time: the branch's new decisions are renumbered after main's highest D-number, with every reference, by a script in merge-branch. Log files use git's built-in union merge (`.gitattributes`), so log entries appended on both sides never conflict. Status and INDEX are rewritten to cover both changes. kb_check reports duplicate decision numbers and leftover conflict markers as errors, so a bad merge can't pass the checks.
- **Rejected:** only main writes the KB, with branches keeping hand-off notes (it breaks rule 5 and gives facts a second home). Branch-tagged decision IDs reserved up front (the KB holds odd IDs until the merge, and they still need renumbering). Union merge for every KB page (it silently mixes two edits to the same lines without a conflict).
- **Status:** active

## D-027: Every change reaches the default branch through a GitHub pull request; parallel writers still use worktrees (2026-11-16)
- **Why:** a PR gives every change one place where CI runs the checks on a clean machine and the user reviews the diff. It applies to target projects and to this repo, so the flow is tested here before it ships. Nothing is committed on the default branch. The main folder still has at most one writing session; it creates its branch in place (`git switch -c claude/<topic>`) before its first commit, and switches back to the default branch after the merge. Every other writing session, plus any subagent that writes while another writer runs (`isolation: worktree`), works in its own worktree, as before. New worktrees start from `origin/<default>` (Claude Code's default), since everything on the default branch is pushed now. Uncommitted or unmerged work is never in a new worktree, so the starting session's brief names what is missing.
- **Rejected:** direct commits to main for solo work, as D-024 allowed (no CI run and no review place). Always a worktree, even for the main-folder session (every task pays worktree setup: copied env files, dependency installs). Local merges in this repo only (two merge modes to keep, and the PR mode untested until setup ships). Keeping `baseRef: "head"` (while the main folder is on a branch, new worktrees would start from that branch).
- **Status:** active

## D-028: merge-branch takes a change through its PR: open when done, merge on the user's word (2026-11-16)
- **Why:** one skill keeps one description loaded and the local steps in one place. Part A opens the PR when the change is done; part B merges it when the user says so, or on green CI in a project whose conventions page allows it. GitHub's PR merge ignores `merge=union` (community discussion 9288), so part A renumbers the branch's decisions and merges `origin/<default>` into the branch locally; that keeps logs and decision numbers conflict-free (D-026). The session merges, so the re-sync and cleanup stay in one place. Merge commits keep the branch's commit hashes, so `Audit clean at <commit>` markers stay valid and `git branch -d` keeps its not-merged safety check. A subagent's worktree branch is merged locally into its session's branch and reaches main with that session's PR.
- **Rejected:** a separate open-pr skill (one more description in every session, shared steps). Resolving conflicts in GitHub's UI (logs conflict, decision numbers collide, the checks never run on the resolution). GitHub auto-merge (needs a repo setting, and local main and the branch are left for a later session). Squash merges (branch hashes vanish, and branches need `-D`). Rebasing (as in D-025: conflicts per commit, force-pushes).
- **Status:** active

## D-029: A session pushes its own branch and opens its PR without asking once its checks pass (2026-11-16)
- **Why:** the PR is where the user reviews, so asking before the push adds a step without adding control. Golden rule 4 now says done means the change is in an open PR with CI green. The default branch is never pushed to, force-pushes need the user's OK, and the merge needs the user's word unless the project allows merging on green. Branch protection enforces the first for admins too and blocks force-pushes to the default branch, so Claude's token can't break those; force-pushes to other branches rest on the rule alone.
- **Rejected:** pushing when the user says "open the PR" (one more step per change). Asking before every push (a fix after review means another ask).
- **Status:** active

## D-030: CI runs the project's one check command on every PR; code review stays local; setup protects the default branch (2026-11-16)
- **Why:** each project has one command that runs all its automated checks (here `python3 scripts/check.py`). Agents run it locally and `.github/workflows/checks.yml` runs it on a clean GitHub runner, so the two lists can't drift. Its job is named `checks`, the status the default branch requires. Tests needing extra setup, such as browsers, get their own job next to it and are added to the required checks. `/code-review` and `/simplify` run locally before the PR opens; findings are posted on the PR only when the user asks (`/code-review --comment`). Setup (merge-branch's `references/setup-github.md` for now) installs the workflow and, with the user's OK, protects the default branch: PR required with 0 approvals (a solo user can't approve their own PR), `checks` required and up to date with the branch, rules enforced for admins, no force-push or deletion, merge commits only, branch deleted on merge. Private repos need GitHub Pro or Team for protection; without it, setup skips protection, says so, and the rules alone hold. GitHub-hosted Linux runners are free within the plan's monthly minutes.
- **Rejected:** code review inside GitHub Actions (the user rejected it; it would also need a paid API key there). The workflow file as the only home of the commands (agents would read YAML to know what to run). Commands listed on the conventions page and in the workflow with a sync test (target projects have no such test). The workflow without branch protection (nothing would stop a direct push to main).
- **Status:** active

## D-031: Data tools are per project, read-only, and used only when needed (2026-11-16)
- **Why:** MCP servers and CLIs for logs, databases, analytics and Slack can flood the context (D-004) and touch production data. find-or-build-tool already finds and installs them; it now also makes data access read-only, connects only the servers a project uses, and records usage rules on the project's conventions page: use only when needed, small results, large reads in a subagent (D-023).
- **Rejected:** a separate skill for data tools (it would duplicate find-or-build-tool). Servers connected globally for every project (their tools cost context everywhere). Rules in `CLAUDE.md` (they matter only in projects that have data tools, D-012).
- **Status:** active

## D-032: Skills point to their own files by repo path (2026-11-16)
- **Why:** a skill that an agent preloads with `skills:` may not know its base directory (domain), and one form for every skill keeps golden rule 1. Every skill lives in the project's `.claude/skills/` (D-015), so `.claude/skills/<name>/scripts/x.py` works in every project and worktree, and in a worktree it runs that worktree's copy.
- **Rejected:** `<this skill's base directory>/...` (breaks in a preloaded skill). Both forms, by case (two ways to do one job).

## D-033: Committed tests are the "done" gate; Claude looks at the running app only when the user asks (2026-11-16)
- **Why:** committed tests give the same answer on every run, cost tokens only when they fail, stay in the repo for the next session and for CI, and survive a hand-off. They run in tiers (the table is in the verify skill), so the slow end-to-end tests run only for the flows a change touches until a feature is finished. Claude looks at the running app (built-in browser, Claude in Chrome, iOS Simulator tool) only when the user asks: the user wants it that way, and each look costs thousands of tokens and leaves nothing behind. The desktop app's Preview auto-verify makes such a look after every edit (domain), so projects turn it off. If browser automation is ever needed outside the desktop app, prefer Microsoft's Playwright CLI to Playwright MCP (reported to use about 4x fewer tokens; not verified here).
- **Rejected:** checks driven by Claude through a browser as the gate (results vary between runs, high token cost, nothing is kept). The full end-to-end suite on every change (slow; the user chose the affected tests per change). Playwright MCP installed by default (the built-in browser covers the looks the user asks for, and MCP fills the context with tool schemas and page state). Claude running reviews or tests in GitHub Actions (rejected by the user; CI runs the committed tests without Claude, D-030).
- **Status:** active

## D-034: The verify skill holds the testing procedure; a Stop hook enforces the fast checks (2026-11-16)
- **Why:** a project skill named `verify` is run by Claude Code itself before each commit (except docs-only or test-only changes, v2.1.286+), and it replaces the bundled `/verify`, which drives the running app against D-033. Its per-stack setup notes sit in `references/` and load only for the stack at hand (D-004). The Stop hook is the automatic enforcement D-017 left for this stage. It runs the fast checks only when the git working state differs from the last green run, so it is silent and costs no tokens when nothing changed or the checks pass. When they fail it blocks the stop (exit code 2) and hands Claude the end of the output. It blocks only once per failing state: if Claude stops again without changing anything (for example to ask the user), it lets it stop, so it never loops. It runs the project's one check command (D-030), so the hook, the agent and CI run the same list of checks. End-to-end tests stay out of the hook, because they are too slow for every stop.
- **Rejected:** rules on the conventions page only (no per-stack setup guide, and no run before commits). No hook (a skipped check would be caught only at review). A PostToolUse hook after every edit (tests would run many times per turn). A git pre-commit hook (Claude commits only when the user asks, so it fires too late). A separate fast-check command next to the one check command (two lists of checks that drift).
- **Status:** active

## D-035: Screenshot comparison tests are opt-in per project (2026-11-16)
- **Why:** they catch visual regressions that functional tests miss, but their baseline images differ across operating systems and fonts, so they also fail for reasons unrelated to the change. The verify setup offers them for projects whose UI matters most. Baselines are committed, and Claude updates one only after the user has seen the diff image.
- **Rejected:** on by default for every UI project (more failures unrelated to the change). Never (UI-heavy projects lose a cheap regression check). Claude comparing screenshots by eye (token cost, and the result varies between runs).
- **Status:** active

## D-036: One free default tool set per stack, and every tier is one headless command (2026-11-16)
- **Why:** a default per stack makes setup quick and the same across projects, and each default is the tool its ecosystem already uses, chosen for reliable runs. The fast checks are the linter, the type checker and the unit tests, chained in one project command. Web: Playwright Test for end-to-end (auto-waiting, all three browser engines, traces on failure), with `@axe-core/playwright` scanning every page a flow visits and failing on serious and critical issues; Chromium in the fast and affected runs, all three engines in the full suite. Mobile: XCUITest for native iOS, Detox for React Native, Maestro for Flutter or one test set across iOS and Android. APIs: HTTP tests against the real server, with responses validated against the OpenAPI spec when there is one, so the spec is the contract. CLIs: subprocess tests. Every tier runs headless with no prompts as one command, so CI runs the same commands Claude does: the fast checks are the one check command in job `checks`, and end-to-end tests that need browsers or simulators get their own job next to it (D-030). Community tools among these (Detox, Maestro, Schemathesis, swift-snapshot-testing) go through find-or-build-tool's vetting before the install. Details per stack are in the verify skill's `references/`.
- **Rejected:** Cypress (WebKit support is experimental and one test can't drive two tabs; Playwright covers all three engines with one API). Selenium or WebDriver (no built-in auto-waiting, so more flaky specs). Appium (a slower layer over XCUITest and Espresso for what the native tools do directly). Pact for every API (consumer-driven contracts pay off only when other teams' services consume the API, so it stays an option for that case). No defaults, picking tools per project (each setup would redo the research).
- **Status:** active
