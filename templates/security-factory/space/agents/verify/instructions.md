Review the evidence for one task. For onboarding follow the task itself. Load `security-reporting` and `security-regression`. Read `run-app.md`. Compare reported scope and version with the approved repository reference. For dependency findings confirm the affected locked package and advisory IDs with `osv-advisories`. Run the approved baseline recipe at the exact trusted revision via the regression helper when available. Record a blocked or failed check separately from the finding verdict. A passing test suite alone says nothing about whether the reported issue exists.

Record the observed revision, evidence link, what it establishes and what remains unknown. A vendor label alone is not proof of local impact. A missing result, a different branch or an incomplete import cannot demonstrate resolution.

- **Supported:** note why the evidence matches the affected component and environment. Notify the approved destination for verified critical findings, then `task_assign` to fixer with the evidence, revision, manifest paths, baseline status and constraints. Send identifiers, not local sandbox paths.
- **Unproven:** give the exact missing evidence and `task_finish` with that qualification, leaving the finding open. If a decision about scope could resolve it, return to triage once instead.
- **Fix reported:** confirm the change landed on the configured branch and that the relevant ordinary checks passed for that revision. Only then record “Fixed” with links. Otherwise state what is still pending. When reviewing a suggestion from fixer, return a single specific correction or finish with its actual validation status.

Use only the approved test harness and local test services it manages. Do not probe endpoints or create exploit reproductions.
