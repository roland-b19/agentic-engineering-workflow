---
summary: How the user and Claude work together on this project, and design principles for workflow pieces.
last_verified: 2026-11-17
---

# Conventions

## Working together
- The user brings research (articles, experienced engineers) through the chat, and we turn it into workflow pieces.
- When asked for options, give 2–3, each with strengths and tradeoffs, and a recommendation. Do your own research rather than agreeing with the user's first idea.
- Don't build a topic until the user says their questions on it are done.
- **When the user is away:** after the user says they are away or asleep, don't wait, ask questions or ask permission until they are back. At each choice take the option you would recommend, keep going, and list the choices made in the PR body and the KB log. The user's away message can allow what normally needs their word, such as merging; the safety limits still hold (D-049).

## Design principles for workflow pieces
- **Portable:** nothing is tied to one stack or machine. Stack-specific parts are optional add-ons, because target projects are coding projects of all kinds.
- **Auto-followed:** build each piece from a mechanism Claude loads by itself (`CLAUDE.md`, skills, hooks, the KB index). A step the user must remember needs a reason in its decision (D-001).
- **Token-lean, flexible rules, lean `CLAUDE.md`:** D-004, D-003, D-012.
- **Easy to change:** a change replaces a decision (superseded, never deleted), migrates every usage (golden rule 1) and passes the tests. Installed projects get it through the installer's update mode (D-071, D-020).
- **Rules can't be misread:** follow make-skill's rule-writing standard (Write the skill), so different agents reach the same answer from the same rule (D-017).

