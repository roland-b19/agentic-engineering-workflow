# Archived decisions

Superseded decisions, oldest first. Each names the decision that replaced it.

## D-024: Parallel writing sessions work in git worktrees; the main folder has at most one writer (2026-11-16)
- **Why:** two sessions writing in one folder overwrite each other's files and mix their changes in one diff. A worktree gives a session its own folder on its own branch of the same repo. The rule is a count, so every agent reads it the same way: the main folder has at most one session that changes files, and every other writing session, plus any subagent that writes while another writer runs (`isolation: worktree`), works in its own worktree. Read-only sessions and subagents share the main folder. Working one session at a time needs no worktree and no merge. New worktrees branch from local main (`worktree.baseRef: "head"` in `.claude/settings.json`), so commits that aren't pushed yet are included. Uncommitted work never is, so the starting session commits first (with the user's OK) or its brief names what is missing.
- **Rejected:** a worktree for every writing session (solo work would need a merge every time). No worktrees yet (no parallel writing). Branching from origin/main, Claude Code's default (local commits that aren't pushed are silently missing; confirmed in a test worktree).
- **Status:** superseded by D-027 (2026-11-16)

## D-025: A branch's own session merges it with the merge-branch skill, then removes its worktree and branch (2026-11-16)
- **Why:** the session that made the change knows it best, so it resolves the conflicts. Once the user says to merge, it commits, merges local main into its branch, runs the checks, and fast-forwards main. If main moved in the meantime, the fast-forward fails and the session merges again, so two merges can't overwrite each other. Merging main in rewrites no history, so it also works for pushed branches. Then it deletes the branch and leaves the worktree for removal by the tool that made it (golden rule 2). audit-project's dead scan also lists merged branches, leftover worktrees and stale worktree entries, because the desktop app keeps a session's branch after archiving it. Unmerged or abandoned work is removed only after the user's OK.
- **Rejected:** rebasing onto main (conflicts can come up once per commit, and pushed branches need a force-push). GitHub pull requests (they belong to the CI and PRs stage, not designed yet). Leaving cleanup to the app's archive and 30-day sweep (branches are never deleted).
- **Status:** superseded by D-028 (2026-11-16)
