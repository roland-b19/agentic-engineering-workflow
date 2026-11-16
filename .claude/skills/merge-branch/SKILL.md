---
name: merge-branch
description: Takes a finished change into the default branch through a GitHub pull request, then removes its branch and worktree. Use as soon as a change is done and its checks pass (golden rule 4), when the user says "open a PR", "merge this branch", "merge into main", "finish this worktree" or "we're done here, merge it", or to bring in the branch of a subagent that ran with `isolation: worktree`.
---

# Merge a branch

Every change reaches the default branch through a GitHub pull request: CI runs the project's checks on it and the user reviews the diff there (the "Getting a change into main" rule on the KB conventions page). The session that made the change runs this skill, because it knows the change best.

What allows what:
- A finished change (golden rule 4) is the OK to commit on its branch, push that branch and open its PR. Run part A then, without asking.
- Only the user's request to merge allows part B. The exception: the KB conventions page says "Merge on green: on", and then a green CI allows it too.
- Never commit to or push the default branch, never force-push without the user's OK, and never use `gh pr merge --admin`.

## 1. Find the branch and the target
1. Run `git worktree list --porcelain`. The first `worktree` entry is the **main folder**. Every other entry is a worktree.
2. The **target** is the remote's default branch: `git symbolic-ref --short refs/remotes/origin/HEAD` prints it, for example `origin/main`. If that fails, run `git remote set-head origin --auto` and try again. If there is no `origin` on GitHub, or `gh auth status` fails, the project isn't set up for PRs: stop, and offer the steps in `references/setup-github.md`. Below, `<target>` is `origin/main` and `<main>` is `main`.
3. The **branch** is `git branch --show-current` in this session's folder.
   - It prints `<main>` (a session in the main folder): create the branch now, before any commit: `git switch -c claude/<short-topic>`. Uncommitted changes come with it.
   - It prints nothing (detached HEAD): ask the user which branch the work belongs on.
4. **A subagent's worktree** (it ran with `isolation: worktree`): its work is part of this session's change. In the worktree path the agent reported, commit anything uncommitted. Then, in this session's folder, run `git merge <its branch>`, `git worktree remove <its folder>` and `git branch -d <its branch>`. Its work now reaches main with this session's PR. Go on with this session's branch.
5. `gh pr view --json number,url,state` shows this branch's PR. With no PR, part A opens one; with a merged one, the branch is done: go to step 6. With a closed one, ask the user whether to reopen it (`gh pr reopen <number>`) or leave the branch unmerged; a push doesn't reopen it.

## Part A: open or update the PR

## 2. Finish the work
1. Run the checks listed on the KB conventions page and fix what fails.
2. Run the maintain-kb Update for this work if it hasn't run since the last change (golden rule 5).
3. Commit everything with a message that says what the change does and why. The commit message ends with the attribution lines the session was given. If `git status --porcelain` shows files you don't recognise as this work, ask the user before committing them.

