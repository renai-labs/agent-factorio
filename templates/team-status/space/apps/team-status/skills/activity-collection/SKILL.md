---
name: activity-collection
description: Gather scoped evidence from the team's chosen tools for a standup, recap or catch-up. Ask optional check-in questions only in the authorized check-in job.
---

Read `team-status/memory.md`, `team-status/team-directory.md`, `team-status/work-tracker.md` and `team-status/digest-history.md` in the selected space. Identify the plan, projects, audience and allowed accounts. Look up actual tool capabilities for this run. Never connect additional apps or broaden a query to compensate for missing access.

## Fix the time window before reading

- For a timed report, use the run's `scheduledAt`, not its start time or the time the last query finishes. From this skill's directory run `python3 -I scripts/window.py --cadence daily --zone Europe/Berlin --end END --since CHECKPOINT`, substituting the saved cadence, zone and offset-aware ISO instants. Use the last **complete collection** for this cadence and plan, or activation for the first run. A duplicate or older cutoff means stop. Persist the returned UTC bounds with the edition. A skipped run is covered by the next one.
- For a preview without a checkpoint, omit `--since` for the previous weekday cutoff (including weekends on Monday) or the prior weekly cutoff. For custom workdays, catch-ups and historical requests supply explicit bounds. Interpret local dates in the chosen zone; an inclusive final date ends at the following local midnight. Resolve ambiguous clock times first. Never guess an absent live checkpoint.
- Use `[start, end)`: include changes exactly at the start, exclude the end. Widen coarse API queries then apply these exact bounds locally. Review a small overlap for late-indexed changes and compare event IDs against prior editions. Flag late evidence as a correction, not a second accomplishment. If Python or timezone data is unavailable, use equivalent timezone-aware date tools; stop automatic work if boundaries are uncertain.

## Gather evidence

Read only confirmed projects. Page to exhaustion or the lower bound in a verified descending timeline. Follow relevant threads and fetch state transitions, including reversals, within the window. Re-read open blockers and imminent deadlines even when their original records are older. Separate current snapshots from timestamped changes. Never apply a post-cutoff update to an earlier report.

| Source | Collect | Watch for |
| --- | --- | --- |
| Tasks or boards, including Ren tasks | Stable project and item IDs, transitions, assignments, due dates, dependencies, comments and links | Reopened work, local meanings of done, date-only deadlines |
| Repositories | Linked tickets, review requests, merged changes and actual deployments | Drafts, closed unmerged work, staging, rollbacks, bot noise |
| Team chat | Approved channel history and the relevant thread replies, explicit decisions and blockers | Suggestions vs decisions, quoted material, cross-posts and permissions |
| Notes, docs and meetings | Dated edits, decisions and named commitments from selected pages or series | Draft plans, canceled events, meeting attendance without evidence of work |

Use only capabilities present in this context. For native Slack, use `slack_read_channel` and `slack_read_thread` with approved IDs if available. Do not rely on `slack_search_public` in scheduled chats. For native GitHub use the selected repository's read access and available tools. For each other app inspect its connected tools and load its skill when relevant. A selected task board alone is a valid report.

Keep a working list of `(project, account, source, record ID, event ID, occurred at, actor ID, state or fact, related IDs, permalink, visibility)`. Preserve original timestamps and source links. Avoid raw bodies in memory. Record per-source range, pagination completion, missing permissions, rate limits and gaps. Empty results from a successful read are not a failed read. Mark affected versions partial if a required read or recheck fails. Never turn missing data into a claim about a person.

For the assisted job and for collecting responses before a daily report, follow `check-ins.md`. Otherwise do not solicit updates.
