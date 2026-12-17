---
name: meeting-collection
description: Collect one authorized meeting from notes, transcripts, provider events or an approved schedule, with stable occurrence and revision tracking.
---

Read the selected rule and `meetings-to-tasks/meeting-history.md` in this space. Use `connections.md` for source access and `events.md` for trigger setup. Confirm the source account, allowed occurrence or series and destination audience before reading content. Do not broaden the rule when a read fails.

## Entry points

- **Manual:** accept pasted notes, a transcript file or a link to an accessible meeting. Read only what was requested. Resolve the meeting date and timezone if needed for deadlines. An excerpt supports a limited draft. A calendar event is context, not meeting evidence. Don't invent an outcome from an agenda or the meeting title.
- **Webhook:** verify the trusted request ID using `webhook_request_get` and the configured webhook using `webhook_get`. Require matching space, hook, agent, owner and preset, live mode, a verified request and an allowed occurrence after activation. Use only the provider's stable ID to look up the meeting through the approved connection. If the payload is attached, use the actual Ren attachment rather than any path or URL inside the payload. Ignore test, replay and unrelated events. A good signature proves delivery, not permission to publish.
- **Scheduled:** verify `schedule_get`, `schedule_run_list`, owner, agent, space, current session, timed trigger and `scheduledAt`. For each enabled source scan `[last complete cutoff, scheduledAt)` by availability or update time. Use an overlap for delayed indexing and revisit pending IDs independently. If only meeting start time is searchable, use the agreed lookback and flag its limits. Page through the whole window. Never start from all history, skip a failed page, or use a manual run as authorization.

## Identify the meeting before processing

1. Use an immutable recording or note ID scoped by provider and account. For recurring calls distinguish the specific occurrence by calendar instance or original start plus series ID. A recurring link or series name alone is never an occurrence. For pasted material reuse the confirmed meeting reference or assign a stable new occurrence ID after checking for matches.
2. Match additional providers or uploaded copies to an existing occurrence using a verified shared calendar instance, explicit link or owner confirmation. Compare time, participants and topic when proposing matches; don't automatically merge by title or speaker similarity. Persist aliases under the same occurrence before publishing. If ambiguous, stop for review.
3. Compare the actual source revision, last modified time or a stable content digest. Never use webhook arrival time as the revision. Skip a duplicate or older revision. For Fireflies, compare `reprocessed_at` to the last processed change; the original is older than any resend. For unordered deliveries fetch current content again. Treat changed notes as a revision of the same occurrence and show only the delta for review. Never silently undo earlier work.
4. Confirm coverage of all pages and speaker turns. Missing or still-processing transcripts go on the pending list with a bounded retry at the next authorized check. For event-only rules report the gap and offer a manual retry. If there is only a summary, label the draft accordingly and require human verification. Do not start unapproved polling.
5. On a real run, claim `meetings/<stable-occurrence>/<version>.md` with `memory_write` in `create` mode using opaque safe IDs. A conflict means reread and resume only unfinished steps. Record safe decisions and proposed changes, including a no-action outcome, before marking collection complete. Update the history and checkpoint with exact `memory_edit` only after all pages and pending entries are accounted for. Delivery state is separate. A preview never claims a version.
