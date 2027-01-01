# Package reuse gate (Salesforce UI)

When the design adds or replaces a Salesforce UI component, invoke `find-reusable-component` once enough behavior is known to evaluate a match. The lookup is read-only.

If a package matches, settle these during grilling (still read-only; install nothing yet):

1. Use the package, inspect its API first, or build custom.
2. If using the package: confirm the exact target-org alias.
3. Confirm Lightning Web Security when cross-namespace LWC use is required.
4. Approve installing or upgrading the exact indexed version in that org.

Record the package ID, version, target-org alias, LWS confirmation, and installation approval in the decision log. Implementation reuses those decisions and does not re-ask for org or install approval.
