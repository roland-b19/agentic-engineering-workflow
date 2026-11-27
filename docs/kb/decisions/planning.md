---
summary: Decisions on planning features: new sessions, plan pages, checks, review and work splits.
last_verified: 2026-11-17
---

# Decisions: Planning

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-043: A plan is complete when it passes one checklist, with core items always and the rest when they apply (2026-11-17)
- **Why:** the user starts building only from a complete, good-quality plan, and every session must judge "complete" the same way (golden rule 1). Core items, always: goal and scope (in and out), testable done criteria, every design choice settled with the user and recorded as a decision with no open questions left, ordered steps that each name their files and tests, cleanup and doc updates (golden rules 2 and 5), and readable by a new session with no chat history. Items only when they apply: a work split for parallel sessions, data migration, risks or research spikes. This scales the plan with the feature (D-003). The checklist lives in the plan-feature skill.
- **Rejected:** one fixed checklist for every feature (heavy for small ones, against D-003). A free-form plan judged by a reviewer (sessions would judge "done" differently).
- **Status:** active

## D-044: Each feature's plan is its own KB page, `docs/kb/plans/<feature>.md`, deleted when the feature is done (2026-11-17)
- **Why:** sessions that plan at the same time would all edit `status.md`, conflict at merge and push it past its size cap. One page per plan holds everything a new session needs to build, is linked from the feature's line on the status page, and records progress as its steps are ticked off. When the feature is done the page is deleted (D-082), and its decisions stay active.
- **Rejected:** a section on `status.md` (conflicts and size, as above). Claude Code's plan file (it lives in `~/.claude/plans` outside the repo by default, so a hand-off loses it; `plansDirectory` can move it into the repo, but its file names aren't documented and the file doesn't follow the KB page format). A GitHub issue (outside the repo, needs the network).
- **Status:** active

## D-047: Planning runs in the main session as a dialogue, through the plan-feature skill; subagents only read and review (2026-11-17)
- **Why:** planning is mostly questions to the user, and subagents can't ask any (domain). In the main session it works the same in the terminal, the desktop app and the cloud, and the plan goes straight into the KB page. Subagents do only heavy reading (Explore) and a plan review when the user asks for one (D-081). Plan mode isn't required; when the user is in it, the skill writes the plan page after the user leaves it.
- **Rejected:** the skill always enters plan mode (edits are truly blocked, but the plan is written twice, once in the plan file and once on the KB page, and an unattended run stops at the approval screen). Planning in a subagent (it can't ask the user anything).
- **Status:** active

## D-081: A feature is planned in the session where it comes up; the plan is reviewed only when the user asks (2026-11-27)
- **Why:** starting a new session for every feature (golden rule 6) and an automatic fresh-context review of complex plans (two rounds took about 5 minutes) slowed the user down. Golden rule 6 now says only that a new feature starts with a plan made with plan-feature and approved by the user. `check_plan.py` and the checklist still check every plan, and the review-plan agent runs when the user asks for a review.
- **Rejected:** keeping the review for plans with more than 5 steps (most plans have that many, so it would still run almost every time). Dropping the review-plan agent (the user may still want a review with no chat history).
- **Status:** active
