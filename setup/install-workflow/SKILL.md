---
name: install-workflow
description: Installs the agentic engineering workflow (skills, hooks, golden rules and knowledge base) into the current project, or updates an installed one to the latest version. Use when the user says "install the workflow", "set up the workflow in this project" or "update the workflow".
---

# Install or update the workflow

The workflow's own repo holds the procedure, so it stays current: this skill only fetches it.

1. Make a new, empty folder in the session's scratchpad directory (or a new temporary folder when there is none). Clone the workflow repo into it: `gh repo clone roland-b19/claude-code-setup <folder>/workflow`. Keep it a full clone (no `--depth`): an update needs the commit that was installed before.
2. Read `<folder>/workflow/setup/SETUP.md` and follow it, with the current project as the target.
3. Run the clone's script with `python3 -I`, as that page says. `-I` keeps the project's own Python files out of the import path.
4. Never change the clone: no edits, commits or checkouts. The script reads its commits, so a change there would install something the workflow repo doesn't have.
5. When `SETUP.md`'s steps are done (the pull request is open, or the update's checks pass), remove the folder made in step 1.
