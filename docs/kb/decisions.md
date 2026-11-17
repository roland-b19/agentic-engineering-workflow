---
summary: Active project decisions with their reasons and rejected alternatives.
last_verified: 2026-11-17
---

# Decisions

Newest at the bottom. Superseded and obsolete decisions move to `archive/decisions.md`.

<!-- Entry format:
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
- **Revisit:** done: a live search over the same files, for KBs that outgrow INDEX plus grep (D-042).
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

## D-010: Remind about KB updates with one hook script on PreCompact, SessionStart and SessionEnd (2026-11-16)
- **Why:** facts discussed but never written down are lost at compaction or session end. PreCompact output steers the summary to keep KB-worthy facts. SessionStart after a compaction asks for an Update while the full transcript still exists. SessionEnd leaves a marker that the next SessionStart turns into an offer. The script stays silent, costing no tokens, unless there is unrecorded work.
- **Rejected:** a Stop hook (it fires after every turn: too noisy). Relying on the user to remember (the gap this closes).
- **Status:** active

## D-011: The KB holds product and domain knowledge in `domain.md` (2026-11-16)
- **Why:** the KB is the second brain for everything an engineer keeps in their head that the code doesn't show: product, specs, domain rules, terms, config values and their reasons, not only architecture and decisions. One page to start, split by subtopic when it grows (rule 6).
- **Rejected:** separate product and domain pages from day one (more always-indexed entries before there is content to fill them).
- **Status:** active

## D-012: `CLAUDE.md` stays minimal: only always-needed rules plus the KB import (2026-11-16)
- **Why:** it loads in every session, so every line costs tokens on every turn and dilutes the rules that matter. The test for a line is whether Claude needs it in almost every session and would get it wrong without it; make-skill and maintain-kb init apply it.
- **Rejected:** putting project facts or procedures in `CLAUDE.md` (they belong in the KB or a skill and load on demand).
- **Status:** active

