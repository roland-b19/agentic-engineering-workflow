---
name: change-decision
description: Turns research, an article or an idea the user brings into changed project decisions. It compares each claim with the active decisions, proposes what to adopt with options and a recommendation, and on the user's OK supersedes or adds decisions and migrates every usage. Use when the user shares research or an article, asks "should we adopt X" or "switch from X to Y", or wants to change a decision, rule or convention.
argument-hint: "[research text, file or link]"
---

# Change a decision

Every change to how the project works takes the same path, so that nothing ends up half-migrated: compare, decide with the user, record, migrate, check. Golden rule 6 decides whether this runs in a new session, and this skill says how it runs.

## 1. Take the research in
1. Read what the user brought: chat text, a file or a link. If you can't open it, golden rule 3 applies.
2. Split it into **claims**. A claim is one recommendation or fact that could change how the project works, for example "run the tests in a Stop hook" or "the Playwright CLI uses fewer tokens than Playwright MCP". Drop background that recommends nothing.
3. Check each claim that a decision would rest on against a primary source: the tool's current official docs, its source code, or a measurement you run. Mark each claim **verified**, **contradicted** or **unverified**, because articles go stale and the decision outlives them.

## 2. Compare with the decisions
Read the decision pages in `docs/kb/decisions/` for the claims' areas, the KB conventions page, and the KB pages that the index points to for the claims' areas. Give each claim exactly one verdict:
- **Covered:** an active decision already says this. Name the decision. Nothing changes.
- **Conflicts:** it contradicts or changes an active decision. Name the decision.
- **New:** no decision covers it.
- **Doesn't apply:** it is outside what the project does (the KB domain page says what that is), or it rests on a contradicted claim.

Also search `docs/kb/archive/decisions.md` and the **Rejected** lines of the active decisions. If a claim was already rejected, give the old reason, and propose it again only when the claim brings a reason the old decision didn't weigh.

## 3. Propose, then wait
1. Send one compact table: claim, the current decision (or "none"), the verdict, and your recommendation. Keep each cell to one short line so it reads on a phone.
2. For each claim with the verdict Conflicts or New, give 2–3 options with their strengths and tradeoffs, and your recommendation. Do your own research rather than agreeing with the user's first idea. Name what each option would touch: the rules, skills, KB pages, scripts and tests to migrate. If a migration would touch more than 20 files, add the option of tracking it instead (golden rule 1).
3. Ask in the chat and wait. Change nothing until the user says their questions are done and approves specific items. They may approve only some. A change to a rule or convention always needs this approval (golden rule 5). If they approve nothing, report the verdicts and stop.

## 4. Record the decisions
Follow maintain-kb **Update** for each approved item. It owns how decisions are written, superseded and archived. Each new decision lists as **Rejected** the options the user didn't pick, and the old decision it replaces. Changes to how the project does a job, and newly deprecated patterns, go on the KB conventions page.

## 5. Migrate every usage
1. For each decision that was superseded or changed, and each pattern a new decision replaces (even one no decision recorded), list its usages:
   - **Its ID**, if it has one: `git grep -n -w "D-NNN"`. Every hit outside `docs/kb/archive/` and `docs/kb/log/` is a usage. History stays as it was written.
   - **Its substance:** pick 2–4 terms that identify the old rule or pattern (command, file, setting or hook names, key phrases) and run `git grep -n -i -e "<term>" -e "<term>"`. Look in every kind of file: `CLAUDE.md`, skills and agents, KB pages, scripts, hooks and settings, tests, CI config and docs.
   - With more than 5 files to read, give the reading to Explore subagents and ask for paths and line numbers, not file contents.
2. Bring each usage in line with the new decision. Skills and agents name no decision IDs, because they are copied into other projects where the IDs mean something else. Give the reason in a few words instead.
3. Update the tests that assert the old behaviour, and write the tests the change needs, as the verify skill says.
4. Change both sides of every hand-synced copy that the KB conventions page lists, in the same commit.
5. If the migration touches more than 20 files and the user chose to track it, mark the old pattern as deprecated on the conventions page and list its remaining usages on the status page (golden rule 1).

## 6. Verify
1. Run the searches from step 5.1 again. The only hits left are in `docs/kb/archive/`, `docs/kb/log/`, the new decision's entry, or the tracked usages listed on the status page.
2. Run the checks on the KB conventions page and fix what fails.
3. Commit, then run audit-project as a milestone audit. It catches leftovers the searches missed, and its last step opens the PR with merge-branch.

## 7. Report
In 3–5 lines: the decisions added and superseded, how many usages were migrated, what is tracked as a migration, the claims you didn't adopt and why, and the PR link.
