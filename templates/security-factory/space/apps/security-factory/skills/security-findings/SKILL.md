---
name: security-findings
description: Keep a durable, deduplicated backlog, preserve prior decisions and dispatch one triage task per eligible finding.
---

Ren tasks are the only queue and index. Only the scanner holding the space review claim creates finding tasks or dispatches backlog work. In preview, show proposed changes without creating or editing tasks, starting agents or advancing checkpoints.

## Reconcile before applying limits

1. Page through `task_list` with this `spaceId`, `label: "security-finding"` and `includeDone: true`. Match the exact fingerprint in each description. Prefix it with the canonical repo URL and branch, even when a vendor ID exists. Without a stable vendor ID use the source, rule/advisory ID and affected component or relative file and symbol. Line numbers and revisions are evidence, not identity. If results might be distinct, keep both until confirmed.
2. Merge reports of the same issue only when scope and affected component agree. For dependencies match advisory aliases, ecosystem, package, version and manifest. Group advisories into one upgrade task only when the same change resolves them. Preserve every ID and decision. Never merge on a title, severity or CWE alone.
3. Reuse the matched task. Append materially new evidence once per observation. Preserve first seen, assignment, prior decisions, labels and verification history. If absent, `task_create` with this `spaceId`, `status: "backlog"`, scanner as holder, labels `security-finding`, severity, type and the initial `verification/reported` — or `verification/evidence-supported` when the source itself carried a validated verification record (for example a deepsec true-positive revalidation) — and a safe title like `[High] Dependency review`. Include the alias, URL, branch, fingerprint, all source IDs, affected component, observation time, SHA when available, evidence references, source verdict and provenance in the private description. Persist **every** distinct finding before selecting work, even below the severity floor. Flag previously resolved/ignored vendor records as held for reconciliation, not approved dismissals. On an ambiguous write, re-read by fingerprint before retrying. Never duplicate a task. A failed write blocks that repository's checkpoint.
4. When an item disappears from comparable complete coverage, note “not seen this time” and leave it open. For different scopes or partial imports leave it unchanged. Keep previously dismissed items suppressed within their approved scope; expired decisions or a recurrence after a verified fix need fresh review on the original task.

## Verification status

Every finding task carries one current status label `verification/<status>` — `reported`, `evidence-supported`, `runtime-confirmed`, `unproven`, `false-positive`, `fix-proposed`, `fix-validated`, `fixed` — defined in `security-verification`. The scanner sets only `reported` and `evidence-supported` at creation or when validated external evidence arrives, and records `fixed` after verify confirmed the landed change at the current revision. Verify and fixer own the other transitions on their own tasks. Each transition appends one dated line with actor, status and evidence reference; never delete prior statuses or evidence. When new evidence arrives for an existing task, note whether it changes the status and let the owning agent re-verify rather than changing a verification label yourself. A task's status stands only for the revision in its evidence.

## Dispatch and recover

On a regular review page through `task_list` with this `spaceId`, `label: "security-finding"` and `status: "backlog"`. Collect every page **before** starting agents so paging cannot skip newly shifted rows. Only select in-scope, scanner-held tasks with no review, prior dispatch or source hold. Include older tasks even with no changes. Apply the configured floor, putting confirmed KEV matches first even below the floor, then locally assessed priority or reported severity, then age. Unknown severity needs a decision. Send secrets to immediate `task_review` without copying values, outside the triage cap. Never dispatch a held task automatically.

For each selected row:

1. Reserve at most the configured number of distinct task IDs across all selected aliases in `active-review.md`. Reuse this dispatch list on recovery. Re-read each task with `task_get` before assignment. Skip any changed holder, human review, closed state or existing session.
2. Creation does **not** start work. Call `task_assign` with the installed triage ID and `start: "new"` once per selected task, without waiting for the previous investigation to finish. Ren starts independent sessions and changes a started Backlog task to `in_progress`. Confirm via the task's status, agent, session and activity. Report unconfirmed starts separately.
3. A missing response is not proof of failure. On recovery check the activity and holder first. If still held by scanner in Backlog with no handoff, assign once. If held by triage and confirmed never started, use `task_start` with `mode: "new"`. If uncertain, ask rather than duplicating work. Never automatically restart a working session.

Example: 100 distinct eligible findings create 100 Backlog tasks. With a limit of 10 starts, 90 remain in Backlog after dispatch. The next run starts 10 more, even with no new findings.
