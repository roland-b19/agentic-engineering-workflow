# Archived decisions

Superseded and obsolete decisions, in the order they were archived. Each Status line says why.

## D-024: Parallel writing sessions work in git worktrees; the main folder has at most one writer (2026-11-16)
- **Why:** two sessions writing in one folder overwrite each other's files and mix their changes in one diff. A worktree gives a session its own folder on its own branch of the same repo. The rule is a count, so every agent reads it the same way: the main folder has at most one session that changes files, and every other writing session, plus any subagent that writes while another writer runs (`isolation: worktree`), works in its own worktree. Read-only sessions and subagents share the main folder. Working one session at a time needs no worktree and no merge. New worktrees branch from local main (`worktree.baseRef: "head"` in `.claude/settings.json`), so commits that aren't pushed yet are included. Uncommitted work never is, so the starting session commits first (with the user's OK) or its brief names what is missing.
- **Rejected:** a worktree for every writing session (solo work would need a merge every time). No worktrees yet (no parallel writing). Branching from origin/main, Claude Code's default (local commits that aren't pushed are silently missing; confirmed in a test worktree).
- **Status:** superseded by D-027 (2026-11-16)

## D-025: A branch's own session merges it with the merge-branch skill, then removes its worktree and branch (2026-11-16)
- **Why:** the session that made the change knows it best, so it resolves the conflicts. Once the user says to merge, it commits, merges local main into its branch, runs the checks, and fast-forwards main. If main moved in the meantime, the fast-forward fails and the session merges again, so two merges can't overwrite each other. Merging main in rewrites no history, so it also works for pushed branches. Then it deletes the branch and leaves the worktree for removal by the tool that made it (golden rule 2). audit-project's dead scan also lists merged branches, leftover worktrees and stale worktree entries, because the desktop app keeps a session's branch after archiving it. Unmerged or abandoned work is removed only after the user's OK.
- **Rejected:** rebasing onto main (conflicts can come up once per commit, and pushed branches need a force-push). GitHub pull requests (they belong to the CI and PRs stage, not designed yet). Leaving cleanup to the app's archive and 30-day sweep (branches are never deleted).
- **Status:** superseded by D-028 (2026-11-16)

## D-009: Claude's auto memory holds no project facts; the KB is the single source (2026-11-16)
- **Why:** one home per fact. Auto memory now only points to the KB.
- **Status:** merged into D-014 (2026-11-16, D-039)

## D-013: The project is a private GitHub repo (2026-11-16)
- **Why:** history and review for every workflow change, and git is what lets the KB check flag stale pages through `covers`.
- **Status:** obsolete (2026-11-16): the GitHub repo is part of the PR flow now, D-027 to D-030 (D-039)

## D-018: The fresh-agent hand-off test is a one-time check of the workflow itself (2026-11-16)
- **Why:** it proves that a new agent with no chat history can continue from the repo alone and answer the hard cases the same way. Running it once in this project validates the design; repeating it would cost tokens for no new information.
- **Rejected:** shipping it as a skill or rerunning it at milestones (the audit and golden rule 4 already cover ongoing hand-off readiness).
- **Status:** obsolete (2026-11-16): the one-time test ran, see log 2026-11 (D-039)

## D-027: Every change reaches the default branch through a GitHub pull request; parallel writers still use worktrees (2026-11-16)
- **Why:** a PR gives every change one place where CI runs the checks on a clean machine and the user reviews the diff. It applies to target projects and to this repo, so the flow is tested here before it ships. Nothing is committed on the default branch. The main folder still has at most one writing session; it creates its branch in place (`git switch -c claude/<topic>`) before its first commit, and switches back to the default branch after the merge. Every other writing session, plus any subagent that writes while another writer runs (`isolation: worktree`), works in its own worktree, as before. New worktrees start from `origin/<default>` (Claude Code's default), since everything on the default branch is pushed now. Uncommitted or unmerged work is never in a new worktree, so the starting session's brief names what is missing.
- **Rejected:** direct commits to main for solo work, as D-024 allowed (no CI run and no review place). Always a worktree, even for the main-folder session (every task pays worktree setup: copied env files, dependency installs). Local merges in this repo only (two merge modes to keep, and the PR mode untested until setup ships). Keeping `baseRef: "head"` (while the main folder is on a branch, new worktrees would start from that branch).
- **Status:** superseded by D-048 (2026-11-17)

## D-030: CI runs the project's one check command on every PR; code review stays local; setup protects the default branch (2026-11-16)
- **Why:** each project has one command that runs its fast automated checks (here `python3 scripts/check.py`). Agents run it locally and CI runs it on a clean GitHub runner in a job named `checks`, the status the default branch requires, so the two lists can't drift. Tests that need extra setup, such as browsers, get their own job next to it. `/code-review` and `/simplify` run locally before the PR opens. Setup (merge-branch's `references/setup-github.md`) installs the workflow and, with the user's OK, protects the default branch, for admins too. Private repos need a paid GitHub plan for that (domain); without it the rules alone hold. GitHub-hosted Linux runners are free within the plan's monthly minutes.
- **Rejected:** code review inside GitHub Actions (the user rejected it; it would also need a paid API key there). The workflow file as the only home of the commands (agents would read YAML to know what to run). Commands listed on the conventions page and in the workflow with a sync test (target projects have no such test). The workflow without branch protection (nothing would stop a direct push to main).
- **Status:** superseded by D-051 (2026-11-17)

