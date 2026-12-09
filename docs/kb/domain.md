---
summary: What the workflow product is and who it serves, plus the Claude Code behaviour every design here depends on.
last_verified: 2026-12-09
---

# Product and domain

## Product
A portable agentic engineering workflow for Claude Code: rules, skills and a knowledge base that Claude follows by itself, end to end, in any coding project (D-001). It ships through the installer, a personal skill that copies it from this repo into a project and adapts it to the project's stack, and later brings the project up to date (D-069 to D-071).
- **User:** a solo developer who builds the workflow from articles and from studying experienced engineers, and then uses it in their own projects.
- **Target projects:** coding projects of any stack, so nothing may depend on one language or machine.
- **Out of scope for now:** team or multi-user features, and paid infrastructure beyond GitHub: the workflow uses GitHub and its Actions, whose branch protection on private repos needs a paid plan (D-051).

## Domain rules: how Claude Code behaves
These facts constrain every design choice. Re-check them when Claude Code updates.
- **Always loaded:** `CLAUDE.md` with everything it `@`-imports, and every skill's and subagent's `description`. A skill's body, `references/` and `scripts/` load only when it runs.
- **Subagents** run in a fresh context: no conversation history, only the delegation message, their body, the skills listed in `skills:` (full text, preloaded) and `CLAUDE.md` unless `omitClaudeMd: true`. AskUserQuestion is removed from every subagent. A skill's `context: fork` runs the skill body as a subagent's task instead; the skill's `model` then applies, while its `allowed-tools` only pre-approves tools and restricts none. Whether a preloaded skill gets its base directory is not documented. A new agent file loads within seconds, except the first one in a new `.claude/agents/` folder, which needs a new session. (Docs checked 2026-11-16, v2.1.312.)
- **Model and effort** (docs checked 2026-11-27): a subagent's frontmatter takes `model` (an alias such as `haiku`, `sonnet`, `opus`, a full model id, or `inherit`; omitted means the caller's model) and `effort`. The Agent tool's `model` parameter takes an alias and overrides the frontmatter. Effort carries over to a subagent only when it runs on the caller's model. The built-in Explore, Plan and general-purpose agents take the caller's model unless given one. The desktop app's `start_session` takes a model and effort at or below the caller's, for fresh sessions only, and ignores a higher one. The terminal `claude` takes `--model` and `--effort` (`claude --help`, 2026-11-27).
- **Testing features** (docs checked 2026-11-16):
  - Bundled `/run` launches and drives the app, and bundled `/verify` runs the app to confirm a change, without falling back to tests. A project skill named `verify` at the repo root replaces the bundled one.
  - When a session starts with a project skill named `verify` or `simplify`, Claude is told to run it before each commit, except for changes to docs or tests only (v2.1.286+). The bundled skills don't count.
  - The desktop Preview pane's auto-verify matters only in a project with `.claude/launch.json`, where it is on by default: after each edit Claude screenshots and clicks through the app. `"autoVerify": false` at the top level of that file turns it off. A project without the file needs nothing.
  - Claude in Chrome loads its tools in every session when enabled by default, which costs context. The iOS Simulator pane is a desktop-app beta on macOS (Xcode required).
