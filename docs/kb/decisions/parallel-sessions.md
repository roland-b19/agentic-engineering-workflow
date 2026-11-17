---
summary: Decisions on launching, tracking and bringing together parallel sessions that build a plan's parts.
last_verified: 2026-11-17
---

# Decisions: Parallel sessions

Newest at the bottom. Entry format: `.claude/skills/maintain-kb/assets/decisions.md`. Superseded and obsolete decisions move to `archive/decisions.md`. The guard rails these build on (every writer in its own worktree, `Owns:` in briefs) are D-048 in [git and PRs](git-and-prs.md); the work split format is D-046 in [planning](planning.md).

## D-060: Running a plan's work split is a procedure in plan-feature, read only when a plan has parts (2026-11-17)
- **Why:** parallel sessions come from plan work splits (D-046), so the procedure belongs where the split is made. It lives in plan-feature's `references/work-split.md`, with the brief template in `assets/brief.md` and the status script in `scripts/parts_status.py`, so no new description loads in every session. Ad-hoc sessions outside a plan follow the host app's own guidance plus the guard hook's `Owns:` check (D-048). This settles what D-046 left open.
- **Rejected:** a new run-parallel skill (one more description in every session, and it repeats the desktop app's own instructions; D-048 already rejected a parallel-work skill).
- **Status:** active

## D-061: Each part of a work split is a session with its own worktree and PR; subagents work only inside a part; no cap on sessions (2026-11-17)
- **Why:** a session can ask the user questions and be steered, and each part's PR gets its own review and CI run. Subagents still do reading, reviewing and parallel pieces inside a part; a writing one gets `isolation: worktree` and is merged into its session's branch (D-048). The work split already decides how many parts run at once, and the host app has its own limit, so the workflow adds none.
- **Rejected:** parts as worktree subagents merged into one PR (subagents can't ask the user, and the PR grows large). Agent teams (experimental, terminal only, teammates get no documented worktree, domain). `/batch` (opens one PR per unit, past review-change and the `Owns:` check). Cloud sessions (they report nothing back, domain). A cap of 3 writing sessions (one more rule to remember; splits rarely pass 3 parts).
- **Status:** active

## D-062: A plan with a work split merges its approved page first; the parts start from the default branch (2026-11-17)
- **Why:** new worktrees start from `origin/<default>` (domain), so a part's session can read the plan only once it is merged. After approval the planning session opens the plan's PR (page, decisions, status line) with merge-branch, and the parts start once the user merges it. The decisions reach the default branch early, where other sessions see them. The planning session then builds part A on a new branch. It costs the user one more "merge" per feature.
- **Rejected:** parts cut from the planning session's branch with `source_branch` (desktop app only, and every part's PR shows the plan's commits until part A merges).
- **Status:** active

## D-063: A part that needs other parts starts only after they are merged into the default branch (2026-11-17)
- **Why:** it then starts from a clean default branch that holds what it builds on, in the desktop app and the terminal alike, and its PR shows only its own work. The cost is waiting, which the merge order already implies.
- **Rejected:** starting it from the needed part's branch (`source_branch`: desktop app only, and its PR shows the other part's commits until that one merges).
- **Status:** active

## D-064: Parts are tracked live from git and GitHub, found by their branch name `<feature>-<part>` (2026-11-17)
- **Why:** each part's branch carries the plan page's name and the part's letter, so `parts_status.py` reads the work split from the plan page and shows, for each part, its branch, its PR, the PR's CI state and whether it is merged, plus which parts can start and which merges next. Nothing is stored, so nothing goes stale, as with the KB search (D-042). It works the same in the desktop app and the terminal.
- **Rejected:** a status column in the plan's work split (each branch's copy says something different, and they conflict at merge). The host app's session list alone (not in the terminal, and it doesn't know the plan).
- **Status:** active

## D-065: A part reports through its PR: open, CI green, and a last message that starts with the PR link (2026-11-17)
- **Why:** the PR is durable and checked by CI, while a message can be cut short (the desktop app relays only its first 400 characters, domain) or lost. The starting session checks the PR, not the message, before it counts a part as done. Large findings go to the shared notes folder when the host gives one, and otherwise into the PR body. A part's session leaves the plan page alone; the planning session ticks its own part's steps as it builds them and the other parts' steps when it finishes the feature, after checking each merged PR, so only one branch at a time edits the plan page.
- **Rejected:** a hand-over file per part in the repo (dead once the part merges, golden rule 2). Messages only (not in the terminal, and not durable).
- **Status:** active

## D-066: One "merge" from the user in the starting session merges the parts in order; each session merges its own PR (2026-11-17)
- **Why:** the user's only job stays saying "merge" (D-048). The starting session forwards the user's words, quoted, to each part's session in the work split's order, and waits until that part is merged before the next, which then brings its branch up to date. Each session merges and cleans up its own branch with merge-branch, as D-028 says. Parts merge strictly in the table's order: the run stops at the first part whose PR isn't open and green and tells the user. A PR closed without merging goes to the user, not back to the start list. The word covers the PRs that were open when the user said it; a part that opens its PR later needs a new word, and a merge that needs a conflict resolved by hand asks again (D-056). Where sessions can't message each other (the terminal), the starting session tells the user which session to say "merge" in next.
- **Rejected:** a "merge" in each part's session every time (more work for the user, and the order is easy to get wrong). The starting session merging every PR itself (breaks D-028: the session that made the change merges it and cleans up its branch).
- **Status:** active

## D-067: The planning session finishes the feature, on a new branch, after the last part merges (2026-11-17)
- **Why:** it is the one session that sees the whole plan and every part. Once every part is merged, it ticks the done criteria, archives the plan, runs the milestone audit and opens that PR, on a branch cut from the updated default branch.
- **Rejected:** the last part's PR also finishes the feature (its session can't be sure every other part is merged, and its PR mixes two jobs).
- **Status:** active

## D-068: Parts are started with the desktop app's start_session; elsewhere the user starts them with a command the session gives (2026-11-17)
- **Why:** in the Claude desktop app, start_session starts a fresh session in its own worktree with the brief, a branch name and a handle, and its reports come back by themselves (domain). Where there is no start_session (the terminal), the starting session prints each brief and the command `claude --worktree <feature>-<part>`, and the user starts it and pastes the brief. This works everywhere with documented features only.
- **Rejected:** the starting session runs `claude --bg "<brief>"` itself, with the guard hook also checking `Owns:` there (background sessions are a research preview and untested here).
- **Status:** active
