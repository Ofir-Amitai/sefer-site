---
name: build-clickup-list
description: Build a project from a ClickUp list with one agent per task, stage by stage from the task dependencies, testing, committing, pushing and closing each task as its stage ends. Use when the user asks to start building, run, or work through a ClickUp list or build plan with separate or parallel agents per task or build, usually with a ClickUp list link.
---

# Build a ClickUp list with agents

This session is the **orchestrator**: it reads the list, plans **stages**, writes the shared **brief**, gives every parallel agent its own **lane**, spawns one agent per task, and closes each stage with the **stage-end routine**. Agents build; the orchestrator verifies, commits, pushes and talks to ClickUp.

Related skills, used rather than repeated here: `clickup-api` for every ClickUp read and write, `committing` for every commit, `browser-checks` for the ClickUp web UI in Chrome, `test-review` for any test an agent writes, `model-routing` when picking agent models on Sonnet. Plain local-markdown slices go through `implement-next`; a single ClickUp task through `start-work`.

## Defaults, settled before the first agent

These hold for the whole run unless the user changes them. State them in one line when you start, so a correction comes now and not mid-run:

- **Commit** each task as it finishes, by explicit path (see step 6).
- **At each stage end:** full unit + UI test run, push, close the stage's tasks in ClickUp, comment on each task with what was verified and what still needs a real device.
- **Branch:** the branch the user is on. If the project's workflow sends work through PRs (protected base, `start-work` settings), push each stage into an open PR by the **Pushing** rule in `committing` (a new PR only when none qualifies) instead of pushing to the base.
- **"Close":** the list's closed/done status. If the project's ClickUp workflow reserves done for a human (as `start-work` boards do), set the last status an agent may set and say so in the comment.

When the user's own instructions require an explicit ask before committing or pushing, make that start line the ask, once, for the whole run. Until it is answered, keep going and record each finished task's file list in the build log, so its commit can be made later from that list instead of reconstructed.

When the user is away, apply the defaults and list them in the report; ask only for what would change many records at once on a guess (which list, when the link is ambiguous).

**Resuming** (new session, after a reboot): read the brief and build log, `git log`, and `git status`; the first stage not marked pushed and closed is where to continue. Take task state from the brief, not from fresh ClickUp reads.

## Steps

### 1. Read the list once

Twenty tasks read one at a time and re-read by every agent fill the context with the same text. So:

- Read in bulk: one call that returns every task in the list with description, status and dependencies (the whole-list command in `clickup-api`). Fetch single tasks only for a field the bulk call leaves out, and the decision or spec tasks the build tasks link to.
- Read the list's statuses once (for step 7).
- Cache everything in the brief (step 3): task id, name, link, full description, acceptance criteria, linked decisions. Agents read the brief, never ClickUp.
- With no API token, use the ClickUp MCP when it is connected; it has a daily call cap (around 300), so read and update in bulk (`clickup_filter_tasks`, `task update_many`). When neither can be used, continue in the ClickUp web UI in Chrome (`browser-checks`). When that fails too, write the pending ClickUp changes into the build log (step 3) and report them.

Done when every task in the list is in the brief with its dependencies, and no agent will need ClickUp.

### 2. Plan stages

- **Stages** come from the dependencies: stage 1 is every task with no open blocker; stage N is every task whose blockers all sit in earlier stages. Tasks already closed count as done. A list with no dependencies set: order by the task numbering or list order, treat a setup or scaffolding task as stage 1 alone, and say so in the plan. A dependency cycle or a blocker outside the list: stop and report it.
- Within a stage, look for tasks that would edit the same files (project file, app entry point, shared models, string catalogs, routing). Give each shared file one owner per stage, or reduce the others to **hook-only edits** (below). Two tasks that must both rewrite the same code go in consecutive stages.
- Note tasks an agent cannot finish alone (needs a device, an account, a human decision). They still get an agent for the buildable part; the remainder goes in their ClickUp comment.

Write the stage plan into the brief and show it to the user in a few lines. Done when every open task sits in exactly one stage with its owned folders named.

**Hook-only edits.** When an agent needs a shared file it does not own, it adds the smallest possible hook there: one registration line, one case, one call into its own file; all real code lives in its own folder. Every hook is named in its report. This keeps parallel diffs from colliding and keeps each task's commit separable.

