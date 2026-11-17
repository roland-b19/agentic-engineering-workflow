# Install or update the workflow in a project

The install-workflow personal skill follows this page from a fresh clone of the workflow repo. The **clone** is that folder; the **target** is the project the session runs in.

## Start
1. Never change the clone: no edits, commits or checkouts there. `setup/setup.py` reads only its commits, so a change there would install something the workflow repo doesn't have.
2. Compare the personal skill with this clone's copy: `diff ~/.claude/skills/install-workflow/SKILL.md <clone>/setup/install-workflow/SKILL.md`. If they differ, show the user the diff and, on their OK, copy the clone's file over the personal one. It writes outside the project, so it needs the OK every time.
3. Pick the mode: **update** when the target has `.claude/workflow.json`, otherwise **install**.
4. How to run the script, when Install step 3 or Update step 2 says so: `python3 -I <clone>/setup/setup.py <mode> <clone> <target>`, where `<target>` is what `git rev-parse --show-toplevel` prints inside the target's worktree. `-I` keeps the target's own Python files out of the import path. It prints one line per action, then a `needs you:` list, and exits 0 when the list is empty, 1 when it is not, and 2 on an error. On an error, tell the user the cause it prints; when they can fix it (a bad JSON file, a link that leads outside the project), fix it with them and run the script again.

## Install
1. **Check the target.** It is a git repo with an `origin` remote on GitHub, `gh auth status` succeeds, `python3 --version` is 3.9 or later (the workflow's scripts need it), and its default branch is on GitHub (`git ls-remote --exit-code origin HEAD`). If a check fails, tell the user what to do and stop here. With no commit on GitHub, ask the user to push one (on GitHub, tick "Add a README" when creating the repo, or push one commit): a worktree and a pull request both need a first commit on the default branch.
2. **Work in a worktree** (EnterWorktree), unless the session is already in one. The install arrives as a pull request like any other change.
3. **Copy the workflow.** Run `setup.py install`. It copies the skills and subagents, adds the golden rules section to `CLAUDE.md`, adds the hook entries that need no project value to `.claude/settings.json`, appends the `.gitignore` lines, and records the installed commit in `.claude/workflow.json`. It never overwrites a project file that differs. Settle each `needs you:` item with the user: compare the project's file, section or hook entry with the clone's, then keep one, the other, or a mix (for a hook entry, pick its fields).
4. **Set up each part.** The copied skills don't load in this session, so read each file below and follow it, in this order; when a step names a skill, read `.claude/skills/<name>/SKILL.md`.
   1. In an existing codebase (anything beyond a README), the initial cleanup in `.claude/skills/audit-project/SKILL.md`.
   2. The knowledge base: `.claude/skills/maintain-kb/references/init.md`.
   3. Testing: `.claude/skills/verify/references/setup.md`.
   4. CI and pull requests: `.claude/skills/merge-branch/references/setup-github.md`. Its first PR is this install's pull request (step 8 below), so its later steps wait for that pull request's green CI, before step 9.

   Where these steps merge a skill's `assets/hook-settings.json` into `.claude/settings.json`, `setup.py` has already added every entry without a `<...>` placeholder. Add only the missing ones: in practice verify's Stop hook, with the project's check command in place of the placeholder.
5. **Language servers.** For each language the project uses, propose that language server's plugin from the `claude-plugins-official` marketplace (such as `pyright-lsp` or `typescript-lsp`) and its server binary. Install the binary following `.claude/skills/find-or-build-tool/SKILL.md`, on the user's yes. Add the plugin to `enabledPlugins` in `.claude/settings.json`, and give the user the command each machine runs: `claude plugin install <plugin>@claude-plugins-official --scope project`.
6. **Risk tiers.** Propose the project's own paths for the KB conventions page's risk tier lists: Low for test folders; High for auth, payments, installers and data migrations. Write the ones the user approves.
7. **Worktree setup.** Ask which gitignored files a worktree needs (such as `.env`), for `.worktreeinclude`. Ask which large dependency folders (such as `node_modules`) to link with `worktree.symlinkDirectories` in `.claude/settings.json`.
8. **Open the pull request** with `.claude/skills/merge-branch/SKILL.md`. Its review runs at the High tier, because the change adds `.claude/settings.json` and hook scripts. Don't fix review findings in files under `.claude/skills/` or `.claude/agents/`: they are the workflow's own, so list them in the PR body as "report to the workflow repo", where the fix reaches every project.
9. **Tell the user** to start a new session in the project's main folder after the merge: that is when the skills and hooks load.

## Update
1. Run Install step 1's checks, then work in a worktree (EnterWorktree), unless the session is already in one.
2. Run `setup.py update`. If it prints `up to date`, tell the user, leave the worktree (ExitWorktree with `remove`) and stop. It prints a changelog: the titles of the workflow's pull requests that changed what ships, and the decisions added or superseded. Show the user that changelog. Its decision IDs are the workflow repo's, so never write them into the project's KB.
3. Then the script merges each shipped file three ways: the version installed before, the new one, and the project's copy. It keeps the project's own changes. Settle each `needs you:` item with the user:
   - A file with conflict markers: resolve them.
   - A file the workflow removed or added where the project has its own: keep it or drop it.
   - A hook entry both sides changed: pick its fields.
   - A hook entry the workflow removed but the project changed: keep it or delete it.
   - A hook asset with a placeholder: apply the change by hand.
4. For each template it lists as changed, run the `git diff` command it prints. Apply what fits to the project's files made from that template: KB pages, the KB section of `CLAUDE.md`, the CI file, the Stop hook entry.
5. Run the project's checks, then open the pull request with `.claude/skills/merge-branch/SKILL.md`; review findings in the workflow's own files are listed, not fixed, as in install step 8. A change to skills or hooks takes effect in sessions started after the merge.
