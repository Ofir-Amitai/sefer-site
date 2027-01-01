# Coding status, Ready-PR, Post-merge

## Coding status

When implementation (not just planning) starts on the task's feature branch:

1. Set ClickUp status to `{coding}`.
2. Keep coding on the **same** branch created for the task. Sibling repos follow **Branch** in `SKILL.md`.

## Ready-PR phase

Run when the user asks to open the PR / mark work ready for review (full or short path).

**Completion:** Latest `{base}` merged into the feature branch in each touched repo; a **ready-for-review** (not draft) PR holds the work in each touched repo; ClickUp has every PR link and status `{review}`.

### Guards

- A branch with only planning under `docs/plans/` and no product/code change gets no ready PR: stop and say so, unless the user explicitly overrides.
- Sync by **merging** `{base}` into the feature branch. Rebase or force-push only when the user explicitly requests it.

### Steps (each touched repo)

1. Confirm which repos actually changed for this task (same branch name in each).
2. Fetch; merge latest `{base}` into the feature branch. Resolve conflicts with the user if needed.
3. Look for an open PR to add the work to, by the **Pushing** rule in the `committing` skill. Push there, or to the task's own branch when none qualifies (per the **Approval rule** in `SKILL.md`).
4. Only when none qualified, open a **ready-for-review** PR targeting `{base}` (`gh pr create` or equivalent). Either way, the PR body includes, for each task it holds:
   - **How to test** (concrete steps)
   - Link to the **ClickUp task**
5. A task's work sits in one PR per repo; that PR may hold several tasks. If the change set is too large to review, advise a **new** ClickUp task + branch rather than stacking many PRs under one task.

### ClickUp after PRs open

1. Link **all** PR URLs on the same ClickUp task (multi-repo: every repo’s PR).
2. Set status to `{review}`.

## Post-merge

When the task's PR(s) have merged to `{base}`: set ClickUp status to `{merged}` on every task they hold. From here a human moves the task through QA, staging, customer acceptance, deployment and `done`; the agent sets none of those.

## QA-failed fix

Run when the task is at `{qa-failed}` and the user asks for the fix. The first PR is already merged, so the fix repeats the same loop:

1. **Branch** per **Branch** in `SKILL.md`, from fresh `{base}`, with a new slug (e.g. `fix/{short-slug}-qa-CU-{taskId}`), since the first branch is merged.
2. Set status to `{coding}` and fix.
3. Run the **Ready-PR phase** again: a new, reviewed PR, status `{review}`, then **Post-merge** `{merged}` for QA again.
