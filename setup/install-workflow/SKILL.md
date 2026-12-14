---
name: install-workflow
description: Installs the agentic engineering workflow (skills, golden rules, model choice and knowledge base) into the current project, or updates an installed one to the latest version. Use when the user says "install the workflow", "set up the workflow in this project" or "update the workflow".
---

# Install or update the workflow

The workflow's own repo holds the procedure, so it stays current: this skill only fetches it.

1. Run `gh auth status`. If it fails, ask the user to run `gh auth login` and stop here.
2. Make a new, empty folder in the session's scratchpad directory (or a new temporary folder when there is none). Clone the workflow repo into it: `gh repo clone roland-b19/agentic-engineering-workflow <folder>/workflow`. Keep it a full clone (no `--depth`): an update needs the commit that was installed before. If the clone fails, show the user gh's error (most often, no network access or a wrong repository address) and stop.
3. Read `<folder>/workflow/setup/SETUP.md` and follow it, with the current project as the target.
4. When `SETUP.md`'s steps are done (the pull request is open, or the update found nothing to do), remove the folder made in step 2.
