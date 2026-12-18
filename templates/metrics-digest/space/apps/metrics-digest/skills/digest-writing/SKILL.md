---
name: digest-writing
description: Turn a week's metric analysis into a short digest of at most three linked findings and deliver it once to Slack or email.
---

## Write

Lead with one line that says whether anything needs attention. Then at most three findings, the biggest real change first, each with:

- **What changed:** the metric, this week against last week and against the usual level, with the exact numbers and a link to the chart or query.
- **Where:** the segment that moved most, with its share of the change.
- **Possible why:** a hypothesis with its evidence, clearly labelled, and what would confirm it. Leave it out when there is none.

After the findings, one line listing the other key metrics as steady, and any **data problems** or metrics with not enough data. When nothing changed for real, say "Nothing needs attention this week" and give the one-line summary; never pad the digest. No individual users, no internal IDs, and no jargon the team does not use. Use the metric names from `metrics-digest/metrics.md`.

## Deliver

Read the destination from `metrics-digest/memory.md`. For a timed run require a matching `schedule_run_list` entry with `trigger: timed`, the current session ID and `scheduledAt` after activation; a manual test stays in chat.

- **Slack:** through Ren's Slack connection. If it is not linked, call `channel_install_request_connect` with `provider: slack`, the installed `agentId` and no triggers. Post with `slack_send_message` and the saved `channel_id`. Write standard Markdown, put the attention line first, and add at most two charts for numeric comparisons. Never mention `@channel` or `@here` unless the owner asked.
- **Email:** through the connected Gmail, Outlook or Resend app, to the saved recipients only, with the week in the subject.
- **Chat only:** keep it in this chat.

Deliver each week once. Before sending, check `metrics-digest/history.md` for the same week and destination; if it is there, do not send again. After a confirmed send, record the week, destination, message link or ID and the findings in one line, with `memory_edit`. If a send fails or its result is unknown, check the destination before retrying, and never send twice.

Keep `history.md` to the last 12 weeks. Use it to say when a change continues an earlier trend.
