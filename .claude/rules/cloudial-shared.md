<!-- Synced from SupportCloudial/cloudial-skills shared/CLAUDE.md. Edit it there; changes here are overwritten. -->

## Shared code

Before adding a function, style rule, selector or translation, search the code for the same thing (grep its name, selector or values) and extend what exists. After writing, re-read your diff for a block you wrote twice or that repeats existing logic, and merge it. Say what you merged.

## Task handoffs

When a ClickUp task hands a design to a teammate, attach a screenshot of every state the developer must build (default, selected, warning, open tooltip) to the task. Leave private links such as claude.ai artifacts out of the description: the assignee cannot open them.

## Where a new rule goes

When the user asks you to add a rule, put a rule about the repo's code, branches or workflow in that repo's `CLAUDE.md` or `.claude/rules/`. Use the global personal file only for rules about the user themselves: reply style, voice input, machine and shell.

## External resources

Before creating a ClickUp task, a PR, a GitHub ruleset or any other record in an outside system, list what already exists there (by name, branch or target) and update the matching one, since the user may have started it already. Create a new one only when nothing matches, and say which existing one you checked.

## Tests

When you write or change a test, follow the `test-review` skill's classes: no expected value taken from the code under test, no assertions on log text, call counts or which guard fired, no pinned tuning constants, and no fake that cannot fail the way the real one can. Check the new test against them before finishing. A project rule that restricts when tests may be added still wins.

## Skills sync pull requests

The skills sync sets `local-ci` to passed on its own pull requests (label `shared-ci`), which hold synced files only. This is the one exception to a repo's rule against setting that status by hand; the label alone passes nothing.
