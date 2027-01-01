---
name: start-work
description: Orchestrate ClickUp ↔ Git work — full path, short path, interrupt, ready-PR, post-merge. Asks one intake question at a time when path/ClickUp/repo are missing; never creates ClickUp tasks unprompted; never auto-sets done.
disable-model-invocation: true
---

# Start work

Orchestrator for the **ClickUp ↔ Git** workflow. This skill is the process; the project's `docs/agents/clickup-git-workflow.md`, when present, holds only that project's settings and extra rules. Reach ClickUp through the `clickup-api` skill. **ClickUp workspace / list / assignee:** read from **ClickUp Integration** in the project config (`AGENTS.md` or `CLAUDE.md`); never hardcode those IDs here.

Call existing skills for their jobs, and keep ClickUp as the only tracker:

| Job | Skill |
|-----|--------|
| Grill | `/grilling` |
| PRD + durable ClickUp light sync | `/to-prd` |
| Commit-able vertical slices | `/to-issues` |

This skill owns: ClickUp intake, the status ladder, the branch from `{base}`, planning files under `docs/plans/`, short path, interrupt/park, ready-PR, and post-merge status.

## Project settings (read first)

This skill is shared across projects. Use the defaults below unless the project's `docs/agents/clickup-git-workflow.md` overrides a value; never assume another project's overrides. The **approval rule** below always applies, even if a project doc says to push immediately.

| Token | Meaning | Default (Cloudial ClickUp boards) |
|-------|---------|-----------------------------------|
| `{base}` | Branch that feature branches start from and PRs target | the repo's default branch |
| `{backlog}` | Status of a new task nobody has started | `backlog` |
| `{intake}` | Status when the grill starts (requirements are being defined) | `requirement definition` |
| `{design}` | Status when the grill is done and the PRD is being written | `techincal design` |
| `{planned}` | Status once PRD + slices are pushed | `selected for development` |
| `{coding}` | Status when coding starts | `in progress` |
| `{review}` | Status when a ready PR is open | `pending internal` |
| `{merged}` | Status when PRs have merged to `{base}`; human QA starts here | `pending qa` |
| `{qa-failed}` | Status a tester sets when QA fails | `qa failed` |
| `{blocked}` | Status while work waits on the customer | `pending customer` |
| `{canceled}` | Status of a task the user cancels | `canceled` |

Use status names exactly as the board spells them, even if one looks like a typo (`techincal design` is the real board name). Do not invent or rename statuses.

Before setting a status, confirm the task's list has it (the task or list statuses show this). If the list lacks a default and the project doc maps no replacement, show the list's statuses and ask once which to use; for `{backlog}`, `{qa-failed}`, `{blocked}` and `{canceled}`, skip that step instead of asking.

**Human-only statuses:** every status after `{merged}` is moved by a human; on these boards QA passed → `move to staging` → `uat` (customer tests) → `pending deployment` → `done`. The agent sets none of them; the only later statuses it sets are `{coding}` on a QA-failed fix, `{blocked}` and `{canceled}`, each on the user's word.

Not used on these boards: `design review`, `handoff`, `unit testing` (the agent runs unit tests while coding), `pending regression` (the regression check runs at `{merged}`).

**Salesforce repos with sf-devops** (`.claude/skills/sf-devops` exists): the deploy pipeline keeps its own deploy-based statuses. Here this skill sets only the planning statuses (`{backlog}` → `{planned}`), `{blocked}` and `{canceled}`. From coding on, the sf-devops scripts set statuses (for example `unit testing` after a dev deploy, `pending qa` after the staging promote), so skip `{coding}`, `{review}` and `{merged}`.

## Intake — ask when missing (required)

Bare `/start-work` (or a vague one-liner) is **not** enough to choose a path. Collect what's missing before any path starts: ClickUp create vs link, full vs short, and primary repo when ambiguous.

Use `AskUserQuestion`: one question per turn, recommended option first with `(Recommended)`, ≥2 concrete options. Without the tool, ask the same questions in chat, one at a time. Ask only what is still unknown (skip anything in the user message or recoverable from git/ClickUp context).