## D-014: One KB, in the repo; no local-only section, no project facts in auto memory (2026-11-16)
- **Why:** a second home for project facts breaks the one-home rule, so Claude's auto memory only points to the KB. Facts drift between the two, and the local half is missing on other machines, in cloud sessions and in CI. Personal notes already have built-in homes: `CLAUDE.local.md` (one project, gitignored) and `~/.claude/CLAUDE.md` (all projects). Secrets never go in either; they belong in env files or a secrets manager.
- **Rejected:** a gitignored `docs/kb/local/` section (drift, guessing where a fact goes). A KB outside the repo (not versioned with the code, so `covers` checks break, and other clones don't get it). A separate KB repo, unless knowledge is shared across many repos.
- **Status:** active

## D-015: Skills live in each project's `.claude/skills/`, not in `~/.claude/skills/` (2026-11-16)
- **Why:** a skill often needs small changes to fit a project, and a project copy can change without affecting other projects. The setup skill (D-002) will put the copies in place.
- **Rejected:** personal skills in `~/.claude/skills/`, or linking them to this repo (one project's tweak would change every project).
- **Status:** active

## D-016: Missing capabilities go through a golden rule plus the find-or-build-tool skill (2026-11-16)
- **Why:** being blocked must never end a task. Golden rule 3 makes Claude reach for the skill, and the skill makes every search, vetting and build follow the same steps and limits: search freely, install or build only after the user's yes, free only, the user enters every secret, and community tools only after a source review. Built tools live in the project, not in separate repos for now; they can be reused in other projects later.
- **Rejected:** a rule only (each agent would search and vet differently). A Stop hook that catches "I can't" (brittle text matching, and it costs something every turn).
- **Status:** active

## D-017: Keep the project clean with golden rules, one-way conventions, checks and audits (2026-11-16)
- **Why:** dead code and competing patterns get copied by the next agent, so quality drifts between agents. Three layers: golden rules 1, 2 and 4 in `CLAUDE.md`; the project's one way to do each job on the KB conventions page; and checks: the one check command plus `/simplify` and `/code-review` on each change, enforced by the Stop hook and CI (D-030, D-034), and audit-project when a feature or roadmap stage is finished. A migration too large for one change can be tracked instead (golden rule 1). Existing codebases are cleaned first and the KB is built from the clean result: only provably unused code is removed, and untested areas get tests before they are restructured. Dead-code tools wait for the code review stage.
- **Rejected:** building the KB before cleaning an existing codebase (the KB would document the mess as the way).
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
- **Why:** a fresh session starts with a clean context, isn't anchored on the work that came before, and starts only from the KB and a short brief, so every feature also tests the hand-off. The line is drawn by one test, a design choice or decision the user hasn't made yet, so agents draw it the same way; the user can still say to do it in the current session. The session that plans the feature builds it too, while the design is fresh. How the planning itself is done is left to the planning stage.
- **Rejected:** a planning subagent (it can't ask the user questions, so the design would be made without them). A separate fresh session for building (one more hand-off, and details from the design talk get lost). Planning every change in a new session (slow and costly for small fixes).
- **Status:** active

## D-023: make-skill also captures repeated work as subagents, in each project's `.claude/agents/` (2026-11-16)
- **Why:** some repeated work is better done in a separate context. make-skill already picks the mechanism (D-008), so subagents are one more row in its table, not a parallel system. A subagent is chosen only when a separate context pays for itself: lots of reading where only the conclusion matters, an independent review, restricted tools, a cheaper model, or parallel work. It must also need no user input once started, because subagents can't ask the user anything. Skills stay the default. When the main session also runs the steps, they live in a skill, and the agent is a thin wrapper that preloads it with `skills:`, so every instruction has one home. The frontmatter rules live in make-skill's `references/subagent.md`; the reasons behind them: an explicit tools list keeps an agent to its job, `model: inherit` avoids a quality drop unless cost is the point, no `memory` keeps project facts in the KB (D-014), and only agents that can't change files skip `CLAUDE.md`, so every agent that edits follows the golden rules. Agents live in each project for the reasons in D-015. The skill keeps its name: it already covers more than skills, and a rename would cost a migration for little gain.
- **Rejected:** a separate make-agent skill (a second capture flow and one more description in every session). A skill with `context: fork` as the way to run a procedure in isolation (it can set a model, but its `allowed-tools` only pre-approves tools and restricts none, and it runs in the background by default). Two ways side by side would break golden rule 1. Always loading `CLAUDE.md` into read-only agents (it costs the rules and the KB index on every run, and they change nothing those rules guard). Renaming make-skill to capture-work (a migration across the KB for a better name only).
- **Status:** active

## D-026: Branches update the KB as usual; KB conflicts are resolved at merge (2026-11-16)
- **Why:** golden rule 5 must hold on every branch, so facts are recorded while they are fresh. At merge time: the branch's new decisions are renumbered after main's highest D-number, with every reference, by a script in merge-branch. Log files use git's built-in union merge (`.gitattributes`), so log entries appended on both sides never conflict. Status and INDEX are rewritten to cover both changes. kb_check reports duplicate decision numbers and leftover conflict markers as errors, so a bad merge can't pass the checks.
- **Rejected:** only main writes the KB, with branches keeping hand-off notes (it breaks rule 5 and gives facts a second home). Branch-tagged decision IDs reserved up front (the KB holds odd IDs until the merge, and they still need renumbering). Union merge for every KB page (it silently mixes two edits to the same lines without a conflict).
- **Status:** active

## D-028: merge-branch takes a change through its PR: open when done, merge on the user's word (2026-11-16)
- **Why:** one skill keeps one description loaded and the local steps in one place. GitHub's PR merge ignores `merge=union` (domain), so part A renumbers the branch's decisions and merges the default branch in locally before the PR, which keeps logs and decision numbers conflict-free (D-026). The session merges, so the re-sync and cleanup stay in one place. Merge commits keep the branch's commit hashes, so `Audit clean at <commit>` markers stay valid and `git branch -d` keeps its not-merged check. A subagent's worktree branch is merged locally into its session's branch and reaches main with that session's PR.
- **Rejected:** a separate open-pr skill (one more description in every session, shared steps). Resolving conflicts in GitHub's UI (logs conflict, decision numbers collide, the checks never run on the resolution). GitHub auto-merge (needs a repo setting, and local main and the branch are left for a later session). Squash merges (branch hashes vanish, and branches need `-D`). Rebasing (as in D-025: conflicts per commit, force-pushes).
- **Status:** active

## D-029: A session pushes its own branch and opens its PR without asking once its checks pass (2026-11-16)
- **Why:** the PR is where the user reviews, so asking before the push adds a step without adding control. Golden rule 4 now says done means the change is in an open PR with CI green. The default branch is never pushed to, force-pushes need the user's OK, and the merge needs the user's word unless the project allows merging on green. Branch protection enforces the first for admins too and blocks force-pushes to the default branch, so Claude's token can't break those; force-pushes to other branches rest on the rule alone.
- **Rejected:** pushing when the user says "open the PR" (one more step per change). Asking before every push (a fix after review means another ask).
- **Status:** active

## D-030: CI runs the project's one check command on every PR; code review stays local; setup protects the default branch (2026-11-16)
- **Why:** each project has one command that runs its fast automated checks (here `python3 scripts/check.py`). Agents run it locally and CI runs it on a clean GitHub runner in a job named `checks`, the status the default branch requires, so the two lists can't drift. Tests that need extra setup, such as browsers, get their own job next to it. `/code-review` and `/simplify` run locally before the PR opens. Setup (merge-branch's `references/setup-github.md`) installs the workflow and, with the user's OK, protects the default branch, for admins too. Private repos need a paid GitHub plan for that (domain); without it the rules alone hold. GitHub-hosted Linux runners are free within the plan's monthly minutes.
- **Rejected:** code review inside GitHub Actions (the user rejected it; it would also need a paid API key there). The workflow file as the only home of the commands (agents would read YAML to know what to run). Commands listed on the conventions page and in the workflow with a sync test (target projects have no such test). The workflow without branch protection (nothing would stop a direct push to main).
- **Status:** active

## D-031: Data tools are per project, read-only, and used only when needed (2026-11-16)
- **Why:** MCP servers and CLIs for logs, databases, analytics and Slack can flood the context (D-004) and touch production data. find-or-build-tool already finds and installs them; it now also makes data access read-only, connects only the servers a project uses, and records usage rules on the project's conventions page: use only when needed, small results, large reads in a subagent (D-023).
- **Rejected:** a separate skill for data tools (it would duplicate find-or-build-tool). Servers connected globally for every project (their tools cost context everywhere). Rules in `CLAUDE.md` (they matter only in projects that have data tools, D-012).
- **Status:** active

## D-032: Skills point to their own files by repo path (2026-11-16)
- **Why:** a skill that an agent preloads with `skills:` may not know its base directory (domain), and one form for every skill keeps golden rule 1. Every skill lives in the project's `.claude/skills/` (D-015), so `.claude/skills/<name>/...` works in every project and worktree, for scripts, references and assets alike; in a worktree it runs that worktree's copy.
- **Rejected:** `<this skill's base directory>/...` (breaks in a preloaded skill). Both forms, by case (two ways to do one job).
- **Status:** active

## D-033: Committed tests are the "done" gate; Claude looks at the running app only when the user asks (2026-11-16)
- **Why:** committed tests give the same answer on every run, cost tokens only when they fail, stay in the repo for the next session and for CI, and survive a hand-off. They run in tiers (the table is in the verify skill), so the slow end-to-end tests run only for the flows a change touches until a feature is finished. Claude looks at the running app (built-in browser, Claude in Chrome, iOS Simulator tool) only when the user asks: the user wants it that way, and each look costs thousands of tokens and leaves nothing behind. The desktop app's Preview auto-verify makes such a look after every edit (domain), so projects turn it off. If browser automation is ever needed outside the desktop app, prefer Microsoft's Playwright CLI (`@playwright/cli`, Apache-2.0) to Playwright MCP. Microsoft's docs say it costs fewer tokens, because it keeps tool schemas and page snapshots out of the context, and recommend it for coding agents; they give no figure. Third-party benchmarks report about 4x fewer tokens per task, and one found it slower than MCP (checked 2026-11-17).
- **Rejected:** checks driven by Claude through a browser as the gate (results vary between runs, high token cost, nothing is kept). The full end-to-end suite on every change (slow; the user chose the affected tests per change). Playwright MCP installed by default (the built-in browser covers the looks the user asks for, and MCP fills the context with tool schemas and page state). Claude running reviews or tests in GitHub Actions (rejected by the user; CI runs the committed tests without Claude, D-030).
- **Status:** active

## D-034: The verify skill holds the testing procedure; a Stop hook enforces the fast checks (2026-11-16)
- **Why:** a project skill named `verify` is run by Claude Code itself before each commit (domain), and it replaces the bundled `/verify`, which drives the running app against D-033. Its per-stack setup notes sit in `references/` and load only for the stack at hand (D-004). The Stop hook enforces the checks and costs nothing when nothing changed or they pass: it runs the one check command (D-030) only when the git working state differs from the last green run, hands Claude the failure, and blocks only once per failing state, so it never loops. End-to-end tests stay out of the hook, because they are too slow for every stop.
- **Rejected:** rules on the conventions page only (no per-stack setup guide, and no run before commits). No hook (a skipped check would be caught only at review). A PostToolUse hook after every edit (tests would run many times per turn). A git pre-commit hook (the Stop hook already catches failures before Claude reports done, and also covers uncommitted work). A separate fast-check command next to the one check command (two lists of checks that drift).
- **Status:** active

## D-035: Screenshot comparison tests are opt-in per project (2026-11-16)
- **Why:** they catch visual regressions that functional tests miss, but their baseline images differ across operating systems and fonts, so they also fail for reasons unrelated to the change. The verify setup offers them for projects whose UI matters most. Baselines are committed, and Claude updates one only after the user has seen the diff image.
- **Rejected:** on by default for every UI project (more failures unrelated to the change). Never (UI-heavy projects lose a cheap regression check). Claude comparing screenshots by eye (token cost, and the result varies between runs).
- **Status:** active

## D-036: One free default tool set per stack, and every tier is one headless command (2026-11-16)
- **Why:** a default per stack makes setup quick and the same across projects, and each default is the tool its ecosystem already uses, chosen for reliable runs. The fast checks are the linter, the type checker and the unit tests, in the one check command. Web: Playwright Test, with `@axe-core/playwright` accessibility scans. Mobile: XCUITest for native iOS, Detox for React Native, Maestro for Flutter or one test set across iOS and Android. APIs: HTTP tests against the real server, validated against the OpenAPI spec when there is one. CLIs: subprocess tests. Every tier runs headless as one command, so CI runs the same commands Claude does. Community tools among these go through find-or-build-tool's vetting. Details per stack are in the verify skill's `references/`.
- **Rejected:** Cypress (WebKit support is experimental and one test can't drive two tabs; Playwright covers all three engines with one API). Selenium or WebDriver (no built-in auto-waiting, so more flaky specs). Appium (a slower layer over XCUITest and Espresso for what the native tools do directly). Pact for every API (consumer-driven contracts pay off only when other teams' services consume the API, so it stays an option for that case). No defaults, picking tools per project (each setup would redo the research).
- **Status:** active

## D-037: Skills name no project decisions or KB sections (2026-11-16)
- **Why:** skills ship to other projects (D-015), where this repo's `D-NNN` numbers mean another decision or nothing, and merge-branch's renumber script would rewrite them as references. A skill keeps the few words of reason it needs; the full reason stays in this repo's decisions. Pointers to KB pages every project has (conventions, status) are fine.
- **Rejected:** keeping the IDs as links to the reasons (wrong in every other project).
- **Status:** active

## D-038: Docs-only and KB-only changes skip `/simplify` and `/code-review`; review findings are fixed or listed in the PR (2026-11-16)
- **Why:** both reviews look at code, so on prose they cost tokens and find nothing; the one check command still runs, and kb_check covers the KB. Each finding is fixed or named in the PR body, so none is silently dropped.
- **Rejected:** both reviews on every change (cost with no findings). Leaving it to judgment (agents would differ, golden rule 1).
- **Status:** active

## D-039: Decisions that no longer apply are archived, even when nothing supersedes them (2026-11-16)
- **Why:** an active decision that is done, obsolete or folded into another still loads with the decisions page and reads as a live rule. It moves to `archive/decisions.md` with a Status line saying why, so its history stays. First applied in the lean audit: D-009 merged into D-014, D-013 and D-018 obsolete.
- **Rejected:** archiving only superseded decisions (dead entries pile up on the active page).
- **Status:** active

## D-040: Decisions and patterns change through the change-decision skill (2026-11-16)
- **Why:** research keeps changing the workflow, and each change must take the same path so nothing is half-migrated: split the research into claims, compare each with the active decisions, offer options with a recommendation, wait for the user's OK, record through maintain-kb, migrate every usage (golden rule 1), then the checks, a milestone audit and a PR. The loop fits any project (every project has a decisions page), so the skill is generic and ships with the others; in this repo the project is the workflow. It calls maintain-kb for how decisions are written and superseded, and audit-project as the final safety net, but runs its own search for the changed decision's usages first, because the audit covers only what changed since the last audit and doesn't know which decision moved. Golden rule 6 decides where the work runs; the skill is how. Writing new skills stays with make-skill, and the changelog for installed projects waits for the setup skill (D-019).
- **Rejected:** a skill for this repo only (the setup skill would need an exception, and target projects need the same loop). The name `adopt-research` (wouldn't fire on "switch from X to Y") or `change-workflow` (odd in an app project). Repeating maintain-kb's supersede rules in the skill (two homes). Relying on audit-project alone to find usages (it doesn't know what changed).
- **Status:** active

## D-041: Code is found by live search, plus a language server per language for exact locations; no stored code index (2026-11-16)
- **Why:** both read the code as it is at the moment of the question, so they are never out of date and need no refresh command the user could forget. Plain search (Grep, Glob, file reads), guided by the KB architecture page, answers "where is X handled". Where a project has a language server plugin, Claude Code's read-only LSP tool gives exact answers (a definition, every caller, the line to edit) in a few hundred tokens instead of several file reads (D-004). It is used only when an exact location is needed, so it costs nothing otherwise. Its automatic error reports stay on: they come only after an edit to a file the server handles, list only new issues, and catch type errors before the tests run. The setup skill installs the official plugin and its language server binary for each language a target project uses. This repo has none: about a thousand lines of Python, the rest Markdown.
- **Rejected:** a stored code index such as CodeGraph or vector search (a second copy of the code that drifts after a branch switch, a pull or edits made while it isn't running; the user declined CodeGraph). Turning the error reports off through our own copies of the plugins (hand-synced copies, and the instant error check is lost). No rule on when to use the LSP tool (agents would differ, golden rule 1). A language server in this repo now (too little code to pay for it). The rule in `CLAUDE.md` (D-012).
- **Status:** active

## D-042: The KB is searched by a live ranking script; no stored search index (2026-11-17)
- **Why:** the user's future projects are huge, and at hundreds of pages INDEX plus grep breaks down: grep returns dozens of unranked hits, and the index grows levels to read (D-005's Revisit). maintain-kb's `kb_search.py` reads every page when it runs and ranks its `##` sections with BM25, printing the top 5 with their best matching lines, about 10 lines (D-004). It is never out of date and needs no refresh, the user's hard constraint (as for code in D-041). Measured with the standard library only: about 0.5 s for 300 pages and under 2 s for 1,000 pages of 200 lines. One way to find a KB fact: INDEX first, then the search when INDEX names no page. The rule is a line in the KB section of `CLAUDE.md`, so every session follows it. Grep only lists every occurrence of an exact string. INDEX keeps its cap and section index pages (maintain-kb rule 6).
- **Rejected:** a SQLite FTS5 index rebuilt automatically when a page changes (still a stored copy with more code, FTS5 is missing from some Python builds, and its speed pays only at many thousands of pages). Section indexes plus grep, with no tool (unranked hits, and several index levels per lookup). Vector or embedding search (D-005: infrastructure, plus a model to install or pay for). The rule on the conventions page only (that page isn't loaded every session, so grep would stay the habit).
- **Status:** active

## D-043: A plan is complete when it passes one checklist, with core items always and the rest when they apply (2026-11-17)
- **Why:** the user starts building only from a complete, good-quality plan, and every session must judge "complete" the same way (golden rule 1). Core items, always: goal and scope (in and out), testable done criteria, every design choice settled with the user and recorded as a decision with no open questions left, ordered steps that each name their files and tests, cleanup and doc updates (golden rules 2 and 5), and readable by a new session with no chat history. Items only when they apply: a work split for parallel sessions, data migration, risks or research spikes. This scales the plan with the feature (D-003). The checklist lives in the plan-feature skill.
- **Rejected:** one fixed checklist for every feature (heavy for small ones, against D-003). A free-form plan judged by a reviewer (sessions would judge "done" differently).
- **Status:** active

## D-044: Each feature's plan is its own KB page, `docs/kb/plans/<feature>.md`, archived when the feature is done (2026-11-17)
- **Why:** sessions that plan at the same time would all edit `status.md`, conflict at merge and push it past its size cap. One page per plan holds everything a new session needs to build, is linked from the feature's line on the status page, and records progress as its steps are ticked off. When the feature is done the page moves to `archive/plans/`, and its decisions stay active.
- **Rejected:** a section on `status.md` (conflicts and size, as above). Claude Code's plan file (it lives in `~/.claude/plans` outside the repo by default, so a hand-off loses it; `plansDirectory` can move it into the repo, but its file names aren't documented and the file doesn't follow the KB page format). A GitHub issue (outside the repo, needs the network).
- **Status:** active

## D-045: A plan is checked by a script, reviewed by a fresh-context subagent, then approved by the user (2026-11-17)
- **Why:** the script (`check_plan.py`, which kb_check runs on every plan page, so the one check command covers it) catches missing sections, unfinished markers, steps without files or tests, and parts of a work split that share files. The review-plan subagent reads only the plan, the checklist and the KB, with no chat history, so it tests the hand-off for real and lists gaps and questions; the planning session fixes them. The user then approves in chat and the date goes on the page (`Status: approved <date>`). Building starts only after that. It costs one subagent run per feature.
- **Rejected:** the user's approval alone (the hand-off is never tested). A self-check by the planning session (it carries the chat history the hand-off would lose).
- **Status:** active

## D-046: Plans split parallel work by file ownership and merge order; how sessions are coordinated is left open (2026-11-17)
- **Why:** when a feature has two or more parts that can be built at once, the plan's work split names for each part the files only it may change, the parts it needs merged first, and the merge order (the order of its rows). Two writers then never change the same files (D-048). KB files and the plan page are shared, and their conflicts are settled at merge (D-026). The planning session builds one part and starts a session in its own worktree for each other part, with a brief that points at the plan page. How sessions are launched, tracked and merged together is left to the parallel-sessions stage, which can do so without changing the plan format.
- **Rejected:** nothing about splitting in plans yet (plans would need rework later). Plans that start and orchestrate sessions themselves (too early; the coordination stage owns it).
- **Status:** active

## D-047: Planning runs in the main session as a dialogue, through the plan-feature skill; subagents only read and review (2026-11-17)
- **Why:** planning is mostly questions to the user, and subagents can't ask any (D-022). In the main session it works the same in the terminal, the desktop app and the cloud, and the plan goes straight into the KB page. Subagents do only heavy reading (Explore) and the review (D-045). Plan mode isn't required; when the user is in it, the skill writes the plan page after the user leaves it.
- **Rejected:** the skill always enters plan mode (edits are truly blocked, but the plan is written twice, once in the plan file and once on the KB page, and an unattended run stops at the approval screen). Planning in a subagent (D-022).
- **Status:** active

## D-048: Every writing session works in its own worktree and reaches the default branch through a PR; hooks guard the main folder, warn on overlap and require file ownership in briefs (2026-11-17)
- **Why:** a PR gives every change one place where CI runs the checks on a clean machine and the user reviews the diff, in target projects and in this repo; nothing is committed on the default branch (from D-027). D-027 also let one session write in the main folder, a rule that relied on every agent knowing who else writes there, and it failed: a session started from another session wrote in the shared main folder. The user wants parallel sessions safe without thinking about them; their only job is to say "merge". So no session writes in the main folder (the checkout where `git rev-parse --git-dir` equals `--git-common-dir`), and merge-branch's guard hook enforces it: it refuses Edit, Write and NotebookEdit on a main-folder file and says to call EnterWorktree, and it compares each uncommitted main-folder file's status, size and modification time before and after each Bash command. Gitignored files and files outside the repo pass. The first time a session edits a file that the target branch or another worktree also changes, it gets a heads-up; merge-branch's overlap script lists the same before the PR. A start_session brief names the files the new session owns (`Owns:`), and only a read-only session may share a folder (`use_worktree: false`). Worktree setup cost is handled by `.worktreeinclude` and `worktree.symlinkDirectories`. A user working alone turns the guard off per clone with `git config claude.mainFolderWrites true`; Claude never sets it. New worktrees start from `origin/<default>` (Claude Code's default), so the starting session's brief names any unmerged work the new one needs (from D-027).
- **Rejected:** keeping a main-folder writer (the incident above; two main-folder sessions can't see each other). Guarding Edit and Write only (Bash `sed -i` and heredocs slip through). Blocking Bash commands by pattern (endless patterns, false blocks). No escape hatch (solo work would pay worktree setup every time). Allowing the main folder while no other worktree exists (two main-folder sessions would both pass). Checking the session's folder only (a worktree session writing by absolute path slips through). A new parallel-work skill (merge-branch already owns branches and worktrees). The rule in `CLAUDE.md` or conventions only (a rule alone already failed). Listing overlaps at session start (noise about files the session never touches). Lock files and a coordinator session (deferred until rules and hooks prove too little). From D-027: direct commits to main for solo work (no CI run, no review place), local merges in this repo only, `baseRef: "head"`.
- **Status:** active

## D-049: Long unattended runs use auto mode and the user's word, with no special mechanism (2026-11-17)
- **Why:** the user runs Claude Code in auto mode and says when they will be away or asleep. From that message until they are back, Claude doesn't wait, ask questions or ask permission: at each choice it takes the option it would recommend, keeps going, and lists the choices it made in the PR body and the KB log so the user can check them on return. The user's away message can also allow what normally needs their word, such as merging. The safety limits still hold: Claude never pushes the default branch or force-pushes, and anything the session's rules forbid stays forbidden.
- **Rejected:** a dedicated mechanism such as hooks that answer prompts or keep Claude working (the user sees no need; auto mode plus the message is enough). Bypass-permissions mode (it removes the safety checks auto mode keeps).
- **Status:** active

## D-050: Requirements, spec and deploy are per project; implementation needs no stage of its own (2026-11-17)
- **Why:** how a project gathers requirements, writes its spec and deploys depends on the product and its hosting, so a generic version would be a guess. Each project builds its own skill with make-skill when it needs one. Implementation starts only once planning has produced a complete, good-quality plan, and the existing pieces already cover it: the golden rules, verify, the reviews and the PR.
- **Rejected:** a generic deploy skill or requirements template in the workflow (every project differs). An implementation stage with its own rules (nothing to add beyond planning).
- **Status:** active
