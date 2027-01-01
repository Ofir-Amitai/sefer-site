# Issue tracker: Local Markdown

Vertical slices and PRDs for this repo live as **commit-able** markdown under `docs/plans/`.

## Conventions

- PRD: `docs/plans/<feature-slug>.prd.md`
- Feature slice root: `docs/plans/<feature-slug>/`
- Implementation issues: `docs/plans/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`
- Overview (2+ slices): `docs/plans/<feature-slug>/OVERVIEW.md`
- Triage state is a `**Status:**` (or `Status:`) line near the top of each issue file (see `triage-labels.md`)
- `.scratch/` remains optional **gitignored** workspace only — do not publish shippable slices there by default

## When a skill says "publish to the issue tracker" (`/to-issues`)

Create files under `docs/plans/<feature-slug>/` (creating directories as needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced `docs/plans/...` path. The user will normally pass the path, feature slug, or slice number directly.
