---
summary: Decisions on branches, worktrees, pull requests, CI and merging.
last_verified: 2026-11-17
---

# Decisions: Git and PRs

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-029: A session pushes its own branch and opens its PR without asking once its checks pass (2026-11-16)
- **Why:** the PR is where the user reviews, so asking before the push adds a step without adding control. Golden rule 4 now says done means the change is in an open PR with CI green. The default branch is never pushed to, force-pushes need the user's OK, and the merge needs the user's word unless the project allows merging on green. Branch protection enforces the first for admins too and blocks force-pushes to the default branch, so Claude's token can't break those; force-pushes to other branches rest on the rule alone.
- **Rejected:** pushing when the user says "open the PR" (one more step per change). Asking before every push (a fix after review means another ask).
- **Status:** active

## D-051: CI runs the project's one check command on every PR; AI review stays local; setup protects the default branch (2026-11-17)
- **Why:** each project has one command that runs its fast automated checks (here `python3 scripts/check.py`). Agents run it locally and CI runs it on a clean GitHub runner in a job named `checks`, the status the default branch requires, so the two lists can't drift. End-to-end tests stay out of CI: they run locally at a feature's end (D-079). The AI review runs locally before the PR opens (D-080). Claude's GitHub Action could run them in CI on the user's subscription (`CLAUDE_CODE_OAUTH_TOKEN`, domain), so a paid key is no longer the reason: a CI review would spend tokens a second time on a diff already reviewed, and the user's personal token would sit in the repo's secrets. Setup (merge-branch's `references/setup-github.md`) installs the workflow and, with the user's OK, protects the default branch, for admins too. Private repos need a paid GitHub plan for that (domain); without it the rules alone hold. GitHub-hosted Linux runners are free within the plan's monthly minutes. (From D-030.)
- **Rejected:** code review inside GitHub Actions (double token use, a personal token as a repo secret). The managed Code Review service (Team and Enterprise plans only, billed on usage credits on top of the plan, domain). The workflow file as the only home of the commands (agents would read YAML to know what to run). Commands listed on the conventions page and in the workflow with a sync test (target projects have no such test). The workflow without branch protection (nothing would stop a direct push to main).
- **Status:** active