### 3. Write the brief, in the repo

The brief is two files in the repo (by default `docs/agent-notes/common-rules.md` and `docs/agent-notes/build-notes.md`; use the project's existing agent-notes folder if it has one). Never the scratchpad: scratchpads are wiped on reboot, and the run outlives a session. [BRIEF.md](BRIEF.md) has the shape of each file and the per-agent prompt.

- **Common rules**: project facts, the cached task text, the stage plan, lanes, build and test commands, working rules, the report format.
- **Build log** (`build-notes.md`): one section per finished task with the files and APIs later tasks will use, known gaps, decisions the user made mid-run, and a git line per stage.

Before writing, snapshot `git status --porcelain`: every path already modified or untracked belongs to another session. Name those paths in the rules as off-limits. Commit the brief with the first stage's commits.

### 4. Give every parallel agent its own lane

A **lane** is what one agent owns so parallel agents never collide:

- **Folders**: the source folders it may write, plus its own test folder, string table or resource file where the platform allows (one catalog per area beats one shared catalog).
- **Build output**: its own build or cache directory. For Xcode, `-derivedDataPath <dir>-<task>`.
- **Device**: its own simulator or emulator. For iOS, one simulator per agent, by UDID; never shut down, erase or delete another agent's simulator.
- **Scratch**: its own folder for screenshots and temporary files.

When the repo has its own scripts for this (a per-agent simulator script, a test script, crash-report summaries), use them and name them in the brief instead of raw commands. On iOS, run unit tests and UI tests as separate `xcodebuild` invocations, never one combined run: a combined run can kill the test runner. Ports, databases and emulators on other platforms get the same one-per-agent treatment.

### 5. Spawn one agent per task

Spawn the whole stage at once, one agent per task, each with the per-agent prompt from [BRIEF.md](BRIEF.md): its task id, lane, owned folders, and a pointer to the brief. Agents run in the main tree (no worktrees). Agents:

- never commit, push, or change ClickUp; the orchestrator does all three;
- never edit, revert, stage or rely on files outside their lane, other sessions' files above all; a needed change elsewhere is a hook-only edit, reported;
- report back in the brief's format: what they built, what they verified and how, what is left or needs a device, every edit outside their folders.

Done when every task in the stage has an agent running or finished.

### 6. As each agent finishes

1. Check the report against the task's acceptance criteria and the diff. Run the task's own tests in its lane. Send gaps back to the same agent rather than fixing them in the orchestrator.
2. Append the task's section to the build log.
3. Commit it now, by explicit path, following `committing`: one commit per task when its files are its own. When tasks in the stage share files (hooks in a common file, a shared catalog), commit their own files now and the shared files in one stage commit at stage end, naming every task it covers. Never stage other sessions' paths.

Committing as each task lands, not at the end, is what keeps commits splittable: at the end, overlapping edits can only be separated by rebuilding old file versions by hand.

Done when every finished task is in the build log and committed, or listed as waiting for the stage commit.

### 7. Stage-end routine

When every task in the stage is finished:

1. **Full test run**: the whole unit suite and the whole UI suite (separately on iOS), on a clean lane, through the repo's test script when it has one. Red: hand the failure to the agent that owns the code, re-run, and stay in this step until green. A failure that comes from another session's uncommitted file is reported, not fixed.
2. **Stage commit** for shared files, if any (step 6).
3. **Push.** Let the repo's pre-push hook run; a push it blocks is a red test run (back to 1). Bypass a hook only on the user's word.
4. **Close** the stage's tasks in ClickUp: `update <id> --status` for all of them in one shell loop.
5. **Comment** on each task: what was built (with the commit), what was verified and how (tests, screenshots on which simulator), and what still needs a real device or a human (hardware, accounts, sync between devices, performance, feel).
6. Update the brief: the build log's git line for the stage, and the stage plan's status.

Done when the stage is pushed, every task in it is closed with its comment, and the brief says so. Then start the next stage at step 5, re-planning first if a finished task changed what later tasks need.

### 8. End report

When the last stage closes (or the run stops): stages and tasks done, commits pushed, any ClickUp updates left pending, what needs a device, the defaults applied and decisions made without the user.
