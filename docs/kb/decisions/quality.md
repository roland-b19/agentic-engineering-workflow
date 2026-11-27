---
summary: Decisions on keeping the code clean, testing, and reviewing changes.
last_verified: 2026-11-17
---

# Decisions: Quality

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions are deleted; the one that replaces a decision names it (D-082).

## D-020: The workflow's scripts have regression tests (2026-11-16)
- **Why:** they make changing the workflow safe. `tests/` holds standard-library `unittest` tests for the workflow's scripts, plus a test that the hand-synced copies still match. Writing them found a bug: an unreadable session-end marker was never removed.
- **Rejected:** one-off fixtures in a scratch folder (lost after one use). pytest (an install for no gain at this size). Tests inside each skill's folder (the synced-copies test is repo-wide, and one place to run them keeps the check to one command).
- **Status:** active

## D-035: Screenshot comparison tests are opt-in per project (2026-11-16)
- **Why:** they catch visual regressions that functional tests miss, but their baseline images differ across operating systems and fonts, so they also fail for reasons unrelated to the change. The verify setup offers them for projects whose UI matters most. Baselines are committed, and Claude updates one only after the user has seen the diff image.
- **Rejected:** on by default for every UI project (more failures unrelated to the change). Never (UI-heavy projects lose a cheap regression check). Claude comparing screenshots by eye (token cost, and the result varies between runs).
- **Status:** active

## D-036: One free default tool set per stack, and every tier is one headless command (2026-11-16)
- **Why:** a default per stack makes setup quick and the same across projects, and each default is the tool its ecosystem already uses, chosen for reliable runs. The fast checks are the linter, the type checker and the unit tests, in the one check command. Web: Playwright Test, with `@axe-core/playwright` accessibility scans. Mobile: XCUITest for native iOS, Detox for React Native, Maestro for Flutter or one test set across iOS and Android. APIs: HTTP tests against the real server, validated against the OpenAPI spec when there is one. CLIs: subprocess tests. Every tier runs headless as one command, so CI runs the same commands Claude does. Community tools among these are installed only on the user's yes. Details per stack are in the verify skill's `references/`.
- **Rejected:** Cypress (WebKit support is experimental and one test can't drive two tabs; Playwright covers all three engines with one API). Selenium or WebDriver (no built-in auto-waiting, so more flaky specs). Appium (a slower layer over XCUITest and Espresso for what the native tools do directly). Pact for every API (consumer-driven contracts pay off only when other teams' services consume the API, so it stays an option for that case). No defaults, picking tools per project (each setup would redo the research).
- **Status:** active

## D-079: The checks run once before the PR and in CI; no Stop hook (2026-11-27)
- **Why:** the Stop hook ran the one check command (about 72 s here) at the end of every turn that changed files, which made every turn slow. The verify skill keeps the testing procedure: committed tests are the "done" gate, end-to-end specs run only for a finished feature's flows, and Claude looks at the running app only when the user asks. The one check command runs before the PR (merge-branch's checks) and in CI, which blocks the merge when it fails (D-051). `scripts/check.py` runs each test file in its own process at the same time, so it takes as long as the slowest file.
- **Rejected:** keeping the Stop hook but making it faster (it still runs on every turn). Running the tests only in CI (failures would show up only after the push).
- **Status:** active

## D-080: One `/code-review medium` before the PR replaces review-change (2026-11-27)
- **Why:** review-change ran `/simplify`, `/code-review` and, for high-risk changes, `/security-review`, in up to 3 rounds, with risk tiers, a proof table and a hook on the PR body; the user found it too slow. Now merge-branch runs `/code-review medium` once on the branch's diff, fixes each finding or says in the PR body why not, and doesn't run it again. The PR body has three sections: Summary, Testing and Review. Nothing checks the body by hook.
- **Rejected:** keeping review-change with fewer rounds (the tiers, table and hook still cost time). No review at all (CI runs only the tests, so bugs the tests miss would reach main). `/code-review high` (more findings, many uncertain, each needing a judgment).
- **Status:** active
