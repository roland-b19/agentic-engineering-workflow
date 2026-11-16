# Set up testing in a project

1. **Find what exists.** Look for test folders, test configs, linter and type-checker configs, and test scripts in the package manifest. If the project already has a runner, keep it (golden rule 1). If it has two, ask the user which one wins.
2. **Pick the tools per part of the project.** Read the reference for each kind of project it has, and only those (D-004):
   - web UI: `web.md`
   - mobile app: `mobile.md`
   - HTTP API or backend: `api.md`
   - CLI, script or library: `cli.md`
   Installing a tool follows find-or-build-tool's rules.
3. **Make each tier one command** that runs headless, with no prompts and no watch mode, so a CI job can run exactly the same command (D-036). The fast checks (linter, type checker, unit tests) are the project's one check command (D-030), such as `npm run check` or `make check`. If the project has none yet, make it as `.claude/skills/merge-branch/references/setup-github.md` step 2 says.
4. **Write a first test per tier** and see each one pass: one fast test, and one end-to-end spec for the main user flow.
5. **Wire the Stop hook.** Merge `assets/hook-settings.json` into `.claude/settings.json`, next to any hooks already there, and replace `<the one check command>` with that command: one argument per item, no shell syntax, or `sh -c '<command>'` when it needs a shell (pipes, `&&`). For example, the command ends in `verify_hook.py\" npm run check --silent`. The fast checks must finish in under a minute, since they run whenever Claude stops after a change; anything slower belongs in the end-to-end tier. Tell the user that a session started before the settings file existed won't load the hook until it is restarted.
6. **Turn off Preview auto-verify.** If the project has `.claude/launch.json`, or you create one, set the top-level key `"autoVerify": false`. Otherwise the desktop app makes Claude look at the app after every edit (D-033).
7. **Offer screenshot tests** only for a project whose UI matters most (D-035): explain that they catch visual changes but also fail when fonts or the OS differ, and add them only on the user's yes.
8. **Record it in the KB** (maintain-kb Update): the commands on the conventions page Checks entry (the one check command for the fast checks; one end-to-end spec; the full suite), and the tool choices with their reasons in decisions.
