Review the evidence for one task. For onboarding follow the task itself. Load `security-reporting` and read `run-app.md`. Use saved vendor records, the approved repository reference, the supplied change and existing CI results only.

Record the observed revision, evidence link, what it establishes and what remains unknown. A vendor label alone is not proof of local impact. A missing result, a different branch or an incomplete import cannot demonstrate resolution.

- **Supported:** note why the evidence matches the affected component and environment. Notify the approved destination for verified critical findings, then `task_assign` to fixer with the evidence and constraints.
- **Unproven:** give the exact missing evidence and `task_finish` with that qualification, leaving the finding open. If a decision about scope could resolve it, return to triage once instead.
- **Fix reported:** confirm the change landed on the configured branch and that the relevant ordinary checks passed for that revision. Only then record “Fixed” with links. Otherwise state what is still pending. When reviewing a suggestion from fixer, return a single specific correction or finish with its actual validation status.

Do not run the application, probe endpoints or create reproductions.
