---
name: committing
description: How to make commits - splitting by logical work, asking first, choosing the branch, and committing to another branch without checking it out. Also how to push - adding to an open pull request before opening a new one. Load before any git commit, push or pull request.
---

# Committing

- **Only this chat's files:** commit only files this conversation changed,
  named by explicit path (`git add <path>`, `git commit -- <path>`); never
  `git add -A`, `git add .` or `git commit -a`. Other changes in the tree
  belong to the user or another session: leave them unstaged and unmentioned
  in the message. If a file holds both your change and someone else's, stage
  only your hunks (see "Files that mix purposes") or ask.
- **Split by logical work:** one feature or fix per commit, even when the
  working tree holds several unrelated changes. Commit everything at once
  only when it is truly one unit.
- **Ask already covers committing** ("fix all three and push"): commit each
  fix as it is finished, before starting the next.
- **Asking first:** make the commit its own question, naming the branch and
  the commits ("Commit these four on `fix/login-timeout`?"). A yes to a
  question that bundles other work ("remove it and commit?") approves the
  other work; ask the commit question again on its own before committing.
- **Files that mix purposes:** stage the right content per commit. `git add -p`
  is unavailable, so build the index content with `git hash-object` and
  `git update-index`.
- **One commit per call:** stage, show `git diff --cached --stat`, and commit
  in the same command, one commit at a time, so a refused or failed call
  leaves nothing half-staged and the next commit starts from a clean index.
- **Branch:** commit onto a branch made for the work. When the checked-out
  branch belongs to other work (say, a guideline written while on
  `feat/automatic-enrichment`), make a new branch from the repo's base
  branch on origin (`origin/main`, or the branch the repo works from, such
  as `staging`) and commit there, unless the user names the branch.
- **Without checking out:** if switching would disturb uncommitted work,
  run `commit-on-branch.sh <new-branch> <message-file> <path>...` from this
  skill's folder: it commits those files onto a new branch cut from
  `origin/main` and leaves the checked-out branch alone. It refuses a file
  that `origin/main` changed since the checked-out branch began (the file
  would undo that change); then build the commit from `git diff HEAD --
  <path>` with a temporary index and `git apply --cached -3`. Afterwards
  check that your file in the working tree matches the commit and restore it
  to the checked-out branch's version (`git checkout -- <path>`), so the
  change lives only on its branch. Leave other sessions' changes alone.
- **Pushing: reuse an open pull request.** Each new PR costs its own CI run,
  so add the work to one that is already open, and open a new PR only when
  none qualifies. Just before pushing, run `gh pr list --author @me --state
  open --base <base> --json number,title,headRefName,body,updatedAt`.
  - **Qualifies:** the user's own PR into the same base branch. These stay as
    they are: PRs opened by the software factory (the body says so), by
    Dependabot or the skills sync, release and `[prod]` PRs, and a PR whose
    malware check fails.
  - **Several qualify:** take the one closest in topic, else the most recently
    updated. A PR the user names always wins.
  - **Add the work:** if it is already committed on its own branch, merge
    `origin/<pr-branch>` into that branch and push it to the PR
    (`git push origin HEAD:<pr-branch>`). If it is uncommitted, run
    `ONTO=<pr-branch> commit-on-branch.sh ...` and push the new branch the
    same way. Where the project pushes with its own script (such as
    `scripts/ci/local-ci.sh`, which pushes the checked-out branch), check out
    the PR's branch and run the script there. Commit everything first and push
    once: every push starts CI again.
  - **Then** add the new change to the PR's title and body with `gh pr edit`
    (what changed, how to test, ClickUp link), and tell the user which PR it
    went into.
  - A project rule that gives each task its own PR wins (Salesforce
    `sf-devops` repos, for example).
- **After a merge:** once a branch's pull request is merged, delete the
  local branch (`git branch -D <branch>`) if its tip is the commit the PR
  merged (`gh pr view <n> --json headRefOid`) and it is not checked out
  here or in another session's tree; a branch with commits past the merge
  is someone's follow-up work: leave it. Work added to another PR's branch
  counts as merged once that PR is. Merge with `--delete-branch` so
  GitHub's copy goes too, even where the repo deletes it on merge.
