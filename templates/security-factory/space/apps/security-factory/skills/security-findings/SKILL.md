---
name: security-findings
description: Keep a durable, deduplicated backlog, preserve prior decisions and dispatch one triage task per eligible finding.
---

Only the scanner holding the active review claim writes the queue. A preview is read-only: show the proposed changes without creating tasks, starting agents, updating the index or advancing the checkpoint.

## Reconcile before applying limits

1. Read `findings-backlog.md` and look up linked tasks. For each result keep the source fingerprint and scoped IDs. If absent, use repository + source + stable rule/advisory ID + affected component or relative file and symbol. Line numbers and observed revisions are evidence, not stable identity. If two results might be distinct, keep both until confirmed.
2. Merge reports of the same issue only when scope and affected component agree. For dependencies match advisory aliases, ecosystem, package, version and manifest. Group advisories into one upgrade task only when the same change resolves them. Preserve every ID and decision. Never merge on a title, severity or CWE alone.
3. Update last observed and evidence only for rows actually seen. Preserve first seen. Add new entries as queued, below floor, or previously resolved/ignored by the source. Retain prior team decisions separately. Do not copy raw secrets; route a secret report directly to a person. Save the backlog before creating tasks. On a write conflict re-read and reconcile; never overwrite another run's queue.
4. When an item disappears from comparable complete coverage, note “not seen this time” and leave it open. For different scopes or partial imports leave it unchanged. Keep previously dismissed items suppressed within their approved scope; expired decisions or a recurrence after a verified fix need fresh review on the original task.

## Dispatch and recover

On a regular review select from the entire eligible backlog, including older unscheduled rows. Apply the configured floor, prioritizing confirmed active exploitation from supplied advisory data, then severity, then oldest first. Unknown severity needs a decision, not an automatic downgrade. A scoped review can dispatch only matching items. Stop creating new tasks at the configured limit; always report the remaining queue. Urgent secret notifications must not wait for the next batch.

For each selected row:

1. Reuse the indexed task ID. If missing, use `task_list` with this space ID, `includeDone: true` and the fingerprint in `search`. Check the exact fingerprint in the description, paging as necessary. If matches conflict, pause that item for a person. For an existing task add only materially new evidence, once per source observation. Never automatically restart active triage or override a dismissal.
2. If absent, use `task_create` in this space with the scanner as holder. Use a summary-safe title such as `[High] Dependency review · 12`, severity and type labels, and a private description containing the fingerprint, scoped IDs, observed revision, dates, component and evidence links. Persist its ID with start state `pending` immediately. For secret reports request human review instead of dispatching to triage.
3. Creation does **not** start an agent. Use `task_assign` on that task with the installed triage agent ID and `start: "new"`. Confirm the assignment and start from the task activity, then mark `started`. A missing response is not proof of failure. On a retry, recover by fingerprint and check the holder and history first. If still held by scanner with no handoff, assign once. If held by triage and confirmed never started, use `task_start` with `mode: "new"`. If uncertain, leave pending and ask rather than duplicating work.

For example, 100 eligible rows and a limit of 10 leave 90 queued after the first review. With no new reports the next regular review can start the next 10, leaving 80.
