---
summary: Decisions on keeping the code clean, testing, and reviewing changes.
last_verified: 2026-11-17
---

# Decisions: Quality

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`.

## D-017: Keep the project clean with golden rules, one-way conventions, checks and audits (2026-11-16)
- **Why:** dead code and competing patterns get copied by the next agent, so quality drifts between agents. Three layers: golden rules 1, 2 and 4 in `CLAUDE.md`; the project's one way to do each job on the KB conventions page; and checks: the one check command plus the review-change skill on each change, enforced by the Stop hook, CI and the PR body hook (D-034, D-051, D-055), and audit-project when a feature or roadmap stage is finished. A migration too large for one change can be tracked instead (golden rule 1). Existing codebases are cleaned first and the KB is built from the clean result: only provably unused code is removed, and untested areas get tests before they are restructured. Dead-code tools: D-058.
- **Rejected:** building the KB before cleaning an existing codebase (the KB would document the mess as the way).
- **Status:** active

## D-020: The workflow's scripts have regression tests (2026-11-16)
- **Why:** they make changing the workflow safe. `tests/` holds standard-library `unittest` tests for the workflow's scripts, plus a test that the hand-synced copies still match. Writing them found a bug: an unreadable session-end marker was never removed.
- **Rejected:** one-off fixtures in a scratch folder (lost after one use). pytest (an install for no gain at this size). Tests inside each skill's folder (the synced-copies test is repo-wide, and one place to run them keeps the check to one command).
- **Status:** active

## D-033: Committed tests are the "done" gate; Claude looks at the running app only when the user asks (2026-11-16)
- **Why:** committed tests give the same answer on every run, cost tokens only when they fail, stay in the repo for the next session and for CI, and survive a hand-off. They run in tiers (the table is in the verify skill), so the slow end-to-end tests run only for the flows a change touches until a feature is finished. Claude looks at the running app (built-in browser, Claude in Chrome, iOS Simulator tool) only when the user asks: the user wants it that way, and each look costs thousands of tokens and leaves nothing behind. The desktop app's Preview auto-verify makes such a look after every edit (domain), so projects turn it off. If browser automation is ever needed outside the desktop app, prefer Microsoft's Playwright CLI (`@playwright/cli`, Apache-2.0) to Playwright MCP. Microsoft's docs say it costs fewer tokens, because it keeps tool schemas and page snapshots out of the context, and recommend it for coding agents; they give no figure. Third-party benchmarks report about 4x fewer tokens per task, and one found it slower than MCP (checked 2026-11-17).
- **Rejected:** checks driven by Claude through a browser as the gate (results vary between runs, high token cost, nothing is kept). The full end-to-end suite on every change (slow; the user chose the affected tests per change). Playwright MCP installed by default (the built-in browser covers the looks the user asks for, and MCP fills the context with tool schemas and page state). Claude running reviews or tests in GitHub Actions (rejected by the user; CI runs the committed tests without Claude, D-051).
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

## D-052: A script sets each change's risk tier from its changed file paths; the tier picks the reviews (2026-11-17)
- **Why:** in Anthropic's process a classifier sets the tier, not the author (domain), so an agent can't talk its own change down. review-change's `scripts/risk_tier.py` (standard library) reads the changed paths (from the merge base with the default branch to HEAD, plus uncommitted changes) and the tier lists in the "Risk tiers" entry of the KB conventions page, so each project lists its own paths. It reads the lists from the default branch's copy of that page, so a change can't lower its own tier by editing them (only a project still setting the entry up reads its working copy). With no default branch to compare against it stops with an error rather than guess. **Low:** every file matches a Low glob (docs, KB, tests); no AI review, the check command and kb_check still run (from D-038). **High:** any file matches a High glob (CI workflows, hooks and settings, auth, payments, installers, data migrations); `/code-review high`, `/security-review` and `/simplify`. **Medium:** everything else; `/code-review medium` and `/simplify`. In the globs `**` crosses folders and `*` doesn't. The user still merges every PR.
- **Rejected:** the author picks the tier (an agent would pick low). A model classifier (differs between runs, costs tokens). The lists inside the script (each project has its own paths). Both reviews on every change (from D-038: cost with no findings on prose). Leaving it to judgment (agents would differ, golden rule 1).
- **Status:** active

## D-053: Every review finding has a tag, a place, a confidence and a proof, and the PR shows them in a table (2026-11-17)
- **Why:** the tag says what happens to a finding (domain). **Important:** a bug on lines the change touched; always fixed. **Pre-existing:** a bug on lines it didn't touch; listed, never blocks. **Nit:** everything else; at most 5 small Nits fixed per round, in the changed files only, the rest listed with "cap" as the reason, so reviews don't grow into rewrites. `/code-review` prints no labels (domain), so review-change tags by these rules. Each finding cites file and line, a proof and a confidence. **High:** shown by a test that fails without the fix and passes with it, or by a command's output. **Medium:** confirmed by reading the code, with no test. **Low:** plausible but not confirmed; before it is fixed it gets a test (and becomes High), otherwise it is listed. The user wants proof and confidence visible at a glance, so the PR's Review section is a table: one row per part of the change, with the test or check that proves it works and a confidence, then one row per finding with where, tag, confidence, proof and outcome. Every finding is fixed or listed with a reason (from D-038).
- **Rejected:** findings as free text (hard to scan on a phone). The reviewer's own severity words (it prints none, and words differ between runs). Fixing every Nit (rounds never end). Blocking on pre-existing bugs (the change grows past its scope). Confidence as a percentage (false precision; no tool gives one).
- **Status:** active

## D-054: At most 3 review-fix rounds; later rounds review only the new diff (2026-11-17)
- **Why:** from Anthropic's process (domain). Round 1 reviews the whole change. Another round runs only when Important findings were fixed; it runs `/code-review <level> <last reviewed commit>..HEAD`, so only the fixes are read. `/security-review` takes no range (domain), so it runs again only after a security finding was fixed. A finding already in the PR's table is never reported again. A fix covers the whole class of bug: the agent searches the change for the same pattern and fixes every instance. If round 3 still has Important findings, the agent stops and asks the user to reconsider the approach.
- **Rejected:** reviewing until clean (it can loop, and late rounds find noise). One round (fixes go unreviewed). Re-reviewing the whole diff each round (repeated findings, token cost).
- **Status:** active

## D-055: The review-change skill runs the review; a hook checks the PR body (2026-11-17)
- **Why:** one skill holds the tier, the reviews, the tags and the rounds, so merge-branch and the conventions Checks entry point to it instead of repeating it (golden rule 1), and a review can run before there is a PR. Its PreToolUse hook on Bash `gh pr create` and `gh pr edit` refuses a `gh pr create` with no body, a body without the Summary, Testing, Risk, Review and How to revert sections, a Review without its proof table, or a Risk tier lower than the tier script computes, so a skipped review can't reach a PR. It reads the command with shlex and refuses `--fill` and a `--body` holding `$(`, pointing to `--body-file`, because a body it can't read can't be checked.
- **Rejected:** the steps inside merge-branch (already long, and review also runs without a PR). Rules on the conventions page only (rules alone failed before, D-048). A CI check on the PR body (a body edit doesn't rerun CI). A `REVIEW.md` file (local `/code-review` doesn't read it, domain; review rules live in `CLAUDE.md` and the conventions page).
- **Status:** active

## D-057: A recurring finding, or a bug that reaches main, is fixed at its source (2026-11-17)
- **Why:** a finding that comes back is a missing check (domain). Each PR's KB log entry names, in one line, the kinds of Important findings it had. When a kind shows up in two entries, or a bug reaches the default branch, the fix goes where it would have been caught (a lint rule, a test, a convention or a skill), and the log names that check.
- **Rejected:** reviewer eval sets, noise metrics and nightly reviews of old code (team scale, token cost). A separate findings file (a second home; the log already has each change).
- **Status:** active

## D-058: Dead-code tools are optional, one free tool per stack, run only in milestone audits (2026-11-17)
- **Why:** D-017 left them to this stage. audit-project's `references/dead-code.md` names one free tool per stack (for example knip, vulture, deadcode, Periphery). A project sets its tool up if it wants one, and audit-project runs it when a feature or stage is finished. It never joins the check command: these tools report code reached only by reflection, string lookups or a public API, so each hit needs judging, as golden rule 2 already asks. This repo has none: its code is a few standard-library scripts, all under test.
- **Rejected:** in the check command (false positives would block changes). Required in every project (setup cost for small stacks). Paid tools.
- **Status:** active
