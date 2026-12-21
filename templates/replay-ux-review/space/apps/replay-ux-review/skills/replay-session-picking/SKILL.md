---
name: replay-session-picking
description: Choose which session replays are worth reviewing from PostHog, by friction signals such as errors, rage and dead clicks, within a page scope and a session budget, skipping sessions already reviewed.
---

Read the scope and budget in `replay-ux-review/memory.md`: the project, the pages or flows in scope (URL patterns), the period (default the last 7 closed days), and how many sessions to triage and to watch per run (default 30 and 5). Read `replay-ux-review/reviewed.md` for sessions already done.

## 1. Find candidates with one query

Use the PostHog app's SQL tool (`execute-sql`) on the saved project. Adjust the period and the URL filter, and keep the limit at three times the triage budget:

```sql
SELECT
    s.session_id AS session_id,
    min(s.min_first_timestamp) AS started,
    any(s.first_url) AS first_url,
    round(sum(s.active_milliseconds) / 1000) AS active_s,
    sum(s.click_count) AS clicks,
    sum(s.console_error_count) AS console_errors,
    any(f.rage) AS rage, any(f.dead) AS dead, any(f.exceptions) AS exceptions
FROM session_replay_events AS s
LEFT JOIN (
    SELECT $session_id AS session_id,
        countIf(event = '$rageclick') AS rage,
        countIf(event = '$dead_click') AS dead,
        countIf(event = '$exception') AS exceptions
    FROM events
    WHERE timestamp >= now() - INTERVAL 7 DAY AND event IN ('$rageclick', '$dead_click', '$exception')
    GROUP BY session_id
) AS f ON f.session_id = s.session_id
WHERE s.min_first_timestamp >= now() - INTERVAL 7 DAY
    AND s.min_first_timestamp < now() - INTERVAL 1 HOUR
GROUP BY s.session_id
HAVING active_s >= 5
ORDER BY coalesce(rage, 0) * 3 + coalesce(dead, 0) * 2 + coalesce(exceptions, 0) * 3 + console_errors DESC, started DESC
LIMIT 90
```

For a page scope, add `AND s.first_url LIKE '%/checkout%'`, or filter the friction subquery on `properties.$pathname`. If the query fails, read the error, check the table and column names with the app's schema tool, and fix it; `query-session-recordings-list` with `console_error_count` or `activity_score` filters is the fallback.

## 2. Choose within the budget

Drop sessions already in `reviewed.md` and sessions still running (started less than an hour ago). Take the top of the list up to the triage budget, and keep a few quiet sessions (no friction signals, normal activity) from the same pages, about one in five, so the review also catches problems that leave no error behind. When too few sessions match, say so instead of widening the scope on your own.

Give each chosen session its replay link: `<PostHog host>/project/<project id>/replay/<session id>`.
