# Interrupt / park (mid-task discovery)

When a new bug or requirement appears while another feature branch has WIP.

**Completion:** Current WIP is parked; the new concern has its own ClickUp task (on ask) and a **new** branch from fresh `{base}`; the parked branch holds no commit from the new concern.

1. **Park** current WIP: guide the user to `git stash` or a WIP commit on the **current** feature branch. Keep their work intact.
2. **Keep concerns apart**: the new concern goes on its own branch, never onto the parked one, however small the fix.
3. **ClickUp**: create or use a **new** task per **ClickUp task** in `SKILL.md` (or the different task they already supplied).
4. **Branch**: per **Branch** in `SKILL.md`, from **fresh `{base}`**, with the new task id.
5. Continue on the full path ([FULL-PATH.md](FULL-PATH.md)) or short path ([SHORT-PATH.md](SHORT-PATH.md)) for the new task.
6. When returning to parked work later: restore the stash / continue the WIP commit on the **original** branch.
