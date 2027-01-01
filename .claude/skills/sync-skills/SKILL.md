---
name: sync-skills
description: >-
  Pull Cloudial hub skills into the current project with additive merge, then
  review and fix overlaps. Use when asked to sync-skills, update skills from
  cloudial-skills, or refresh shared Cloudial skills.
disable-model-invocation: true
---

# sync-skills

One-way: `SupportCloudial/cloudial-skills` (`main`) → this project. Never push.

**Additive by default.** Script copies new hub skills and missing files only.
It does **not** overwrite existing local files. Overlaps where hub differs are
`needsMerge` — you merge those (project-primary). Then review and repair.

**Never commit or push.** Leave the working tree dirty for the user to review.

## 1. Run the script

From the project root, prefer the project copy:

```bash
node .claude/skills/sync-skills/scripts/sync.mjs --project .
```

```powershell
node .\.claude\skills\sync-skills\scripts\sync.mjs --project .
```

Also try `.agents/skills/sync-skills/scripts/sync.mjs` if that root exists.
Bootstrap fallback: `~/.claude/skills/sync-skills/scripts/sync.mjs`.

Optional: `CLOUDIAL_SKILLS_PATH` = local hub checkout.  
`--replace` only if the user explicitly wants hub to wipe local skill files.

If `ok: false` / `error: auth`: show `hints`, guide `gh auth login`, wait for
confirm, re-run this skill. Do not edit skills until `ok: true`.

## 2. Summarize script output

Short chat summary: `mode`, created / updated / needsMerge / unchanged /
localOnly (names). Note `duplicateWarnings` if any.

- **Created** — new skills; still review (step 4).
- **Updated** (`additive-files`) — note which files were added; still review.
- **needsMerge** — merge every one (step 3). Do not skip.
- **localOnly** — not in hub; keep unless the user wants them deleted.

## 3. Merge `needsMerge` skills

For each name, compare hub (`needsMergeDetail[].hubPath` or
`~/.claude/cloudial-skills-cache/skills/<name>/`) to the local skill.

**Keep local:** project paths, trackers, gates, i18n, org/CLI conventions,
locked behavior, local-only scripts/assets, and any section that already
covers the same intent.

**Add from hub:** only unique sections/steps/rules not already present —
adapted so they do not weaken hard local rules.

**Do not:** wholesale replace with hub; leave `Conflicts` / `<<<<<<<` /
duplicate “hub vs local” blocks; switch the project’s established primary
paths to hub defaults.

Prefer one clean file: local structure + surgical hub-unique inserts.

If `sync-skills` was in `needsMerge`, after merging it copy the project skill
folder over `~/.claude/skills/sync-skills` unless that path is a symlink into
a hub checkout (or re-run the script once).

## 4. Review and repair

After create / add-files / merge, **you** inspect the skill tree:

1. Spot-check new and touched skills for broken links, missing scripts, bad
   paths, or instructions that contradict this project.
2. Fix what the script cannot (semantic merge, path adaptation, dead refs,
   half-applied hub bits). Prefer small surgical edits.
3. Confirm no conflict markers remain under the skills root.
4. Do **not** commit, stage-for-commit as a batch, or open a PR.

## 5. Report to the user

Brief list: created, files added, merges (kept vs added), repairs you made,
localOnly. Remind them changes are **uncommitted** for review.
