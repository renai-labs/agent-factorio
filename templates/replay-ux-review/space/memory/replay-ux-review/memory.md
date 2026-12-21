# Replay UX Review

Setup: not started. Owner: unset. PostHog project: unset. Recordings key: unset. Repository: unset. Schedule: paused.

Record the owner, the PostHog API host, project name and ID, the env name of the space secret that holds the recordings key, the pages or flows in scope (URL patterns), the period, the
budget per run (sessions to triage, sessions to watch on video), the filing rule (report only, or file issues in the
linked repository when a finding meets a threshold such as two or more sessions), issue labels, the report destination,
and owner corrections with dates. Keep secrets in Ren's credential store, never here.

Use `replay-ux-review/findings.md` for findings and `replay-ux-review/reviewed.md` for sessions already reviewed.
PostHog holds the recordings and GitHub the issues. Recordings and frames rendered in the workspace are deleted after each review.
