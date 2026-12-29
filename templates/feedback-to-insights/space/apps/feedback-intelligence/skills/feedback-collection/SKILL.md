---
name: feedback-collection
description: Gather bounded feedback from approved sources, CSVs and authenticated events with coverage and retry tracking.
---

Read the current product's `feedback-to-insights/automation.md` and exclusions. Accept pasted material, an attached export or an explicitly chosen folder as a complete starting point. A file attached to a chat is not automatically in Drive. Keep the original unchanged. Do not silently expand a sample to a full import.

## Connect only selected sources

For GitHub Issues use only the native GitHub channel. Check `channel_install_list`, `channel_mapping_list` and `repository_list` and use authorized `gh` operations on the selected repository. If necessary request `channel_install_request_connect` with `provider: github`, the installed agent ID and no triggers for an unlinked repository. Never replace an existing mapping, request a GitHub registry app or create a separate GitHub webhook.

For other sources inspect `space_profiles`, `app_list`, `channel_install_list` and `channel_mapping_list` where relevant. Verify actual account and tools, not just the listing. Search `app_registry_list` and `app_get` for requested missing apps. Use `app_request_connect` for the chosen app, wait and retry the scoped read. Never ask for tokens in chat. A team may use any subset of these sources:

| Source | Read only the agreed scope |
| --- | --- |
| Support or email | Selected queue, inbox, tag, sender group or folder. Fetch the original customer's turns and relevant replies. Exclude internal notes, signatures, bot messages and quoted history. For Freshdesk or Front use the app's own read skill. |
| Slack | Selected channels and their relevant threads only. Use available `slack_read_channel` and `slack_read_thread` operations, not scheduled public search. Never infer customer identity from a teammate forwarding a message. Link only approved unclaimed places using `channel_install_request_connect` with no triggers when necessary. |
| Calls | Read only approved customer-facing meetings. Match recording and occurrence, distinguish customer statements from the interviewer, and flag summaries lacking primary evidence. |
| Surveys, boards and files | Match the exact form, response, question, board, sheet and range. Keep rating scales separate from text. Votes, staff endorsements and repeated submissions are not independent customer comments. |
| CRM and analytics | Enrich verified identities or check aggregate behavior only within the chosen account and scope. Never import a whole directory, event stream or sales pipeline. |

## Collect incrementally

For an event, verify the actual hook and request using `events.md`. For a timed job, require the active owner-approved schedule and a matching timed session in `schedule_run_list`. Use its `scheduledAt` as cutoff, not wall-clock completion. For each source page through the approved interval `[last complete cutoff, cutoff)`, preferably by record update time. Start at the approved activation or import boundary. Use a limited overlap for late arrivals, and retain the same source IDs for replays and edits. If only creation dates are available, state the lookback and potential gaps.

Collect in small batches. Pass the source alias, stable record or turn ID, original time, version time, verified identity and minimal relevant evidence to `feedback-extraction`. Stop before unrelated personal data. Preserve coverage counts, pagination and omissions. An empty successful read is different from failed access. Don't advance a cursor on partial reads, failed writes or unverified output. After a verified save update just that source's cursor with exact `memory_edit`. Keep a failed source retryable; don't claim a cross-source trend if the input mix changed.
