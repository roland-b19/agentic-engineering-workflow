---
name: verify
description: Runs the project's committed tests for a change at the right tier (fast, affected end-to-end, or full suite), writes the tests the change needs, and sets up testing in a project that has none. Use before saying a change is done, before each commit, when a feature is finished, when the user says "test this", "run the tests", "verify" or "set up tests / e2e / screenshot tests", and when the user asks Claude to look at the running app.
---

# Verify a change

Committed tests are the "done" gate (D-033). Each tier is one command that runs headless with no prompts, so CI runs the same commands (D-036).

## 1. Find the project's checks
1. Read the Checks entry on the KB conventions page. It names the commands: the fast checks, how to run one end-to-end spec, and the full suite.
2. The fast checks are the project's one check command, the one CI runs on every PR (D-030); the verify Stop hook in `.claude/settings.json` runs it too (the arguments after `verify_hook.py`).
3. If the project has no tests, no Checks entry or no Stop hook, read `references/setup.md` and set testing up before going on.

## 2. Write the tests the change needs
Write them before running anything, in the project's existing test style (golden rule 1).
- **New or changed behaviour:** add or update a test at the lowest level that can catch it breaking (unit before integration before end-to-end). Example: a price-rounding rule gets a unit test, not a browser test.
- **A change to a user flow** (a screen, an endpoint, a CLI command a user runs): add or update the end-to-end spec for that flow. Specs are one file per flow, named after it, so the next change can find them.
- **Bug fix:** first write a test that reproduces the bug and watch it fail, then fix the code and watch it pass. A test that never failed hasn't proven it catches the bug.
- **Docs-only or comment-only change:** no new test.

## 3. Run the tier the moment calls for
| When | Run |
|---|---|
| Every change | The fast checks: linter, type checker and unit tests, chained in the project's one check command. The Stop hook also runs them when Claude stops, and blocks while they fail. |
| Before saying a change is done, and before a commit | The fast checks, plus every end-to-end spec for a flow the change touched. If you can't tell which flows it touched, run the full suite. |
| A feature or roadmap stage is finished, and before merge-branch | The full suite: every test, end-to-end and screenshot tests included, on every browser engine or device the project targets. |

Rules for every run:
- Use the quietest reporter that still names each failure (for example `--reporter=line`, `-q`). Read the full output only for a failure, so passing runs cost almost no tokens (D-004).
- Never delete, skip or loosen a failing test, or update a screenshot baseline, to get a green run. If the test is wrong, say why and ask the user first. The test may be the only thing that knows the intended behaviour.
- A test that fails, passes on a re-run and fails again is flaky: report it to the user with the spec name. Never add retries or sleeps to hide it.
- A failure the change didn't cause (it fails on the main branch too): tell the user, and don't fix it inside this change unless they say so.

## 4. Look at the running app only when the user asks
Each look costs thousands of tokens and its result isn't kept, so never start one on your own. When the user asks:
- **Web:** the desktop app's built-in browser. Read pages as text (`read_page`, `get_page_text`) and take a screenshot only for layout or visual questions. Use Claude in Chrome only when the user asks for it or the check needs their signed-in Chrome.
- **iOS (native or React Native):** the iOS Simulator tool, after the app is built.
- **API or CLI:** call it with `curl` or run the command; no browser needed.
If the look found a bug, capture it as a committed test (step 2) before fixing it, so it can't come back.

## 5. Report
Report the evidence, never just "tests pass": each command run, the tier, the pass and fail counts, any test added and the behaviour it covers, and anything not run and why (for example, no simulator on this machine).
