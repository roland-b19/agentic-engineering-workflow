# Using the installer

How to put this workflow into another project and keep it current. This page is for the user; the agent's own procedure is [SETUP.md](SETUP.md).

## Once per machine
1. `gh auth login`, with an account that can read this private repo.
2. Python 3.9 or later on the PATH as `python3`.
3. Copy the personal skill: `mkdir -p ~/.claude/skills/install-workflow && cp setup/install-workflow/SKILL.md ~/.claude/skills/install-workflow/`. Later changes to it reach you on their own: each run compares your copy with the repo's and offers to update it.

## Install in a project
1. The project is a git repo on GitHub with at least one commit pushed (for a new repo, tick "Add a README" when creating it).
2. Open a Claude Code session in the project's main folder and say "install the workflow".
3. Claude works in a worktree and asks you along the way:
   - files the project already has that differ from the workflow's (`CLAUDE.md` section, a skill, a hook entry): keep yours, take the workflow's, or mix;
   - in an existing codebase, a cleanup plan (dead code, competing patterns), changed only on your OK;
   - an interview for the knowledge base (what the product is, for whom, the decisions so far);
   - the test tools and the one check command, the CI file, and branch protection on GitHub (shown setting by setting before it changes);
   - a language server plugin for each language, the risk tier paths, and the files a worktree needs (`.env`, `node_modules`).
4. It ends with a pull request. Review it and tell Claude to merge once CI is green.
5. Start a new session in the main folder: that is when the skills and hooks load.

## Update a project
In a session in the project, say "update the workflow". If nothing changed, Claude says so and stops. Otherwise it shows a changelog (the workflow's pull requests and decisions since your last install or update), merges each shipped file three ways so your own changes stay, asks you about any conflict, applies template changes to the files made from them, and opens a pull request.

## What is copied, and what is made for the project
Copied as they are, and kept current by updates (`manifest.json` lists them):
- the skills and subagents (`.claude/skills/`, `.claude/agents/`);
- the golden rules section of `CLAUDE.md`, next to the project's own text;
- the hook entries that need no project value (KB reminder, worktree guard, PR body check);
- a few `.gitignore` lines, and `.claude/workflow.json`, which records the installed commit.

Made for the project, from its own code and your answers, by following the workflow's rules:
- the knowledge base in `docs/kb/` (from templates, filled with the project's facts);
- the tests, the check command and the CI file for the project's stack;
- the verify Stop hook, with the project's check command;
- branch protection, risk tiers, language servers and worktree files.

Nothing of this repo's own knowledge base, tests, CI or check command goes along.

## When something goes wrong
- "no access" or a failed clone: run `gh auth status`, and check the account can open this repo on GitHub.
- "no commit on GitHub": push a first commit, then ask again.
- A review finding in a copied skill or hook is listed in the PR as "report to the workflow repo", not fixed in the project: fix it here, and the next update brings it to every project.
