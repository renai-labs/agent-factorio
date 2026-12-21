---
title: Choose what to review
agent: replay-reviewer
---

Start from the project's own data, not from what you know about the product. Run this `execute-sql` query with the saved `project_id`, the date 7 days ago written out, and show the top ten as a table:

```sql
SELECT replaceRegexpAll(path(first_url), '/[A-Za-z0-9_-]*[0-9][A-Za-z0-9_-]{7,}', '/:id') AS page,
    count() AS sessions, sum(errors) AS console_errors
FROM (
    SELECT session_id, any(first_url) AS first_url, sum(console_error_count) AS errors
    FROM session_replay_events
    WHERE start_time >= '<the date 7 days ago>'
    GROUP BY session_id
)
GROUP BY page
ORDER BY sessions DESC
LIMIT 10
```

Keep the inner `GROUP BY session_id`: the table holds several rows per session, and a query without it returns nothing. The outer expression folds IDs in paths into `/:id`, so one page with many records counts once. Then ask which pages or flows matter most, and suggest the two or three with the most sessions and errors from that table. "Everything" is a valid answer.

Then propose the budget per run: 30 sessions triaged and 5 watched on video. Call `vision-quota-get`, show the remaining credits, and say that each video scan costs PostHog Replay Vision credits (about $0.02–$0.15 a session). Save the scope, period and budget in `replay-ux-review/memory.md` once the owner agrees, and mark this task done.
