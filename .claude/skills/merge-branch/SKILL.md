---
name: merge-branch
description: Merges a worktree branch into the main branch, then deletes the branch and its worktree. Use when the user says "merge this branch", "merge into main", "finish this worktree" or "we're done here, merge it", or to merge the branch of a subagent that ran with `isolation: worktree`.
---

# Merge a branch

Parallel writing sessions each work in a git worktree on their own branch (the parallel-writing rule on the KB conventions page). The session that made the change merges it, because it knows the change best. The user's request to merge is the OK to commit on the branch and to update the main branch; nothing else is.

## 1. Find the branch and its target
1. Run `git worktree list --porcelain`. The first `worktree` entry is the **main folder**. Every other entry is a worktree.
2. The **target** is the branch checked out in the main folder: `git -C <main folder> branch --show-current`. If it prints nothing (detached) or prints a branch other than the project's main branch, stop and ask the user which branch to merge into.
3. The **branch** is the one to merge:
   - From a worktree session: `git branch --show-current` in this session's folder.
   - For a subagent's work: the branch of the worktree path the agent reported, from the list in step 1.
   If this session is in the main folder and no subagent worktree is involved, there is nothing to merge: say so and stop.
4. The **branch folder** is that branch's worktree. Run every command in steps 2–5 there (`cd <branch folder>` or `git -C <branch folder>`).

## 2. Finish the branch's work
1. Run the maintain-kb Update for this work if it hasn't run since the last change (golden rule 5).
2. Commit everything with a message that says what the change does and why. The commit message ends with the attribution lines the session was given. If `git status --porcelain` shows files you don't recognise as this work, ask the user before committing them.

## 3. Renumber the branch's decisions
Run `python3 <this skill's base directory>/scripts/renumber_decisions.py <target>` in the branch folder.
- It gives the branch's new `D-NNN` decisions the numbers after the target's highest and rewrites every whole-word `D-NNN` it maps, in all tracked text files.
- If it prints a mapping, review `git diff`: revert any hunk where the `D-NNN` isn't a reference to a KB decision (a test fixture, another kind of ID). Then commit with the message `Renumber decisions after <target> (<old> -> <new>, ...)`.
- If it prints "nothing to renumber", go on.

## 4. Merge the target into the branch
Run `git merge <target>` in the branch folder. Merging the target in (never rebasing) keeps the branch's history, so it also works for a pushed branch.

Resolve each conflict by what both sides meant, never by taking one side whole:
- **`docs/kb/decisions.md`:** keep the target's entries, then the branch's, in number order.
- **`docs/kb/status.md` and `docs/kb/INDEX.md`:** rewrite the section so it describes the state after both changes. Do this even when git merged them without a conflict: two "current state" lines that each describe one side are wrong together.
- **`docs/kb/log/*.md`:** these merge on their own (`merge=union` in `.gitattributes`). If one conflicts anyway, keep both entries in date order.
- **Other KB pages and code:** combine both intents. When the two intents contradict each other (one side removes what the other extends, or both change one behaviour in different ways), stop and ask the user, showing both sides.

Then run `git status`, check that no file is still unmerged, and finish with `git commit --no-edit`.

## 5. Check the merged result
Run the checks listed on the KB conventions page. kb_check fails on duplicate decision numbers and leftover conflict markers, so a missed step 3 or 4 shows up here. Fix every failure and commit.
On a repeat from step 6, run the reviews in those checks only on what the new merge changed: the conflict resolutions.

## 6. Update the target
Run `git -C <main folder> merge --ff-only <branch>`.
- **It succeeds:** go on.
- **"Not possible to fast-forward":** the target moved while you worked. Go back to step 4.
- **Local changes in the main folder would be overwritten:** another session is writing there. Stop and tell the user which files block the update; don't touch them.

Never merge in the main folder any other way: a fast-forward is the only update that can't overwrite another session's merge.

## 7. Clean up
Golden rule 2: the branch and its worktree are dead once merged. Remove the worktree with the tool that made it, so that tool's own records stay right:
- **Worktree entered with EnterWorktree:** call ExitWorktree with `remove`. It deletes the folder and the branch.
- **Desktop app session:** run `git checkout --detach` in the branch folder, then `git -C <main folder> branch -d <branch>`. Tell the user the session can be archived now; archiving removes its worktree.
- **`claude --worktree` session in the terminal:** detach and delete the branch as above. Tell the user to choose remove when Claude asks about the worktree on exit.
- **A subagent's worktree:** from the main folder run `git worktree remove <branch folder>`, then `git branch -d <branch>`.

`git branch -d` refuses a branch that isn't merged into the target. Never use `-D` to get past it without the user's OK: it means some work would be lost.

## 8. Verify and report
1. `git -C <main folder> log -1 --format=%H` is the commit you merged in step 6.
2. `git branch --list <branch>` prints nothing (unless the user still has to archive or exit the session that made it).
3. `git worktree list` no longer lists the branch folder, unless removal waits on the user.

Report in 2–4 lines: the commit now on the target, the decisions renumbered, conflicts resolved and how, and any cleanup left to the user.
