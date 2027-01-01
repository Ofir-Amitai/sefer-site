# Short path

Only for tiny, obvious fixes (e.g. typo, one-liner). Skips grill, PRD, and slices; ClickUp, the named branch and the Ready-PR rules still apply.

**Completion:** Fix is on a named feature branch from `{base}`, ready for (or past) the Ready-PR phase; ClickUp statuses follow the short ladder: `{backlog}` → `{coding}` → `{review}` → `{merged}`, then the human-only statuses. The planning statuses, `{planned}` included, are skipped.

1. **Ensure ClickUp task**: if URL/id unknown, ask via intake; create per **ClickUp task** in `SKILL.md` (status `{backlog}`).
2. **Branch** per **Branch** in `SKILL.md`.
3. **Fix** on that branch. Set status to `{coding}` when coding starts.
4. If scope grows or becomes unclear → **stop** and upgrade to the full path ([FULL-PATH.md](FULL-PATH.md)) before more code.
5. When ready → [READY-PR.md](READY-PR.md) (merge `{base}`, open ready-for-review PR(s), `{review}`), then post-merge (`{merged}`). QA still applies to a short-path fix.