- **Language servers (LSP)** (docs checked 2026-11-16):
  - Claude Code has a read-only `LSP` tool, used on demand: go to definition, find references, hover (type info), document and workspace symbols, implementations, call hierarchy. It reads the live code, so it is never stale.
  - Servers come from plugins. The official marketplace `claude-plugins-official` (added by default) has one per language: `clangd-lsp`, `csharp-lsp`, `gopls-lsp`, `jdtls-lsp`, `kotlin-lsp`, `lua-lsp`, `php-lsp`, `pyright-lsp`, `ruby-lsp`, `rust-analyzer-lsp`, `swift-lsp`, `typescript-lsp`. The server binary is installed separately and must be on `PATH` (for example `npm install -g typescript-language-server typescript`); without it the plugin reports `Executable not found in $PATH`.
  - `enabledPlugins` in the project's `.claude/settings.json` enables a plugin for the project but installs nothing; each machine runs `claude plugin install <name>@claude-plugins-official --scope project`. The server starts on the first edit of a matching file.
  - After each edit to a file a server handles, its new errors are reported to Claude automatically. They can be turned off only per server (`"diagnostics": false` in the plugin's `.lsp.json`), not globally.
  - Not available in cloud sessions or with `CLAUDE_CODE_SAFE_MODE=1`. pyright and rust-analyzer can use a lot of memory, and monorepos can show false unresolved-import errors. One server per file extension.
- **Auto memory** lives in `~/.claude/projects/<project>/memory/`, outside the repo. Its `MEMORY.md` index loads every session and is cut off at about 200 lines.
- **Transcripts** are JSONL files in `~/.claude/projects/<project>/`, deleted after `cleanupPeriodDays` (default 30). Each worktree path counts as its own project folder there.
- **Worktrees** (docs checked 2026-11-16, v2.1.312; parts confirmed in a test worktree):
  - `claude --worktree <name>` creates `.claude/worktrees/<name>` on branch `worktree-<name>`. The desktop app's Worktree toggle (off by default) uses the same folder with branches `claude/<name>`. A subagent with `isolation: worktree` gets one too; it is removed if the agent changed nothing, and otherwise kept until the `cleanupPeriodDays` sweep.
  - New worktrees branch from `origin/<default>` unless `worktree.baseRef` is `"head"` (the current HEAD of the folder the session started in); with the default, a local commit that isn't pushed is missing (confirmed). Uncommitted changes are never copied.
  - Gitignored files are not copied, except those listed in `.worktreeinclude` (gitignore syntax). `worktree.symlinkDirectories` links folders such as `node_modules` instead of copying them.
  - Project settings, skills, agents and `.mcp.json` load from the main folder, so a skill edited on a branch is not active until merged. `CLAUDE.md` and `.claude/rules` load from the worktree. `settings.local.json` and auto memory are shared across worktrees.
  - EnterWorktree and ExitWorktree (keep or remove) work only on worktrees made by EnterWorktree; remove deletes the folder and its branch. Archiving a desktop session removes a clean worktree but keeps the branch; uncommitted work is kept for about 30 days.
  - With `!.claude/` in `.gitignore`, `.claude/worktrees/` shows as untracked unless it is ignored too (confirmed).
- **Parallel sessions** (docs checked 2026-11-17; the desktop app's tools as seen from inside a session the same day):
  - The desktop app's `start_session` starts a session with a brief (`prompt`, plus `background` for a fresh one), in its own worktree (`use_worktree`), optionally cut from a local branch (`source_branch`), on a branch from `branch_name` (the app adds the user's prefix and a suffix: `branch_name: ps-spike-a` gave `claude/ps-spike-a-6cc78a`, confirmed 2026-11-17) and with a short handle (`name`). When a started session ends a turn, the app relays the first 400 characters of its report (its wrap-up recap, then its last message) and continues the starting session. Sessions on one machine message each other with `SendMessage`; a forwarded approval must quote the user. Cloud sessions send nothing back.
  - Subagents run in the background by default, at most 20 at once, and may nest 3 levels deep.

## Domain rules: code review
These facts constrain the review step (D-051, D-080). Sources, checked 2026-11-17: the Claude Code docs pages on local code review and GitHub Actions.
- **`/code-review [low|medium|high|xhigh|max|ultra] [--fix] [--comment] [--max-findings n|all|default] [target]`** reviews the local diff for bugs. The target can be a PR number, a branch, a path or a commit range such as `abc123..HEAD`; with none, it reviews the commits ahead of the upstream plus uncommitted changes. Higher levels report more findings, some uncertain; `max` and `ultra` start many reviewers and `ultra` runs in the cloud. Its findings carry no severity labels. It reads `CLAUDE.md`, not `REVIEW.md` (only the managed service reads that).
- **Claude's GitHub Action** runs on an API key or on a subscription token from `claude setup-token` (`CLAUDE_CODE_OAUTH_TOKEN`), which works on Pro, Max, Team and Enterprise plans. Either way the token is a repo secret, and its runs use the plan's usage.
- **The managed Code Review service** (reviews on every PR in GitHub) is for Team and Enterprise plans only and is billed on token usage through usage credits, apart from the plan's included usage.

## Domain rules: how GitHub behaves
These facts constrain the PR flow (D-029, D-051). Re-check them when GitHub changes.
- **Branch protection** (and rulesets) work on private repos only with GitHub Pro, Team or Enterprise; GitHub Free has them on public repos only. The user's account is on Pro (checked 2026-11-16). `enforce_admins` makes the rules hold for the repo owner's token too.
- **Actions minutes** on private repos are free up to the plan's monthly allowance and need no card; Linux runners count once per minute, Windows and macOS several times over. Public repos don't use the allowance.
- **Required status checks** are named after the job (`checks`). With `strict`, a PR can merge only when its branch contains the latest base branch.

## Configuration
- **KB check staleness age: 60 days** (`STALE_DAYS` in `kb_check.py`). A page not verified for longer gets a warning.