## 3. Bring the branch up to date
GitHub's PR merge ignores `merge=union`, so the branch must already contain the target, merged locally, before the PR merges.
1. Run `git fetch origin`. If `git merge-base --is-ancestor <target> HEAD` succeeds, the branch is up to date: go to step 4.
2. **Renumber the branch's decisions:** run `python3 <this skill's base directory>/scripts/renumber_decisions.py <target>`.
   - It gives the branch's new `D-NNN` decisions the numbers after the target's highest and rewrites every whole-word `D-NNN` it maps, in all tracked text files.
   - If it prints a mapping, review `git diff`: revert any hunk where the `D-NNN` isn't a reference to a KB decision (a test fixture, another kind of ID). Then commit with the message `Renumber decisions after <target> (<old> -> <new>, ...)`.
   - If it prints "nothing to renumber", go on.
3. **Merge the target in:** run `git merge <target>`. Merging (never rebasing) keeps the branch's history, so a pushed branch needs no force-push. Resolve each conflict by what both sides meant, never by taking one side whole:
   - **`docs/kb/decisions.md`:** keep the target's entries, then the branch's, in number order.
   - **`docs/kb/status.md` and `docs/kb/INDEX.md`:** rewrite the section so it describes the state after both changes. Do this even when git merged them without a conflict: two "current state" lines that each describe one side are wrong together.
   - **`docs/kb/log/*.md`:** these merge on their own (`merge=union` in `.gitattributes`). If one conflicts anyway, keep both entries in date order.
   - **Other KB pages and code:** combine both intents. When the two intents contradict each other (one side removes what the other extends, or both change one behaviour in different ways), stop and ask the user, showing both sides.

   Then run `git status`, check that no file is still unmerged, and finish with `git commit --no-edit`.
4. **Check the merged result:** run the checks on the KB conventions page again. kb_check fails on duplicate decision numbers and leftover conflict markers, so a missed renumber or conflict shows up here. Run the reviews in those checks only on what the merge changed: the conflict resolutions. Fix every failure and commit.

## 4. Push and open the PR
1. Push: `git push -u origin <branch>`.
2. If the branch has no PR yet, open one: `gh pr create --base <main> --title "<what the change does>" --body-file <file>`. The body says what changed and why, how it was checked, and which decisions it adds, and ends with the attribution lines the session was given for pull requests. An existing PR picks up the push by itself.
3. Wait for CI. If the app running this session watches the PR's CI for you (the Claude desktop app does), leave the waiting to it. Otherwise run `gh pr checks <number> --watch --fail-fast`, in the background when CI takes more than two minutes. When a check fails, read `gh run view <run-id> --log-failed`, fix the cause, run the checks locally, commit, and go back to step 4.1.
4. Report the PR link, and the CI result once it is in. Say the PR waits for the user's review and their word to merge, or, with "Merge on green: on", go to step 5 once CI is green. Post `/code-review` findings on the PR (`/code-review --comment`) only when the user asks.

## Part B: merge the PR

## 5. Merge
1. Run step 3 again; it stops at 3.1 when the target hasn't moved. If it committed anything, run step 4 (push and wait for green CI) before going on.
2. Run `gh pr merge <number> --merge --match-head-commit "$(git rev-parse HEAD)"`. Merge commits only: they keep the branch's commit hashes, so `Audit clean at <commit>` lines stay valid.
3. If GitHub refuses because the branch is behind, go back to step 5.1. If it refuses because checks are pending or failing, go back to step 4.3. Any other refusal: report it to the user.

## 6. Update local main
1. If this session is in the main folder, run `git switch <main>` there.
2. Run `git fetch origin`. All worktrees share one set of refs, so this one fetch serves them all. Don't prune yet: step 7 needs the branch's remote-tracking ref.
3. Move local `<main>` to `<target>`, by a fast-forward only:
   - **The main folder has `<main>` checked out:** run `git -C <main folder> merge --ff-only <target>`. If local changes there would be overwritten, another session is writing in the main folder: stop and tell the user which files block the update; don't touch them.
   - **It is on another branch** (its session is working on a change): run `git fetch . <target>:<main>`, a local fetch with no network round trip.

## 7. Clean up
Golden rule 2: the branch and its worktree are dead once merged. Remove the local branch with the tool that made it, so that tool's own records stay right:
- **Branch made in the main folder (step 1.3):** `git branch -d <branch>`.
- **Worktree entered with EnterWorktree:** call ExitWorktree with `remove`. It deletes the folder and the branch.
- **Desktop app session:** run `git checkout --detach` in the branch folder, then `git -C <main folder> branch -d <branch>`. Tell the user the session can be archived now; archiving removes its worktree.
- **`claude --worktree` session in the terminal:** detach and delete the branch as above. Tell the user to choose remove when Claude asks about the worktree on exit.

`git branch -d` accepts a branch merged into its upstream (the remote-tracking ref, still there because step 6 didn't prune) or into the HEAD where it runs. Never use `-D` to get past a refusal without the user's OK: it means some work may be lost.

Then run `git fetch --prune origin`, which drops the branch's remote-tracking ref; GitHub deleted the branch itself on merge (a repo setting, `references/setup-github.md`).

## 8. Verify and report
1. `git -C <main folder> rev-parse <main> <target>` prints the same commit twice.
2. `git branch --list <branch>` prints nothing, and `git worktree list` no longer lists the branch folder, unless removal waits on the user.

Report in 2–4 lines: the PR link and its merge commit, the decisions renumbered, conflicts resolved and how, and any cleanup left to the user.
