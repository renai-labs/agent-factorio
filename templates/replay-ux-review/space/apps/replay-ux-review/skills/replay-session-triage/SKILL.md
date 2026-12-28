---
name: replay-session-triage
description: Turn a session replay's events and console logs into a short timeline, find the friction and defects it already proves, each tied to a log line, and pick the moments that need the video.
---

Work one session at a time. Text is cheap; video is not, so settle what the timeline can settle here.

## 1. Build the timeline

Pull the session's events with the PostHog app's SQL tool (`execute-sql`) and the saved `project_id`, bounded to the session's day:

```sql
SELECT timestamp, event, properties.$current_url AS url, properties.title AS title, properties.$event_type AS event_type,
    elements_chain AS chain, properties.$exception_types AS exception_types,
    properties.$exception_values AS exception_values
FROM events
WHERE $session_id = '<session id>'
    AND timestamp >= toDateTime('<started>') - INTERVAL 1 MINUTE
    AND timestamp < toDateTime('<started>') + INTERVAL 1 DAY
    AND event NOT IN ('$snapshot', '$web_vitals', '$feature_flag_called', '$set', '$identify')
ORDER BY timestamp
LIMIT 1000
```

Add the session's console errors and warnings from `session-recording-console-logs-list` when `session-recording-get` reports any. Some connections have that tool switched off; then leave `console` out, since `$exception` events already carry the errors the page's code raised. Save `{"started": ..., "columns": ..., "results": ..., "console": [...]}` to a file in the workspace and run from this skill's directory:

```sh
python3 -I scripts/session_log.py < session.json
```

It prints one line per action and response, with seconds from the start of the recording. Page titles show on page views: a title such as "Not found" or "Error" is how a broken link or a failed page shows up in the timeline.

## 2. Read it like a reviewer

Find what the timeline proves on its own:

- **bug**: the product broke: an error, a control that does nothing (`dead click`), a page that failed.
- **ux**: it worked, but the user struggled: rage clicks, the same action repeated, going back and forth between pages, a form started and abandoned, a long pause on one step.
- **user_error**: the user made a mistake the product handled correctly. Note it, never file it.

For each problem write the kind, a headline of eight words or fewer naming the control or step, the timeline lines that show it (their seconds and text), and a confidence from 0 to 1. Report only what the lines show plainly; an empty list is the normal result for a quiet session. Never infer a request, an error or a screen the timeline does not contain, and when the timeline ends before something finished, its outcome is unknown.

## 3. Decide what needs the video

Ask for video only where seeing the screen would change a conclusion: whether any feedback, spinner or error appeared after an action, a layout or visibility problem (something off-screen, covered or unreadable), or what the user was looking for during a long pause or a back-and-forth. Write each as a question with its time range in recording seconds, such as "0:14–0:22: does anything appear after Pay now is clicked?". A session whose problems are already proven by an error needs no video.

Keep the per-session result (problems, video questions, replay link) for `replay-video-check` and `replay-issue-filing`, and add the session ID to `replay-ux-review/reviewed.md` once its review ends.