| If missing… | Ask (recommended first) |
|-------------|-------------------------|
| What to work on | Short topic / goal (free text if needed; otherwise stop and ask) |
| Which phase | Full path (plan then build) **(Recommended for non-trivial)** · Short path (tiny obvious fix) · Ready-PR (open review PRs) · Post-merge (status after merge) · Interrupt (park current WIP, start something else) |
| ClickUp task | Create a new task for me **(Recommended when none given)** · I’ll paste an existing task URL · Task already exists in this chat/session |
| Primary repo (only if ambiguous) | Options from the project's **Primary repo** table, its default first **(Recommended)** |
| Dirty git / park | Stash or WIP-commit current work, then branch from `{base}` **(Recommended)** · I already parked it · Work on current branch (only if they insist and it already matches the task) |

After each answer, proceed; do not re-ask settled items.

## Which path?

Read the path's file when you take that path, and follow it to its completion criterion.

| Situation | Path | File |
|-----------|------|------|
| Non-trivial feature/bug; scope needs decisions | **Full path** (default) | [FULL-PATH.md](FULL-PATH.md) |
| Tiny, obvious fix (typo, one-liner, disposable) | **Short path** | [SHORT-PATH.md](SHORT-PATH.md) |
| New bug/requirement while another branch has WIP | **Interrupt / park**, then full or short | [INTERRUPT.md](INTERRUPT.md) |
| Coding starts, implementation is ready for review, or PR(s) merged to `{base}` | **Coding status → Ready-PR → Post-merge** | [READY-PR.md](READY-PR.md) |
| Task is at `{qa-failed}` and the user asks for the fix | **QA-failed fix** | [READY-PR.md](READY-PR.md) |

If short-path scope becomes unclear or grows, **upgrade to the full path** (grill → PRD → slices) before more code.

**Resume:** if invoked mid-flow (task exists, grill done, branch exists, coding done, etc.), detect the last completed phase from git + ClickUp + `docs/plans/` + open PRs, and continue from the next incomplete phase in the matching path file. Keep the existing grill and branch unless there is cause to redo them.

## Shared rules (every path)

### ClickUp task

- Create a task **only on explicit ask**: the user says “create a ClickUp task”, or answers the intake question with “create”. Never one per observation or mid-thought.
- Create it with the `clickup-api` skill. Include title, short description, and **How to test** unless they opt out. Default list from the project config. **Assignee:** the current user, unless the user names someone else.
- A new task gets `{backlog}` (or `{intake}` when `{backlog}` is unset). It leaves `{backlog}` when work starts: `{intake}` when the grill starts, `{coding}` when a short-path fix starts.
- Keep the ClickUp summary durable and short, not a full PRD mirror.
- **Never** set `done` or any other human-only status (see **Project settings**).

### Waiting on the customer

When the user says work is blocked on a customer answer, at any stage: set `{blocked}` and comment on the task with what we asked and the status it was in. When the answer arrives, move it back to that status.

### Canceling

Only on the user's word, at any stage: set `{canceled}`, close its open PR without merging (when the PR holds other tasks too, revert only this task's commits there), and comment the reason. Keep the branch, so the work can come back.

### Branch

- **Primary repo:** use the **Primary repo** table in the project doc. A single-repo project's repo is always primary. Ask only if the work shape is ambiguous or a multi-repo project has no table.
- **Name:** `{type}/{short-slug}-CU-{taskId}`: `{type}` e.g. `feat`, `fix`, `chore`; `{short-slug}` short kebab-case topic; `{taskId}` ClickUp task id, always last.
- **Create:** fetch so `{base}` is current, then create and check out the branch from latest `{base}` (never from an unrelated feature branch).
- **Sibling repos:** create the same branch name, from latest `{base}`, only when first changing files there.

### Approval rule

`git commit` and `git push` run only when the user explicitly asked in that turn, or already approved that step (planning push, Ready-PR push).
