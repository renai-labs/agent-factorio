---
title: Find the apps where work happens
agent: team-status-manager
---

Check `space_profiles`, `app_list`, `channel_install_list`, `channel_mapping_list` and `repository_list` for usable connections. Suggest only relevant ones. Ask “Which of these should I use? A single task board is enough.” Ren tasks, code reviews, chat, meeting notes, documents or a pasted update can each stand alone. Search `app_registry_list` for a requested app before proposing a substitute.

For a selected registry app check `app_get` and the active profile's actual tools. If missing, call `app_request_connect` for that app, wait for the user's connection message and recheck. For native channels use `channel_install_request_connect` only when needed and authorized, with the installed agent and no event triggers. Explain any link's effect on routing before asking. Never take over an existing mapping. Don't collect tokens or require a webhook. Record unavailable reads and let the owner narrow the plan. Pasted examples alone support on-demand drafts.
