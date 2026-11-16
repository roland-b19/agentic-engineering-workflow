---
summary: What the workflow product is and who it serves, plus the Claude Code behaviour every design here depends on.
last_verified: 2026-11-16
---

# Product and domain

## Product
A portable agentic engineering workflow for Claude Code: rules, skills, hooks and a knowledge base that Claude follows by itself, end to end, in any coding project (D-001). It will ship as a setup skill that installs and adapts it to a project's stack (D-002).
- **User:** a solo developer who builds the workflow from articles and from studying experienced engineers, and then uses it in their own projects.
- **Target projects:** coding projects of any stack, so nothing may depend on one language or machine.
- **Out of scope for now:** team or multi-user features, and paid infrastructure beyond GitHub: the workflow uses GitHub and its Actions, whose branch protection on private repos needs a paid plan (D-030).

## Domain rules: how Claude Code behaves
These facts constrain every design choice. Re-check them when Claude Code updates.
- **Always loaded:** `CLAUDE.md` with everything it `@`-imports, and every skill's and subagent's `description`. A skill's body, `references/` and `scripts/` load only when it runs.
- **Subagents** run in a fresh context: no conversation history, only the delegation message, their body, the skills listed in `skills:` (full text, preloaded) and `CLAUDE.md` unless `omitClaudeMd: true`. AskUserQuestion is removed from every subagent. A skill's `context: fork` runs the skill body as a subagent's task instead; the skill's `model` then applies, while its `allowed-tools` only pre-approves tools and restricts none. Whether a preloaded skill gets its base directory is not documented. A new agent file loads within seconds, except the first one in a new `.claude/agents/` folder, which needs a new session. (Docs checked 2026-11-16, v2.1.312.)
- **Hooks** run outside the model and cost no tokens unless they print context.
  - `SessionStart` (sources `startup`, `resume`, `clear`, `compact`) can inject text with `hookSpecificOutput.additionalContext`.
  - `PreCompact` stdout on success is appended to the compaction instructions, so it can steer the summary; exit code 2 blocks compaction. It cannot make Claude act. (Verified in the v2.1.312 binary.)
  - `SessionEnd` cannot reach the model; it can only leave files for the next session.
  - `Stop` exit code 2 keeps Claude working, with the hook's stderr as the reason. Its input has `stop_hook_active` (true when Claude is already continuing because of a stop hook). Claude Code ends the turn anyway after 8 blocks in a row with no tool call between them (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). (Docs checked 2026-11-16.)
  - A session only loads hook settings from directories that had a settings file when it started. A newly created `.claude/settings.json` needs a new session.
- **Testing features** (docs checked 2026-11-16):
  - Bundled `/run` launches and drives the app, and bundled `/verify` runs the app to confirm a change, without falling back to tests. A project skill named `verify` at the repo root replaces the bundled one.
  - When a session starts with a project skill named `verify` or `simplify`, Claude is told to run it before each commit, except for changes to docs or tests only (v2.1.286+). The bundled skills don't count.
  - The desktop Preview pane's auto-verify is on by default: after each edit Claude screenshots and clicks through the app. `"autoVerify": false` at the top level of `.claude/launch.json` turns it off for a project.
  - Claude in Chrome loads its tools in every session when enabled by default, which costs context. The iOS Simulator pane is a desktop-app beta on macOS (Xcode required).
- **Auto memory** lives in `~/.claude/projects/<project>/memory/`, outside the repo. Its `MEMORY.md` index loads every session and is cut off at about 200 lines.
- **Transcripts** are JSONL files in `~/.claude/projects/<project>/`, deleted after `cleanupPeriodDays` (default 30). Each worktree path counts as its own project folder there.
- **Worktrees** (docs checked 2026-11-16, v2.1.312; parts confirmed in a test worktree):
  - `claude --worktree <name>` creates `.claude/worktrees/<name>` on branch `worktree-<name>`. The desktop app's Worktree toggle (off by default) uses the same folder with branches `claude/<name>`. A subagent with `isolation: worktree` gets one too; it is removed if the agent changed nothing, and otherwise kept until the `cleanupPeriodDays` sweep.
  - New worktrees branch from `origin/<default>` unless `worktree.baseRef` is `"head"` (the current HEAD of the folder the session started in); with the default, a local commit that isn't pushed is missing (confirmed). Uncommitted changes are never copied.
  - Gitignored files are not copied, except those listed in `.worktreeinclude` (gitignore syntax). `worktree.symlinkDirectories` links folders such as `node_modules` instead of copying them. Neither applies when a `WorktreeCreate` hook replaces git's default.
  - Project settings, hooks, skills, agents and `.mcp.json` load from the main folder, so a skill edited on a branch is not active until merged. `CLAUDE.md` and `.claude/rules` load from the worktree. `settings.local.json` and auto memory are shared across worktrees.
  - Hook input `cwd` is the worktree root. The docs say `CLAUDE_PROJECT_DIR` stays at the main folder, but a test run showed the worktree path, so hooks find their root from `cwd`.
  - EnterWorktree and ExitWorktree (keep or remove) work only on worktrees made by EnterWorktree; remove deletes the folder and its branch. Archiving a desktop session removes a clean worktree but keeps the branch; uncommitted work is kept for about 30 days.
  - With `!.claude/` in `.gitignore`, `.claude/worktrees/` shows as untracked unless it is ignored too (confirmed).

## Domain rules: how GitHub behaves
These facts constrain the PR flow (D-027 to D-030). Re-check them when GitHub changes.
- **PR merges ignore `.gitattributes` merge drivers**, including the built-in `union` (community discussion 9288, checked 2026-11-16). Only a local `git merge` uses them.
- **Branch protection** (and rulesets) work on private repos only with GitHub Pro, Team or Enterprise; GitHub Free has them on public repos only. The user's account is on Pro (checked 2026-11-16). `enforce_admins` makes the rules hold for the repo owner's token too.
- **Actions minutes** on private repos are free up to the plan's monthly allowance and need no card; Linux runners count once per minute, Windows and macOS several times over. Public repos don't use the allowance.
- **Required status checks** are named after the job (`checks`). With `strict`, a PR can merge only when its branch contains the latest base branch.

## Glossary
- **KB:** the knowledge base in `docs/kb/`, the project's "second brain".
- **Update / Init / Lint:** the three maintain-kb operations.
- **Unrecorded work:** file edits, or user prompts at or above the threshold in Configuration, made after the KB files last changed (by file modification time, so KB edits made by any tool count). It is what makes the KB reminder hook speak up.

## Configuration
- **KB hook prompt threshold: 3** (`PROMPTS_THRESHOLD` in `kb_hook.py`). Three or more user prompts since the KB last changed count as unrecorded work, even with no file edits. Fewer would flag quick questions; a discussion of three prompts usually holds a decision or a fact. Slash-command echoes, notifications and interrupts don't count as prompts.
- **KB check staleness age: 60 days** (`STALE_DAYS` in `kb_check.py`). A page not verified for longer gets a warning. The default chosen when the script was built; no further reason was recorded.
