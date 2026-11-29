---
summary: How the workflow is assembled from native Claude Code mechanisms, and where each piece lives.
covers: CLAUDE.md, .claude/**, tests/**, scripts/**, .github/**, .gitignore, setup/**
last_verified: 2026-11-29
---

# Architecture

## Building blocks
The workflow is built from Claude Code's own mechanisms, so Claude follows it automatically (D-001). Each kind of guidance goes to the cheapest mechanism that works (D-004). It keeps only its core: no hooks and no settings file (D-078).

| Mechanism | Holds | Token cost |
|---|---|---|
| `CLAUDE.md` | short always-on rules, plus the import of the KB index | every session, so keep it minimal |
| Skills (`.claude/skills/<name>/`) | multi-step procedures | the description every session; the body only when the skill runs |
| Subagents (`.claude/agents/<name>.md`) | procedures that need no user input and pay for a separate context | the description every session; the body only when it runs, in a fresh context (see domain) |
| Knowledge base (`docs/kb/`) | project memory: product and domain, decisions, state | INDEX every session; other pages on demand |

## Repo layout
- `CLAUDE.md` holds the six golden rules (D-021, D-029, D-047, D-078), the model and effort section with its table (D-077, D-083), and the KB section, which imports `docs/kb/INDEX.md` and points to the KB rules in maintain-kb (D-006). The installer ships the golden rules and model and effort sections.
- `.claude/skills/maintain-kb/` handles the KB's init, update and lint operations. `scripts/kb_check.py` runs the mechanical checks (among them a template placeholder such as `<Title>` left in a page, with the placeholder pattern that `check_plan.py` shares), and `assets/` holds a template for each page init creates (INDEX, domain, architecture, conventions, status, a decisions area), `page.md` for any later page, and `claude-md-snippet.md`, the KB section of `CLAUDE.md`.
- `.claude/skills/plan-feature/` plans a new feature with the user in the session where it comes up, writes the plan on its own page `docs/kb/plans/<feature>.md`, gets the user's approval, then builds it, one subagent per step, and deletes the page (D-043, D-044, D-047, D-081, D-083). The checklist a plan must pass sits in `references/checklist.md`, the page template in `assets/plan.md`, and `scripts/check_plan.py` checks a plan's structure; kb_check imports it for every page under `plans/`, so the one check command covers plans. `.claude/agents/review-plan.md` is the read-only subagent that reviews a plan with no chat history, when the user asks; it runs on Sonnet at high effort, set in its frontmatter (D-077, D-081).
- `.claude/skills/merge-branch/` takes a finished change into main through a GitHub PR: part A has subagents run the checks and `/code-review medium` (D-083), writes `.pr-body.md` from `assets/pr-body.md` (Summary, Testing, Review), brings the branch up to date and opens the PR; part B, in `references/merge.md` so PR-only runs don't load it, merges it and removes the branch and worktree (D-029, D-080). `references/setup-github.md` sets a project up for PRs once: its one check command, the CI workflow template, and branch protection (D-051).
- `.claude/skills/verify/` holds the testing procedure: tiers (a session hands each run to a subagent, D-083), test-writing rules, looks at the running app only on request (how, in `references/look.md`), and in `references/` the setup steps plus one page per project type (web, mobile, API, CLI) (D-035, D-036, D-079).
- `scripts/check.py` is the repo's one check command: it runs each `tests/test_*.py` file and kb_check as separate processes, all at once, and prints the output of those that fail (D-079). `.github/workflows/checks.yml` runs it in a job named `checks` on every PR. `main`'s branch protection requires that job, on a branch up to date with `main`, and holds for admins too (D-051).
- `setup/` installs and updates the workflow in other projects (D-069 to D-071). `install-workflow/SKILL.md` is the source of the user's personal skill: it clones this repo and follows `SETUP.md`, the install and update procedure. `README.md` is the user's guide: how to set up a machine, install, update, what is copied versus made for the project, and the main session's model. `manifest.json` says what ships (globs), which `CLAUDE.md` sections and `.gitignore` lines go along, and which shipped files are templates. `setup.py` does the mechanical part from the clone's commits through git: `install` copies without overwriting and puts a missing `CLAUDE.md` section after the shipped section before it; `update` merges three ways from the commit recorded in the project's `.claude/workflow.json`, prints a changelog from merge commits and decision headings, and removes from the project's `.claude/settings.json` every hook whose script the update deleted (left by installs from before D-078). It holds its own glob matcher, imports kb_check's decision-page rules, refuses a commit with no `setup/manifest.json` (one from before the installer), and refuses to write through a symbolic link that leads outside the project.
- `tests/` holds the regression tests for the workflow's scripts, the agents' frontmatter, and the check that the hand-synced copies match (D-020).
- `.gitignore` ignores `.claude/worktrees/` and `.pr-body.md`.
- `docs/kb/` is this knowledge base.
