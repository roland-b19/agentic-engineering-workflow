---
summary: How the user and Claude work together on this project, and design principles for workflow pieces.
last_verified: 2026-11-29
---

# Conventions

## Working together
- The user brings research (articles, experienced engineers) through the chat, and we turn it into workflow pieces.
- When asked for options, give 2–3, each with strengths and tradeoffs, and a recommendation. Do your own research rather than agreeing with the user's first idea.
- Don't build a topic until the user says their questions on it are done.
- **When the user is away:** after the user says they are away or asleep, don't wait, ask questions or ask permission until they are back. At each choice take the option you would recommend, keep going, and list the choices made in the PR body. The user's away message can allow what normally needs their word, such as merging; the safety limits still hold (D-049).

## Design principles for workflow pieces
- **Portable:** nothing is tied to one stack or machine. Stack-specific parts are optional add-ons, because target projects are coding projects of all kinds.
- **Auto-followed:** build each piece from a mechanism Claude loads by itself (`CLAUDE.md`, skills, subagents, the KB index). A step the user must remember needs a reason in its decision (D-001).
- **Core only:** the workflow keeps `CLAUDE.md`, the KB, plan-feature, verify and merge-branch; a new piece needs a reason it can't live in one of them (D-078).
- **Token-lean, flexible rules, lean `CLAUDE.md`:** D-004, D-003, D-012.
- **Easy to change:** a change replaces a decision (the old one is deleted, git history keeps it), migrates every usage (golden rule 1) and passes the tests. Installed projects get it through the installer's update mode (D-071, D-082, D-020).
- **Rules can't be misread:** write each rule so different agents reach the same answer from it: one meaning per word, a concrete condition instead of "when needed", and an example where a rule could be read two ways (D-003).

## One way to do each job
Golden rule 1 applies to this repo too. Follow these, and change one only through the user (D-075).
- **New feature:** planned with the user in the session where it comes up, with plan-feature, then built there (golden rule 6, D-081). In this repo, each new workflow stage is a new feature.
- **Planning a feature:** the plan-feature skill; the review-plan agent runs only when the user asks (D-043, D-044, D-047, D-081).
- **Changing a decision or pattern:** the user's OK first (golden rule 5), then maintain-kb Update supersedes the old decision and the same change migrates every usage (golden rule 1) (D-075).
- **New skill or subagent:** the skill-creator skill, into `.claude/skills/<name>/` or `.claude/agents/<name>.md`; a subagent sets `model` and `effort` in its frontmatter (D-015, D-077, D-078).
- **Model and effort:** every subagent and new session gets them from the table in `CLAUDE.md`, agents launched by skills included; a session does only its model's work itself and gives the other steps to subagents (D-077, D-083).
- **KB changes:** follow the maintain-kb rules: Update right after each change that alters a fact (golden rule 5), Init to build a KB, Lint to clean one up, and a fix right away when a page contradicts the code.
- **Mechanical steps:** a Python 3 script with only the standard library, in the skill's `scripts/` folder. Skills point to their own files by repo path (D-032) and name no project decisions (D-037). Two exceptions: the one check command lives where merge-branch's `references/setup-github.md` puts it, here `scripts/check.py`; and the installer, `setup/setup.py`, belongs to no skill, since a project has nothing installed before it runs (D-069).
- **Finding code:** plain search (Grep, Glob, reads) for ideas and areas, starting from the KB architecture page. Where a language server plugin is installed, use the LSP tool only when an exact location is needed: a definition, every caller or reference before changing or removing something, or the exact line to edit; never to browse. Its automatic error reports stay on. No stored code indexes (D-041).
- **Finding KB facts:** INDEX first; when it names no page, grep `docs/kb/` (D-078).
- **Tests:** `tests/test_<name>.py` with the standard library's `unittest`, one file per script or check (D-020). Writing and running them follows the verify skill: committed tests are the gate, run in tiers, and Claude looks at a running app only when the user asks (D-036, D-079).
- **Writing sessions:** each writing session works in its own worktree (EnterWorktree, the desktop app's Worktree toggle, or `claude --worktree <name>`), and two sessions never write the same files.
- **Installing or updating the workflow in a project:** the install-workflow personal skill, which follows this repo's `setup/SETUP.md` (D-069 to D-071).
- **Getting a change into main:** through a GitHub pull request, with merge-branch, by the session that made the change (golden rule 4; D-029, D-051).
- **Merge on green:** off in this repo; the user says when to merge. A project that turns it on writes "on" here, and merge-branch then merges once CI is green.
- **Checks (golden rule 4):** the verify skill has run at the change's test tier, `python3 scripts/check.py` passes, and `/code-review medium` has run on the branch, with each finding fixed or listed with a reason in the PR body's Review section (D-079, D-080). `scripts/check.py` is the one check command (unit tests and kb_check, every tier here, since this repo has no end-to-end tests); a new automated check goes into it, never only into CI (D-051).

Deprecated patterns: none.

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it), or the workflow files silently stay out of git. It then also needs `.claude/worktrees/` ignored, or every worktree shows up as untracked files.
- Worktrees (facts in domain): a change to skills or agents made in one takes effect only after its PR is merged and local main updated; gitignored files a project needs (such as `.env`) go in `.worktreeinclude`, and large dependency folders in `worktree.symlinkDirectories` or the project's install command runs in the new worktree. This repo needs neither.
- Two kinds of hand-made copies: the KB section of `CLAUDE.md` and maintain-kb's `assets/claude-md-snippet.md`, and `.github/workflows/checks.yml` and the CI template in merge-branch's `references/setup-github.md` (all but the template's stack-setup placeholder). Change both sides in the same commit; `tests/test_synced_copies.py` fails when they differ.
- A new tracked file must match exactly one glob in `setup/manifest.json`, under `ship` (installed into projects) or `repo_only`; `tests/test_setup.py` fails otherwise. A shipped script that imports another skill script sets `sys.dont_write_bytecode = True` first, since installed projects don't ignore `__pycache__/` (the same test checks it).
- The personal copy `~/.claude/skills/install-workflow/SKILL.md` is refreshed only through `setup/SETUP.md` (its Start step, on the user's OK), never edited by hand: `setup/install-workflow/SKILL.md` is its source.
