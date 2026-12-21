---
title: Connect PostHog and your code
agent: replay-reviewer
---

Check `space_profiles`, `app_list` and `app_get` for the PostHog app. If it is missing, find it with `app_registry_list` and call `app_request_connect`, then wait. List the projects you can read, suggest the one with recent session recordings, and confirm it with the owner. Verify access with one real read: the count of recordings in the last 7 days with `execute-sql` on `session_replay_events`. If there are none, say session replay looks off for that project and stop here.

Check the space's repository mapping. If none is linked, ask which GitHub repository holds the product's code, and connect it through the GitHub channel card. It is optional: without it, findings have no code cause and nothing is filed.

Save the host, project name and ID, the repository and the owner in `replay-ux-review/memory.md`.