## D-038: Docs-only and KB-only changes skip `/simplify` and `/code-review`; review findings are fixed or listed in the PR (2026-11-16)
- **Why:** both reviews look at code, so on prose they cost tokens and find nothing; the one check command still runs, and kb_check covers the KB. Each finding is fixed or named in the PR body, so none is silently dropped.
- **Rejected:** both reviews on every change (cost with no findings). Leaving it to judgment (agents would differ, golden rule 1).
- **Status:** superseded by D-052 and D-053 (2026-11-17)

## D-019: Installed projects get workflow changes through a versioned update mode in the setup skill (2026-11-16)
- **Why:** agentic engineering keeps changing, so the workflow will too. Each project has its own copy of the skills (D-015), so a change made here doesn't reach it. This repo gets a version number and a changelog, the setup skill records which version it installed in the target project, and its update mode shows what changed since that version and merges it in, keeping the project's own adaptations. The user will use the workflow in other projects only once it's finished, so this is built together with the setup skill, not before.
- **Rejected:** linking projects to this repo's skills (D-015). Re-running setup to copy everything again (overwrites each project's adaptations, and nothing records what changed).
- **Status:** superseded by D-071 (2026-11-17)

## D-002: Package the workflow as a setup skill later (2026-11-16)
- **Why:** one simple install into any new project, adapted to its stack.
- **Rejected:** copying files by hand (error-prone, and copies drift apart).
- **Status:** superseded by D-069 (2026-11-17)

## D-033: Committed tests are the "done" gate; Claude looks at the running app only when the user asks (2026-11-16)
- **Why:** committed tests give the same answer on every run, cost tokens only when they fail, stay in the repo for the next session and for CI, and survive a hand-off. They run in tiers (the table is in the verify skill), so the slow end-to-end tests run only for the flows a change touches until a feature is finished. Claude looks at the running app (built-in browser, Claude in Chrome, iOS Simulator tool) only when the user asks: the user wants it that way, and each look costs thousands of tokens and leaves nothing behind. The desktop app's Preview auto-verify makes such a look after every edit (domain), so projects turn it off. If browser automation is ever needed outside the desktop app, prefer Microsoft's Playwright CLI (`@playwright/cli`, Apache-2.0) to Playwright MCP. Microsoft's docs say it costs fewer tokens, because it keeps tool schemas and page snapshots out of the context, and recommend it for coding agents; they give no figure. Third-party benchmarks report about 4x fewer tokens per task, and one found it slower than MCP (checked 2026-11-17).
- **Rejected:** checks driven by Claude through a browser as the gate (results vary between runs, high token cost, nothing is kept). The full end-to-end suite on every change (slow; the user chose the affected tests per change). Playwright MCP installed by default (the built-in browser covers the looks the user asks for, and MCP fills the context with tool schemas and page state). Claude running reviews or tests in GitHub Actions (rejected by the user; CI runs the committed tests without Claude, D-051).
- **Status:** superseded by D-073 (2026-11-17)

## D-045: A plan is checked by a script, reviewed by a fresh-context subagent, then approved by the user (2026-11-17)
- **Why:** the script (`check_plan.py`, which kb_check runs on every plan page, so the one check command covers it) catches missing sections, unfinished markers, steps without files or tests, and parts of a work split that share files. The review-plan subagent reads only the plan, the checklist and the KB, with no chat history, so it tests the hand-off for real and lists gaps and questions; the planning session fixes them. The user then approves in chat and the date goes on the page (`Status: approved <date>`). Building starts only after that. It costs one subagent run per feature.
- **Rejected:** the user's approval alone (the hand-off is never tested). A self-check by the planning session (it carries the chat history the hand-off would lose).
- **Status:** superseded by D-074 (2026-11-17)

## D-040: Decisions and patterns change through the change-decision skill (2026-11-16)
- **Why:** research keeps changing the workflow, and each change must take the same path so nothing is half-migrated: split the research into claims, compare each with the active decisions, offer options with a recommendation, wait for the user's OK, record through maintain-kb, migrate every usage (golden rule 1), then the checks, a milestone audit and a PR. The loop fits any project (every project has a decisions page), so the skill is generic and ships with the others; in this repo the project is the workflow. It calls maintain-kb for how decisions are written and superseded, and audit-project as the final safety net, but runs its own search for the changed decision's usages first, because the audit covers only what changed since the last audit and doesn't know which decision moved. Golden rule 6 decides where the work runs; the skill is how. Writing new skills stays with make-skill, and installed projects get their changelog from the installer (D-071).
- **Rejected:** a skill for this repo only (the installer would need an exception, and target projects need the same loop). The name `adopt-research` (wouldn't fire on "switch from X to Y") or `change-workflow` (odd in an app project). Repeating maintain-kb's supersede rules in the skill (two homes). Relying on audit-project alone to find usages (it doesn't know what changed).
- **Status:** superseded by D-075 (2026-11-17)
