---
summary: Decisions on planning features: new sessions, plan pages, checks, review and work splits.
last_verified: 2026-11-17
---

# Decisions: Planning

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`.

## D-022: New features are planned and designed in a new session, which then builds them (2026-11-16)
- **Why:** a fresh session starts with a clean context, isn't anchored on the work that came before, and starts only from the KB and a short brief, so every feature also tests the hand-off. The line is drawn by one test, a design choice or decision the user hasn't made yet, so agents draw it the same way; the user can still say to do it in the current session. The session that plans the feature builds it too, while the design is fresh. How the planning itself is done is left to the planning stage.
- **Rejected:** a planning subagent (it can't ask the user questions, so the design would be made without them). A separate fresh session for building (one more hand-off, and details from the design talk get lost). Planning every change in a new session (slow and costly for small fixes).
- **Status:** active

## D-043: A plan is complete when it passes one checklist, with core items always and the rest when they apply (2026-11-17)
- **Why:** the user starts building only from a complete, good-quality plan, and every session must judge "complete" the same way (golden rule 1). Core items, always: goal and scope (in and out), testable done criteria, every design choice settled with the user and recorded as a decision with no open questions left, ordered steps that each name their files and tests, cleanup and doc updates (golden rules 2 and 5), and readable by a new session with no chat history. Items only when they apply: a work split for parallel sessions, data migration, risks or research spikes. This scales the plan with the feature (D-003). The checklist lives in the plan-feature skill.
- **Rejected:** one fixed checklist for every feature (heavy for small ones, against D-003). A free-form plan judged by a reviewer (sessions would judge "done" differently).
- **Status:** active

## D-044: Each feature's plan is its own KB page, `docs/kb/plans/<feature>.md`, archived when the feature is done (2026-11-17)
- **Why:** sessions that plan at the same time would all edit `status.md`, conflict at merge and push it past its size cap. One page per plan holds everything a new session needs to build, is linked from the feature's line on the status page, and records progress as its steps are ticked off. When the feature is done the page moves to `archive/plans/`, and its decisions stay active.
- **Rejected:** a section on `status.md` (conflicts and size, as above). Claude Code's plan file (it lives in `~/.claude/plans` outside the repo by default, so a hand-off loses it; `plansDirectory` can move it into the repo, but its file names aren't documented and the file doesn't follow the KB page format). A GitHub issue (outside the repo, needs the network).
- **Status:** active

## D-046: Plans split parallel work by file ownership and merge order; coordination is D-060 to D-068 (2026-11-17)
- **Why:** when a feature has two or more parts that can be built at once, the plan's work split names for each part the files only it may change, the parts it needs merged first, and the merge order (the order of its rows). Two writers then never change the same files (D-048). KB files and the plan page are shared, and their conflicts are settled at merge (D-026). The planning session builds one part and starts a session in its own worktree for each other part, with a brief that points at the plan page. How sessions are launched, tracked and merged together was left to the parallel-sessions stage, which settled it in D-060 to D-068 without changing the plan format.
- **Rejected:** nothing about splitting in plans yet (plans would need rework later). Plans that start and orchestrate sessions themselves (too early; the coordination stage owns it).
- **Status:** active

## D-047: Planning runs in the main session as a dialogue, through the plan-feature skill; subagents only read and review (2026-11-17)
- **Why:** planning is mostly questions to the user, and subagents can't ask any (D-022). In the main session it works the same in the terminal, the desktop app and the cloud, and the plan goes straight into the KB page. Subagents do only heavy reading (Explore) and the review of a complex plan (D-074). Plan mode isn't required; when the user is in it, the skill writes the plan page after the user leaves it.
- **Rejected:** the skill always enters plan mode (edits are truly blocked, but the plan is written twice, once in the plan file and once on the KB page, and an unattended run stops at the approval screen). Planning in a subagent (D-022).
- **Status:** active

## D-074: A plan is checked by a script, reviewed in a fresh context only when it is complex, then approved by the user (2026-11-17)
- **Why:** the script (`check_plan.py`, which kb_check runs on every plan page, so the one check command covers it) catches missing sections, unfinished markers, steps without files or tests, and parts of a work split that share files. The review-plan subagent reads only the plan, the checklist and the KB, with no chat history, so it tests the hand-off for real and lists gaps and questions; the planning session fixes them. The user wants it only where a plan is hard or unpredictable, so it runs when the plan has a work split, a data migration, or risks and spikes; more than 5 steps; a tool, library or service the project doesn't use yet; an area the KB doesn't describe; or the user asks. Otherwise the plan's summary says why the review was skipped. The user then approves in chat and the date goes on the page (`Status: approved <date>`). Building starts only after that.
- **Rejected:** a fresh review of every plan (D-045; a subagent run where a simple plan gives it little to find, the user's choice). The user's approval alone for every plan (a complex plan's hand-off is never tested). A self-check by the planning session (it carries the chat history the hand-off would lose).
- **Status:** active
