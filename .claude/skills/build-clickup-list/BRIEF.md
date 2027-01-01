# Brief files and the per-agent prompt

Shapes for the two brief files and the prompt each agent gets. Fill in what the project needs and drop lines that do not apply; keep project facts a one-command lookup would give (the scheme list, `package.json` scripts) as pointers, not copies.

## `common-rules.md`

```markdown
# Common rules for every <project> build agent

Project: <absolute repo path>, <one line on what it is>.
Your task's full text is in "Tasks" below; it is the spec. Do not open ClickUp.
<Where the prototype, samples or design references live; anything that must never be copied into the repo or bundle.>

## Project facts
- <Project file, scheme or package names, targets, minimum platform, language version.>
- <How new files join the build (e.g. synchronized folders: add files under <Folder>/ and never edit the project file).>
- <Main dependencies and the ones not to add.>
- <Localization: one string table per area (<Area>.xcstrings or equivalent), every language the app ships.>

## Stages and lanes
| Stage | Task | Owns (folders) | Simulator / device | Build dir |
|-------|------|----------------|--------------------|-----------|
| 1 | <id> <name> | <Sources/Area/, Tests/Area/> | <script name or UDID> | <dir> |

Shared files and their owner this stage: <file → task>. Everyone else: hook-only edits.

## Commands
- Device: <repo script, e.g. `scripts/sim.sh <task>`, printing the id; or the raw command>.
- Build: <command with your device and build dir>.
- Your tests: <command limited to your suite>.
- Full suite (the orchestrator runs it at stage end): <test script>. Unit and UI tests run as separate invocations.
- Crashes: <repo script, if any>.
- Visual check for UI tasks: <install, launch with language/launch arguments, screenshot into your scratch folder, look at the shots>.

## Working rules
- Other agents work in this tree right now. Stay in your folders. A build error in a file you did not write: wait a minute and retry; leave the file alone.
- Off-limits (another session's uncommitted work): <paths from `git status` at the start>.
- A change you need outside your folders is a hook-only edit: one line or call into your own code, named in your report.
- Search for an existing helper before adding one, and extend it.
- Tests follow the project's test rules (`test-review` classes): expected values from outside the code under test, real fixtures over fakes.
- No commits, no pushes, no worktrees, no ClickUp changes. Nothing outside the repo.
- <Shell notes, e.g. macOS zsh: absolute quoted paths, quoted globs.>

## Report format
Briefly: what you built (files and the types or functions later tasks will use, with their main API); what you verified and how; what is left or needs a real device; every edit outside your folders.

## Tasks
### <id> <name> — <link>
<full description and acceptance criteria as read from ClickUp; linked decisions summarized with their links>
```

## `build-notes.md`

```markdown
# What earlier tasks built (read the code for details)

## <id> <name> — <folders>
- <Type or function>: <what later tasks call, main API>.
- Strings: <table>. Debug launch arguments: <args>. Test helpers: <paths>.
- Known gaps: <what is left, and which later task picks it up>.

## Decisions by the user during the build
- <decision, and the task it changes>

## Pending ClickUp updates
- <only when ClickUp was unreachable: task, status to set, comment text>

## Git
- Stages 1–<n> committed and pushed on <branch>.
- Uncommitted changes from another session: <paths>. Not yours: don't edit, revert or rely on them.
```

## Per-agent prompt

```text
You are building ClickUp task <id> "<name>" for <project> at <repo path>.
Read <repo>/docs/agent-notes/common-rules.md (your task text is under Tasks) and build-notes.md (what earlier tasks built) before anything else.
Your lane: folders <list>; device <script name or UDID>; build dir <dir>; scratch <dir>.
Shared files this stage: <file → owner>. Anything else outside your folders is a hook-only edit, reported.
Do not commit, push, use worktrees, or change ClickUp. Leave files outside your lane alone, especially <off-limits paths>.
Done when the acceptance criteria hold, your tests pass in your lane, and (for UI) you have looked at screenshots. Reply in the report format from common-rules.md.
```
