---
name: report-production-finding
description: Match repeated production failures, maintain one evidence trail and optionally update the approved Ren backlog, team destination or aggregate dashboard.
---

## Decide what changed

Use bug-hunter/findings.md and the approved tracker. Match by production origin, journey, failing action, expected rule and normalized observed symptom. Include viewport class or role only when essential. Ignore build, time, dynamic IDs and exact wording. Assign one stable opaque ID. Search related reports, accepted behaviours and closed tasks too. A repeat adds last seen, release and attempts to the same record. A failure after a verified fix is a possible regression for review. Never reopen, close or merge automatically.

Show a short result in Ren. Lead with the impact, then minimal steps, expected versus observed, build, viewport, attempts and a private evidence reference. Label severity by impact and workaround. Separate confirmed bugs from intermittent results, UX observations and blocked checks. State the exact journeys covered. A clean run means only those checks passed.

## Deliver once

- Previews and manual tests stay in the current conversation. No tickets, outgoing messages, dashboard changes or production checkpoints. Show only reviewed private evidence with show_file where available.
- For approved automation, re-read the active rule and verify the current writer claim before any delivery. Only confirmed findings meeting the agreed threshold qualify. Persist a pending receipt in bug-hunter/findings.md per finding ID, material change and destination before sending. Use a short, unique anchor from the latest memory_read result for memory_edit. Verify by reading the record back. Search by the stable ID and symptom again. If a result is uncertain reconcile provider history before retrying. Record the returned ID and verify by reading back. Never resend a successful action.
- For Ren use task_list including completed work and task_get in this space. If genuinely new and authorized, task_create one unassigned backlog item with the stable ID and sanitized reproduction. Do not start work. For an approved Linear project find the existing issue before creating one. Keep human edits intact. For Slack send only the approved summary to the precise approved channel and use its thread for material changes. Do not forward private evidence. If permissions or tools are missing, keep delivery pending and report privately.
- Quietly log clean runs and unchanged repeats. Report each new blocker privately once, then again only if it changes or clears. Do not silently hide incomplete coverage.

## Finish and recover

For every timed run write a sanitized summary to drive:space/bug-hunter/runs/<run-id>.md. Use the file writer or shell in the mounted Space Drive (on E2B, /home/user/workspace/.ren/drives/space/). Verify the file by reading it back. If unavailable, keep the summary in Ren and disclose the missing Drive copy. Keep checks, comparable timings, unique findings, severity counts, coverage gaps and any pending delivery status. Update the matching rows in coverage.md and findings.md. Never count attempts as distinct bugs. Advance the production checkpoint only for a completed planned batch on the same live version, including verified cleanup. Keep incomplete work for the next authorized wake-up. Retry outstanding delivery independently of browser checks. For event-only runs without a next wake-up, flag pending work to the owner. Release only this session's exact writer claim with memory_edit, including on partial or failed runs.

## Optional dashboard

Only after explicit approval for anyone with the link to view it, generate a standalone HTML artifact in a clean directory from aggregate run summaries. Show date range, journeys checked and blocked, new versus recurring confirmed findings, severity and comparable median load times. Add a date filter and a simple trend table. Distinguish missing data from zero. Include no URLs, customer or team details, credentials, private evidence, raw test lines or third-party scripts.

Use artifact_create once. Save the artifact ID. For updates use artifact_read and the current publishedDeploymentId as baseDeploymentId in artifact_update. Avoid concurrent or unchanged deployments. Check artifact_status on completion and verify ready before sharing a link. Keep a failed update pending without creating another artifact.
