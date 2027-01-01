---
name: find-reusable-component
description: Discover approved Cloudial reusable packages before designing or implementing Salesforce UI. Use when a request adds or replaces an LWC component, includes a date or date-picker need, or when a grilling or implementation skill needs a reuse check.
---

# Find Reusable Component

Read [`PACKAGE-INDEX.md`](PACKAGE-INDEX.md), then compare the request with every
entry's **Use when** and **Do not use for** rules. Match behavior and target
context, not keywords alone.

## Discovery contract

Discovery is read-only. Do not install a package, modify source, or run a
command against an org.

For each credible match, return:

- Package name and released version.
- Why it fits the requested behavior.
- Any unsupported requirement or org prerequisite.
- Repository and API documentation.

When another skill invoked this check, return the match to that skill so it can
present the decision in its own format. When invoked directly, offer:

1. Use the package.
2. Inspect its API first.
3. Build a custom component.

If the user chooses the package during planning, record the package ID, exact
released version, target-org alias, LWS confirmation when required, and
install/upgrade approval in the plan or PRD. Installation itself belongs to
`install-reusable-package` and must reuse those grilling decisions without
re-asking.

If no entry satisfies the request, say so briefly and continue with normal
design or implementation.

Completion criterion: every index entry was checked against both its positive
and negative match rules, and no write occurred.
