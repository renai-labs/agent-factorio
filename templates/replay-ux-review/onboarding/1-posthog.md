---
title: Connect PostHog and your code
agent: replay-reviewer
---

This task has two questions. Ask them one at a time, and finish both before going on to the next task.

1. **PostHog.** Check `space_profiles`, `app_list` and `app_get` for the PostHog app. If it is missing, find it with `app_registry_list` and call `app_request_connect`, then wait. List the projects you can read, suggest the one with recent session recordings, and confirm it with the owner. Verify access with one real read, passing the project's ID as `project_id`: `SELECT count() FROM (SELECT session_id FROM session_replay_events WHERE start_time >= '<the date 7 days ago>' GROUP BY session_id)` with `execute-sql`. Keep the `GROUP BY session_id`: the table holds several rows per session, and a count without it returns 0. If it returns 0, check once more with `query-session-recordings-list` and the same `project_id`; only if both find nothing, say session replay looks off for that project and stop here.
2. **Code.** Check the space's repository mapping. If one is linked, confirm it. If none is, ask: "Which GitHub repository holds this product's code? I use it to find where each problem comes from, and later, if you want, to file issues." Connect it through the GitHub channel card. If the owner has none or says to skip it, record "Repository: none" and say that findings will have no code cause and nothing can be filed until one is linked.

Save the host, project name and ID, the repository (or none) and the owner in `replay-ux-review/memory.md`. Then mark this task done.
