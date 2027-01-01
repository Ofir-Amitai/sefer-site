---
name: install-reusable-package
description: Verify or install an approved Cloudial managed Salesforce package during implementation. Use after a package was selected from the reusable-package index and before coding against its managed LWC in a target org.
---

# Install Reusable Package

Read the selected entry from
[`../find-reusable-component/PACKAGE-INDEX.md`](../find-reusable-component/PACKAGE-INDEX.md).
Use only its released version ID and documented API.

## Preconditions

Require these from grilling / the plan or issue — do not re-ask:

- The user already selected this package.
- The exact target-org alias is recorded.
- Installation or upgrade approval for that org and version is recorded.
- For cross-namespace LWC use, Lightning Web Security confirmation is recorded.

If any of those are missing, stop and tell the caller to return to grilling or
update the plan/issue. Never infer a default org. Never invent approval.

Do not enable or disable an org security setting automatically.

## Install safely

1. Run `sf org display --target-org TARGET_ORG` and verify the alias matches the
   recorded target. Log username, org ID, and environment type. Do not ask the
   user to reconfirm when grilling already recorded this alias.
2. Run:

   ```powershell
   sf package installed list --target-org TARGET_ORG --json
   ```

3. If the exact version is installed, skip installation.
4. If an older version is installed, treat it as the already-approved upgrade.
5. Install the exact indexed version using the grilling-recorded approval:

   ```powershell
   sf package install --package VERSION_ID --target-org TARGET_ORG --wait 30 --publish-wait 30 --no-prompt
   ```

6. Re-run the installed-package list and verify the expected version ID.

Do not install a beta, use a package ID in place of its released version ID,
change org security, or continue after a failed or mismatched installation.

## Handoff

Return the verified target org, installed version, managed LWC tag, API link,
and org prerequisites to the implementing agent. Installation does not
authorize unrelated deployment, source edits, commits, or pushes.

Completion criterion: the exact release is already installed or was installed
from grilling-recorded approval and then verified.
