---
name: cloudial-package-factory
description: >-
  Turn an existing project LWC into a Cloudial managed 2GP reusable package —
  grill, extract to a new repo, implement, release, smoke, and update the local
  package index. Use when packaging a Cloudial reusable LWC or when the user
  invokes cloudial-package-factory.
disable-model-invocation: true
---

# Cloudial Package Factory

Orchestrate publishing a **generic, feature-rich** managed 2GP from an
**existing LWC in the user's project**. Do not invent package IDs, version IDs,
or smoke orgs. Do not hardcode per-package names or repo names.

**Prior art (layout and release shape only):** Cloudial Date Input and Cloudial
Picklist Path repos. Copy patterns; never copy their package/version IDs into a
new package.

## Platform defaults (hardcoded)

These are Cloudial platform facts for every run unless the user explicitly
overrides:

| Fact | Value |
|------|--------|
| Dev Hub | Cloudial Partner Business Org — prefer alias `CloudialPBO`; verify with `sf org display` |
| Namespace | `CloudialPackage` (must already be linked to that Dev Hub) |
| Package type | Managed second-generation (`Managed`) |
| Package directory | `force-app` only |
| LWC consumer tag | `cloudialPackage-<kebab-bundle-name>` |
| Cross-namespace nesting | Lightning Web Security required (document; do not auto-change org settings) |
| Index entry shape | See [`INDEX-ENTRY-TEMPLATE.md`](INDEX-ENTRY-TEMPLATE.md) |

Still **ask every run:** source LWC path, package display name, LWC bundle /
catalog ID, GitHub repo name, smoke org alias, path to **their local**
`PACKAGE-INDEX.md`, promote confirmation after smoke, and whether they want a
feature-expansion grill round.

## Process

### 1. Intake

1. Confirm the user has (or will open) the project that contains the source LWC.
2. Ask for the **source LWC path** (bundle directory).
3. Read the LWC (js/html/css/meta) and list current public API, targets, and
   coupling to the host app (hardcoded objects, Apex, labels).

Completion criterion: source bundle path and a short coupling summary exist.

### 2. Grill (generic + workflow-complete)

Invoke `/grilling` on packaging this LWC as a **reusable Cloudial
package**. Mandatory topics every run:

- Public `@api` surface, events, methods
- Interaction modes if relevant (e.g. event vs update vs readOnly)
- Exposure: nested LWC and/or Flow and/or record/app page
- Direction / i18n / theming needs
- Error and empty states
- Org prerequisites (LWS)
- Naming: package display name, LWC API name, catalog ID (`cloudial-…`)
- Smoke / subscriber org alias (not Rooms product orgs unless user insists)
- Local `PACKAGE-INDEX.md` location (step 3)
- Promote-in-principle (final promote still confirm after smoke)

Then ask whether they want an **optional feature-expansion** round (extra
capabilities beyond the current LWC). If yes, grill those features; if no,
proceed with the locked API.

Completion criterion: decision log covers every mandatory topic; feature
expansion accepted or explicitly skipped.

### 3. Resolve local index path

1. Search the workspace for `PACKAGE-INDEX.md` (prefer under
   `find-reusable-component`).
2. If zero or many matches, ask the user for the absolute path.
3. Confirm before any later edit.

Completion criterion: one confirmed index file path recorded.

### 4. Bootstrap package repo

1. Ask for GitHub **repo name** (and org if not obvious from `gh`).
2. Create the empty remote with `gh` when authenticated; otherwise tell the user
   to create it and paste the clone URL.
3. Clone or use the local folder they added.
4. Scaffold like Date Input / Picklist Path: `sfdx-project.json` (namespace
   `CloudialPackage`, package name from grill, empty `packageAliases` until
   create), `force-app`, Jest, `.forceignore` (exclude tests from package),
   `docs/API.md` stub, `test-support/` outside `force-app`,
   `package.identity.json` stub, README.
5. **Extract/copy** the source LWC into `force-app/.../lwc/<bundle>/` (and only
   its required local deps). Do **not** delete the original project copy by
   default.
6. Adapt the LWC toward the grilled generic API (namespace-ready; remove host
   app hardwiring).

Completion criterion: new repo deploys or at least Jest-mounts the extracted
bundle; original project still has its copy.

### 5. Spec → tickets → implement

In the **package repo**:

1. Write a local spec (`docs/SPEC-….md`) via `to-spec` / `to-prd` patterns.
2. Break into vertical slices via `to-tickets` / `to-issues` under
   `.scratch/<slug>/issues/`.
3. Run `implement-next` (or the local equivalent) until slices needed for v1
   are `done` and automated Jest is green.

Do not commit/push unless the user asks.

Completion criterion: v1 acceptance on the grilled API; `npm test` green.

### 6. Create managed package + beta

Against Dev Hub `CloudialPBO` (verify connected):

1. `sf package create` for the grilled display name if no `0Ho` exists yet;
   write `0Ho` into `sfdx-project.json`.
2. `sf package version create` with `--installation-key-bypass --code-coverage`
   (increase wait as needed).
3. Create a **disposable scratch** (`--no-namespace` for subscriber-like smoke)
   from that Dev Hub; install the beta `04t`.
4. Deploy `test-support`; run Jest in the package repo; record manual UI checks.

If version create fails, fix source (e.g. `.forceignore` tests) and retry. Do
not invent IDs.

Completion criterion: beta `04t` installed on a scratch; Jest green; smoke
notes written.

### 7. Promote gate

Ask once: **Promote this exact beta to released?** Show package name, `04t`,
and smoke summary.

- If no → stop; leave beta IDs in notes; do not update the index as released.
- If yes → `sf package version promote` for that `04t` only; install released
  build into the grilled smoke/subscriber org when possible; update
  `package.identity.json`.

Completion criterion: either stopped at beta with user refusal recorded, or
promoted `04t` verified.

### 8. Update local index + handoff

1. Append or update the entry in the **confirmed local** `PACKAGE-INDEX.md`
   using [`INDEX-ENTRY-TEMPLATE.md`](INDEX-ENTRY-TEMPLATE.md) and **real** IDs
   from this release.
2. Do **not** push the main SupportCloudial/cloudial-skills repo unless this workspace
   *is* that repo and the user asked to update it.
3. Print a **handoff blurb** the author can send to the skills maintainer:

```text
Package: <display name>
Catalog ID: <cloudial-…>
Version: <x.y.z>
Package ID: <0Ho…>
Version ID: <04t…>
Install URL: https://login.salesforce.com/packaging/installPackage.apexp?p0=<04t…>
Repo: <github url>
API: <repo>/blob/main/docs/API.md
LWC tag: <cloudialPackage-…>
Please sync this entry into the main cloudial-skills PACKAGE-INDEX.md.
```

Completion criterion: local index updated; handoff blurb shown; find/install
skills left unchanged except via the index entry.

## Guardrails

- Never use RoomsDev / RoomsStaging as default smoke orgs.
- Never enable/disable LWS automatically.
- Never promote without the step-7 confirmation.
- Never put `__tests__` or `test-support` inside the packaged `force-app` tree.
- Prefer no Apex; add Apex only if grilling locked it.
- Git: commit/push only when the user explicitly asks.

## Done when

Managed package released (or user stopped at beta), local index updated for a
released build, handoff blurb delivered, and leftover manual UI checks listed.
