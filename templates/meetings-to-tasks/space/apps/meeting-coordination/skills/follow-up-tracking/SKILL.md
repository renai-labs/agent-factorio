---
name: follow-up-tracking
description: Recheck outstanding commitments before the next recurring meeting and prepare a brief or send separately authorized reminders.
---

For an on-demand question, read the selected series and current task records, return the brief and stop. Never send an unsolicited reminder. Use only confirmed commitments, not every open task assigned to someone who attended.

## Set up an optional recurring check

Confirm series ID, calendar, organizer, timezone, lead window and preferred contact hours. Verify access to actual upcoming occurrences, including exceptions, and to the corresponding tasks. Choose the cadence of the paused `meeting-follow-ups` job so it runs inside the agreed window; the default daily check at 08:00 suits a next-24-hour brief. For shorter windows confirm an appropriate cadence or keep it manual. Agree separately on whether to send anything, to whom, where, and what can be included. Never invite attendees or change the meeting.

## Before the next occurrence

1. Verify an active rule and the actual timed run via `schedule_get` and `schedule_run_list`. Confirm owner, agent, space, schedule ID and current session. Use the current time for contact eligibility. Re-read the calendar now. Match the specific next instance, not a recurring link. Account for exceptions, cancellations, changes of timezone and daylight saving. Skip a canceled, past, already-started or out-of-window occurrence. If the calendar is inaccessible, return a gap in Ren; never guess a start time.
2. Re-read each mapped task and recent activity. Distinguish completed, still open, blocked, reassigned, overdue, dismissed, and unavailable. Honor current owner, status and due date over historical notes. Never describe a missing record as complete or a date-only promise as overdue before the local day has ended. Flag disagreements for review. Do not edit or reopen tasks.
3. Prepare a short agenda: progress since the last occurrence, commitments needing attention, decisions to revisit and open questions. Include actual task links when allowed. If everything is settled and there are no open questions, skip contact.
4. For an enabled reminder, verify the exact recipient, access, opt-out and quiet hours again. Recheck the occurrence and live task state immediately before sending. Group that person's eligible items into one concise message. Use `task-publishing/receipts.md` with the stable calendar occurrence ID (including the original instance identity when rescheduled), recipient and purpose. Never resend just because a meeting moved or a title changed. Suppress missed windows rather than sending late. A private brief in Ren is the default.

For each occurrence run `python3 -I scripts/reminders.py` from this skill with JSON on stdin. Include only individually authorized recipients currently within contact hours, excluding opt-outs. Map live actionable states to `open` or `blocked`; leave all other states out of those categories. Use scoped task IDs. The result groups candidate IDs by current owner, not permission to send. On error keep a draft.

```json
{"now":"2026-12-15T07:00Z","start":"2026-12-15T11:00Z","leadMinutes":240,"canceled":false,"recipients":["member-1"],"tasks":[{"id":"board:T1","owner":"member-1","state":"open","verified":true}]}
```
