---
title: Choose where and when it goes
agent: metrics-analyst
---

Ask “Where should the digest go, and when?” Offer a Slack channel, email recipients or this chat only. For Slack, link Ren's Slack connection with `channel_install_request_connect` (`provider: slack`, the installed `agentId`, no triggers) and confirm the channel. For email, connect the chosen app with `app_request_connect` and confirm the recipients. Set `weekly-metrics-digest` with `schedule_update` while paused to the chosen day and time in the owner's time zone, resume it only after approval, and confirm `nextRunAt`. Save the destination in `metrics-digest/memory.md`.
