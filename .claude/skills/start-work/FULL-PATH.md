# Full path (through planning push)

Default for non-trivial work. Ends at the planning push; implementation runs later in fresh sessions.

1. Ensure ClickUp task
2. Grill until shared understanding
3. Branch from latest `{base}` (primary repo only)
4. `/to-prd` then `/to-issues` on that branch
5. Ask for approval, then commit + push planning under `docs/plans/`
6. Durable summary + branch link + status `{planned}` (only after a successful push)
7. **Stop**: implementation uses fresh sessions per slice

Later: [READY-PR.md](READY-PR.md) covers coding status, Ready-PR and post-merge.

## Preconditions

- Git state in the **primary** repo is clean enough to branch from `{base}`, or the user has confirmed how to handle local WIP.
- A ClickUp task URL/id **or** an explicit ask to create one.

## Phase 1 — Ensure ClickUp task

**Completion:** A ClickUp task id/URL is known.

1. If the user gave a task URL/id → use it. Fetch the task if useful.
2. If no task is known → ask the intake ClickUp question; create per **ClickUp task** in `SKILL.md` (status `{backlog}`).

## Phase 2 — Grill

**Completion:** User confirms shared understanding (decision log locked); no open decision branches remain (or discovery gates explicitly deferred).

1. Set status to `{intake}` as the grill starts, then run `/grilling` (read and follow that skill) against the task’s scope.
2. Resume an in-progress grill in this chat if one already started.
3. Create the feature branch only after the grill is done.
4. When the grill completes and PRD writing is about to start, move ClickUp to `{design}`.

## Phase 3 — Branch (primary repo only)

**Completion:** Feature branch exists locally in the **primary** repo only, named and created per **Branch** in `SKILL.md`. Sibling repos stay untouched.

## Phase 4 — PRD and slices

**Completion:** `docs/plans/<feature-slug>.prd.md` exists with `clickup_task_url` set; slices published under `docs/plans/<feature-slug>/issues/` (and `OVERVIEW.md` when 2+ slices).

1. Follow `/to-prd` with the session’s ClickUp task so durable light sync can run (summary + How to test + branch link when known). The `{planned}` status stays with this orchestrator; `/to-prd` sets no statuses unless the user asks. If the PRD needs a DB change, `/to-prd` must require what the project's database rules call for.
2. Follow `/to-issues` to publish commit-able slices (that skill makes no ClickUp calls).
3. Keep planning files under `docs/plans/`; `.scratch/` is never the shippable home.

## Phase 5 — Commit and push planning (approval required)

**Completion:** Planning files for this feature are committed on the feature branch and pushed to origin, **after the user explicitly approves**.

1. After Phase 4, **stop and ask** whether to commit and push the planning files. Stage, commit and push only after a yes (e.g. “commit and push”, “approve”, “go ahead”).
2. If the user declines or defers → leave files on the local feature branch; skip Phase 6 branch linking and `{planned}`; summarize local paths and wait.
3. On approval:
   - Stage only this feature's planning paths (PRD, `OVERVIEW.md`, `issues/*` as applicable).
   - Commit with a clear message (planning for the ClickUp task / feature slug).
   - Push the branch (`-u` if first push).
   - Resolve the remote branch URL for ClickUp linking.

Open no PR at this phase (no draft planning-only PR by default).

## Phase 6 — ClickUp sync and status

**Completion:** ClickUp has durable summary + How to test + branch link; status is `{planned}`.

1. Run only after the Phase 5 push succeeded (or the user already pushed and asked to sync).
2. Ensure `/to-prd` light sync ran (or re-apply its **Durable ClickUp light sync**), including the **branch URL** now that push succeeded.
3. Set status to `{planned}`. The planning ladder: `{backlog}` → `{intake}` → `{design}` → `{planned}`.

If planning is still local-only, a durable summary without a branch URL may still run when useful; set `{planned}` only once the branch is on origin (unless the user explicitly overrides).

## Phase 7 — Stop (after planning)

**Completion:** The planning run ends; the user knows next steps, including whether commit/push is still pending.

1. Summarize: task URL, branch name, primary repo, PRD path, slices overview/path, ClickUp status, and whether planning is **local-only** or **pushed**.
2. If still local-only, remind the user they can approve commit + push when ready.
3. Tell the user to implement in **fresh sessions per slice** (or continue coding on the same branch later); implementation stays out of this chat.
4. Open the ready PR here only if the user explicitly asks.
