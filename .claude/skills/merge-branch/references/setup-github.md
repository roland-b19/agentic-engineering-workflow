# Set a project up for pull requests

Run once per project (D-030), when merge-branch finds the project isn't set up. Each step that changes something on GitHub needs the user's OK first.

1. **GitHub and gh.** The repo has an `origin` remote on GitHub, and `gh auth status` succeeds. If not, the user creates the repo and runs `gh auth login` themselves; never enter their credentials.
2. **One check command.** Find the project's command that runs all its automated checks (for example `npm run check` or `make check`). If there is none, add one in the stack's usual place that runs the tests, the linters and `python3 .claude/skills/maintain-kb/scripts/kb_check.py docs/kb`, and exits non-zero when any of them fails. Name it on the Checks line of the KB conventions page. Agents and CI both run this command, so a new check goes into it, never only into CI.
3. **CI workflow.** Write `.github/workflows/checks.yml` from this template. Replace the setup comment with the stack's steps (runtime, then the dependency install from the lockfile), keep the job name `checks` (step 5 requires it; an extra job's name is added to that list), the `concurrency` block (a new push cancels the branch's older run) and a Linux runner: macOS and Windows minutes count several times over against the plan's free minutes.

   ```yaml
   name: checks
   on:
     pull_request:
     workflow_dispatch:
   permissions:
     contents: read
   concurrency:
     group: ${{ github.workflow }}-${{ github.ref }}
     cancel-in-progress: true
   jobs:
     checks:
       runs-on: ubuntu-latest
       timeout-minutes: 10
       steps:
         - uses: actions/checkout@v7
         # Stack setup: runtime (actions/setup-node, actions/setup-python, ...) and dependency install.
         - run: <the one check command>
     # Tests that need extra setup, such as browsers, get their own job here.
     # Add its name to the required checks on main.
   ```
4. **First PR.** Take the workflow and the check command to the default branch with merge-branch. Its CI run is the first proof that the workflow works.
5. **Protect the default branch.** Ask the user first: this changes the repo's settings. Replace `main` with the default branch.

   ```bash
   gh api -X PATCH 'repos/{owner}/{repo}' -F allow_merge_commit=true -F allow_squash_merge=false -F allow_rebase_merge=false -F delete_branch_on_merge=true
   ```

   ```bash
   gh api -X PUT 'repos/{owner}/{repo}/branches/main/protection' --input - <<'EOF'
   {
     "required_status_checks": {"strict": true, "contexts": ["checks"]},
     "enforce_admins": true,
     "required_pull_request_reviews": {"required_approving_review_count": 0},
     "restrictions": null,
     "allow_force_pushes": false,
     "allow_deletions": false
   }
   EOF
   ```

   This requires a PR with 0 approvals (a solo user can't approve their own), a green `checks` run on a branch that is up to date with `main`, and holds for admins too, so Claude's token can't push `main`. A private repo on GitHub Free gets a 403 here, because protection there needs Pro or Team: tell the user, skip this step, and the golden rules alone hold.
6. **Record it.** On the KB conventions page: the check command on the Checks line, and "Merge on green: off" unless the user turns it on.
7. **Verify.** `gh api 'repos/{owner}/{repo}/branches/main/protection' --jq '[.required_status_checks.contexts, .enforce_admins.enabled]'` prints `[["checks"],true]`.