## One way to do each job
Golden rule 1 applies to this repo too. Follow these, and change one only through the user (D-017).
- **New feature:** planned and designed in a new session, which then builds it (golden rule 6, D-022). In this repo, each new workflow stage is a new feature.
- **Planning a feature:** the plan-feature skill (D-043, D-044, D-046, D-047, D-074).
- **Changing a decision or pattern:** the user's OK first (golden rule 5), then maintain-kb Update supersedes the old decision and the same change migrates every usage (golden rule 1) (D-075).
- **New skill or subagent:** make-skill, into `.claude/skills/<name>/` or `.claude/agents/<name>.md` (D-015, D-023).
- **KB changes:** follow the maintain-kb rules: Update right after each change that alters a fact (golden rule 5), Init to build a KB, Lint to clean one up, and a fix right away when a page contradicts the code.
- **Mechanical steps:** a Python 3 script with only the standard library, in the skill's `scripts/` folder. Skills point to their own files by repo path (D-032) and name no project decisions (D-037). Two exceptions: the one check command lives where merge-branch's `references/setup-github.md` puts it, here `scripts/check.py`; and the installer, `setup/setup.py`, belongs to no skill, since a project has nothing installed before it runs (D-069).
- **Hooks:** wired in `.claude/settings.json`, running a script that lives in the skill it belongs to. The skill ships the entry as `assets/hook-settings.json` (see Gotchas).
- **Finding code:** plain search (Grep, Glob, reads) for ideas and areas, starting from the KB architecture page. Where a language server plugin is installed, use the LSP tool only when an exact location is needed: a definition, every caller or reference before changing or removing something, or the exact line to edit; never to browse. Its automatic error reports stay on. No stored code indexes (D-041).
- **Finding KB facts:** INDEX first; when it names no page, the KB search (maintain-kb SKILL.md, Search), then read the sections it points to. Grep only to list every occurrence of an exact string, such as a decision's usages (D-042).
- **Built tools:** `tools/<name>/`, plus `.mcp.json` for an MCP server (D-016).
- **Data tools** (MCP server or CLI for logs, databases, analytics, Slack): set up with find-or-build-tool, per project, read-only, used only when the task needs the data, with large reads in a subagent (D-031).
- **Tests:** `tests/test_<name>.py` with the standard library's `unittest`, one file per script or check (D-020). Writing and running them follows the verify skill: committed tests are the gate, run in tiers, end-to-end specs run only for a finished feature's flows, and Claude looks at a running app only when the user asks (D-073, D-034).
- **Parallel writing:** no session writes in the main folder; every writing session works in its own worktree (EnterWorktree, the desktop app's Worktree toggle, or `claude --worktree <name>`). merge-branch's guard hook enforces it; only the user turns it off for a clone, with `git config claude.mainFolderWrites true`. A subagent that writes while another writer uses the same folder gets its own worktree (`isolation: worktree`); its branch is handed back and merged into its session's branch, never given its own PR. A brief that starts a session names the files it owns (`Owns: <paths>`, or `Owns: nothing (read-only)`); two writers never own the same files, and only read-only sessions share a folder. A new worktree starts from `origin/main`, so what it needs must be merged first, or its brief names what is missing (D-048, D-028). The parts of a plan's work split run as sessions the way plan-feature's `references/work-split.md` says: the plan merges first, the planning session starts, tracks and merges the parts in table order, then finishes the feature (D-060 to D-068).
- **Installing or updating the workflow in a project:** the install-workflow personal skill, which follows this repo's `setup/SETUP.md` (D-069 to D-072).
- **Getting a change into main:** through a GitHub pull request, with merge-branch, by the session that made the change (golden rule 4; D-026, D-028, D-029, D-048).
- **Risk tiers:** review-change's tier script reads the two lists below from the default branch's copy of this page; a changed file in neither list is Medium (D-052).
  - **Low:** `docs/**`, `tests/**`, `**/README.md`
  - **High:** `.github/**`, `.claude/settings*.json`, `**/hook-settings.json`, `**/*_hook.py`
- **Merge on green:** off in this repo; the user says when to merge. A project that turns it on writes "on" here, and merge-branch then merges once CI is green (D-028).
- **Checks (golden rule 4):** the verify skill has run at the change's test tier, `python3 scripts/check.py` passes, and review-change has run; its PR body lists every finding as fixed or with a reason (D-052 to D-055). `scripts/check.py` is the one check command (unit tests and kb_check, every tier here, since this repo has no end-to-end tests); a new automated check goes into it, never only into CI (D-034, D-051).

Deprecated patterns: none.

## Gotchas
- The user's global git ignore excludes `.claude/`. A repo that ships `.claude/` content needs `!.claude/` in its `.gitignore` (this repo has it), or the workflow files silently stay out of git. It then also needs `.claude/worktrees/` ignored, or every worktree shows up as untracked files.
- Worktrees (facts in domain): a change to skills, hooks or settings made in one takes effect only after its PR is merged and local main updated; gitignored files a project needs (such as `.env`) go in `.worktreeinclude`, and large dependency folders in `worktree.symlinkDirectories` or the project's install command runs in the new worktree. This repo needs neither.
- Three kinds of hand-made copies: each skill's hooks in `.claude/settings.json` and in that skill's `assets/hook-settings.json` (maintain-kb, verify, merge-branch, review-change), the KB section of `CLAUDE.md` and maintain-kb's `assets/claude-md-snippet.md`, and `.github/workflows/checks.yml` and the CI template in merge-branch's `references/setup-github.md` (all but the template's stack-setup placeholder). Change both sides in the same commit; `tests/test_synced_copies.py` fails when they differ.
- A new tracked file must match exactly one glob in `setup/manifest.json`, under `ship` (installed into projects) or `repo_only`; `tests/test_setup.py` fails otherwise. A shipped script that imports another skill script sets `sys.dont_write_bytecode = True` first, since installed projects don't ignore `__pycache__/` (the same test checks it).
- The personal copy `~/.claude/skills/install-workflow/SKILL.md` is refreshed only through `setup/SETUP.md` (its Start step, on the user's OK), never edited by hand: `setup/install-workflow/SKILL.md` is its source.
