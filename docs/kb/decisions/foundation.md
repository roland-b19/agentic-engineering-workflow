---
summary: Decisions on the workflow's foundations: mechanisms, principles, packaging, how rules change, and which stages stay per project.
last_verified: 2026-11-17
---

# Decisions: Foundation

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-001: Build the workflow from native Claude Code mechanisms (2026-11-16)
- **Why:** `CLAUDE.md`, skills, hooks and settings load automatically, so Claude follows the workflow without being told to.
- **Rejected:** a standalone guide Claude is pointed at (it isn't followed automatically and has to be re-read).
- **Status:** active

## D-003: Clear rules, not rigid gates; process scales with task size (2026-11-16)
- **Why:** the user wants a set of rules Claude follows without the workflow being too strict. A one-line fix shouldn't go through feature-sized ceremony.
- **Rejected:** strict mandatory gates for every task (too heavy for small tasks).
- **Status:** active

## D-004: Token efficiency is a design principle for every stage (2026-11-16)
- **Why:** everything loaded costs tokens on every turn, and too much context degrades quality. So: minimal always-loaded context, progressive disclosure (load detail only when needed), and scripts for mechanical steps. The user explicitly wants usage optimized to the max.
- **Rejected:** loading everything up front ("more context is always better").
- **Status:** active

## D-012: `CLAUDE.md` stays minimal: only always-needed rules plus the KB import (2026-11-16)
- **Why:** it loads in every session, so every line costs tokens on every turn and dilutes the rules that matter. The test for a line is whether Claude needs it in almost every session and would get it wrong without it; make-skill and maintain-kb init apply it.
- **Rejected:** putting project facts or procedures in `CLAUDE.md` (they belong in the KB or a skill and load on demand).
- **Status:** active

## D-021: Rules and knowledge are updated in the same change that makes them wrong (2026-11-16)
- **Why:** anything updated "later" drifts, and the next agent copies the drift. Golden rule 5 makes every change update the rules, skills, KB pages, conventions, tests and docs it made wrong or incomplete, right away. The maintain-kb Update now runs right after such a change instead of at the end of the task. The KB reminder hook and the milestone audit stay as safety nets that catch what slips through.
- **Rejected:** a Stop hook that checks after every turn (it can't tell a change that needs a KB update from one that doesn't, so it would nag and cost tokens on most turns). Updating at the end of the task (details are lost and drift builds up in between).
- **Status:** active

## D-049: Long unattended runs use auto mode and the user's word, with no special mechanism (2026-11-17)
- **Why:** the user runs Claude Code in auto mode and says when they will be away or asleep. From that message until they are back, Claude doesn't wait, ask questions or ask permission: at each choice it takes the option it would recommend, keeps going, and lists the choices it made in the PR body and the KB log so the user can check them on return. The user's away message can also allow what normally needs their word, such as merging. The safety limits still hold: Claude never pushes the default branch or force-pushes, and anything the session's rules forbid stays forbidden.
- **Rejected:** a dedicated mechanism such as hooks that answer prompts or keep Claude working (the user sees no need; auto mode plus the message is enough). Bypass-permissions mode (it removes the safety checks auto mode keeps).
- **Status:** active

## D-069: The installer is a thin personal skill that points to this repo; the procedure lives versioned in `setup/` (2026-11-17)
- **Why:** a project has nothing installed before the first install, so the entry point must live outside it: a personal skill, `~/.claude/skills/install-workflow/`, of a few lines that clones this repo with `gh repo clone` (gh is needed for PRs anyway, and it uses the user's own GitHub login) and follows `setup/SETUP.md` from the clone. The procedure, the copy script and the manifest live in this repo's `setup/` folder, versioned with the workflow, so the personal skill almost never changes; `setup/install-workflow/SKILL.md` is its source, and each run offers to refresh the installed copy when they differ. `setup/` is outside `.claude/skills/`, so it loads in no session and is never copied into projects. This is the one personal skill: the workflow's own skills stay in each project (D-015), and the installer is not one of them.
- **Rejected:** a plugin from a marketplace in this repo (native updates, but more machinery, a prefixed skill name and private-repo auth for the marketplace). No skill, only a prompt with the URL (the user must remember the URL and the wording, D-001). The procedure as a normal skill in `.claude/skills/` (its description would cost tokens in every project, and a personal and a project skill with the same name collide). D-002's setup skill shipped with the workflow, superseded here (a project has nothing installed before the first install).
- **Status:** active

## D-070: A script copies what the manifest ships; only the workflow ships, and the existing setup steps make the rest (2026-11-17)
- **Why:** copying files and merging JSON are mechanical, so `setup/setup.py` does them exactly and cheaply (D-004) and has tests; the agent makes the choices and adaptations. `setup/manifest.json` ships only the workflow: `.claude/skills/`, `.claude/agents/`, the golden rules section of `CLAUDE.md`, the hook entries of the shipped skills (all but one with a placeholder, which its skill's setup fills) and a few `.gitignore` lines. Everything else is made per project by the steps that already exist, so there is one way to do each: maintain-kb init makes the KB, verify's setup the test tools and the Stop hook, merge-branch's setup-github the check command, CI and branch protection. Every tracked file of this repo is either shipped or listed as repo-only, and a test fails otherwise, so a new file can't be silently left out.
- **Rejected:** the agent or a subagent copying file by file (costly and error-prone). Shipping this repo's `tests/` (Python tests written for this repo's layout, useless in a project of another stack) or `scripts/check.py` (each project gets its own check command).
- **Status:** active

## D-071: The installed version is a commit of this repo; updates show a generated changelog and merge three ways (2026-11-17)
- **Why:** the workflow keeps changing and each project adapts its copies (D-015). The installer records in the project's `.claude/workflow.json` the repo and the commit it installed. Update mode merges each shipped file three ways: the file at the installed commit is the base, the new one is theirs, the project's copy is ours, so adaptations stay and only real conflicts reach the user, with both sides. Hook entries merge at JSON level (entries removed upstream are removed, new ones added), and a file deleted upstream is deleted only when the project never changed it. The changelog is generated, not kept: the PR titles of the merges that touched shipped files between the two commits, plus the decisions added or superseded, so nothing has to be bumped by hand. Changed templates that projects copied into their own pages (KB templates, the CI template) are listed for the agent to apply.
- **Rejected:** a semver `VERSION` and a hand-written `CHANGELOG.md` (a chore in every PR and a second home for what the PR titles and decisions already say). Release tags at stage ends (stable points, but each release is made by hand). Overwriting and having the agent re-apply the project's diff (adaptations get lost). D-019's hand-kept version number and changelog, superseded here.
- **Status:** active

## D-078: The workflow keeps only its core: `CLAUDE.md`, the KB, plan-feature, verify and merge-branch (2026-11-27)
- **Why:** the user found the workflow slow and wants only what is essential. Kept: the golden rules (rules 2 and 3 shortened to one sentence each, no audit in rule 4), the model and effort table (D-077), the KB with maintain-kb's init, update and lint and `kb_check`, plan-feature, verify, merge-branch, the review-plan agent (D-081) and the installer (D-069 to D-071). Removed: the hooks (D-079), review-change (D-080), find-or-build-tool (golden rule 3 alone covers a missing tool), audit-project and its dead-code tools (golden rule 2 alone covers dead code), make-skill (the built-in skill-creator writes skills; new agents set `model` and `effort` from the `CLAUDE.md` table), `kb_search` and the KB reminder hook (INDEX, then grep `docs/kb/`), the per-change session log (git and the PRs hold the history; `log/` moves to `archive/log/`, and kb_check keeps D-076's rule of no staleness warning for uncommitted work), and every parallel-session piece: the guard hook, `overlap.py`, `renumber_decisions.py` and plan work splits. Branches still update the KB; when the default branch is merged in, status and INDEX are rewritten to cover both sides, and duplicate decision numbers, which kb_check reports, are renumbered by hand. merge-branch still merges the default branch in locally before the PR, uses merge commits and merges on the user's word. The installer runs maintain-kb init, verify's setup and merge-branch's setup-github in a worktree and ends in a PR, as before, without the audit and risk tier steps. Requirements, spec and deploy stay per project; a project that needs a skill for them makes it with skill-creator.
- **Rejected:** keeping every piece and only speeding up the Stop hook (the hooks and reviews still cost time on every change). Cutting the KB or the installer too (the KB is the project's memory, and the installer costs nothing during a session). Deleting the old decisions and logs (rule 4: archived, never deleted).
- **Status:** active
