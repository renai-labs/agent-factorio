---
name: replay-session-picking
description: Choose which session replays are worth reviewing from PostHog, by friction signals such as errors, rage and dead clicks, within a page scope and a session budget, skipping sessions already reviewed.
---

Read the scope and budget in `replay-ux-review/memory.md`: the project, the pages or flows in scope (URL patterns), the period (default the last 7 closed days: from the date 7 days ago to today's date, UTC, today excluded), and how many sessions to triage and to watch per run (default 30 and 5). Read `replay-ux-review/reviewed.md` for sessions already done.

## 1. Find candidates with one query

Use the PostHog app's SQL tool (`execute-sql`) with the saved project's `project_id`. Write the period as literal dates, such as `'2026-12-14'`. `session_replay_events` holds several rows per session and its fields are per-session aggregates, so always `GROUP BY session_id`: a query without it, even `count()`, returns 0. Set the URL filter, and keep the limit at three times the triage budget:

```sql
SELECT
    s.session_id AS session_id,
    min(s.start_time) AS started,
    any(s.first_url) AS first_url,
    round(sum(s.active_milliseconds) / 1000) AS active_s,
    sum(s.click_count) AS clicks,
    sum(s.console_error_count) AS console_errors,
    any(f.rage) AS rage, any(f.dead) AS dead, any(f.exceptions) AS exceptions
FROM session_replay_events AS s
LEFT JOIN (
    SELECT $session_id AS session_id,
        count() AS events,
        countIf(event = '$rageclick') AS rage,
        countIf(event = '$dead_click') AS dead,
        countIf(event = '$exception') AS exceptions
    FROM events
    WHERE timestamp >= '<from>' AND timestamp < '<to>' AND $session_id != ''
        AND event IN ('$pageview', '$autocapture', '$rageclick', '$dead_click', '$exception')
    GROUP BY session_id
) AS f ON f.session_id = s.session_id
WHERE s.start_time >= '<from>' AND s.start_time < '<to>'
GROUP BY s.session_id
HAVING active_s >= 5 AND coalesce(any(f.events), 0) > 0
ORDER BY coalesce(rage, 0) * 3 + coalesce(dead, 0) * 2 + coalesce(exceptions, 0) * 3 + console_errors DESC, started DESC
LIMIT 90
```

For a page scope, add `AND s.first_url LIKE '%/checkout%'`, or filter the friction subquery on `properties.$pathname`. `session_replay_events` has `start_time`, `end_time`, `first_url`, `active_milliseconds`, `click_count` and `console_error_count`, among others. If the query fails, read the error, which lists the table's fields, and fix it; `query-session-recordings-list` with `console_error_count` or `activity_score` filters is the fallback.

## 2. Choose within the budget

Drop sessions already in `reviewed.md`. Take the top of the list up to the triage budget, and keep a few quiet sessions (no friction signals, normal activity) from the same pages, about one in five, so the review also catches problems that leave no error behind. The query already leaves out sessions without events, which have no timeline to read. When too few sessions match, say so instead of widening the scope on your own.

Give each chosen session its replay link: `<PostHog host>/project/<project id>/replay/<session id>`.
