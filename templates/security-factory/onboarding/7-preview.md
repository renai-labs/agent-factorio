---
title: Preview the report and choose weekly reviews
agent: scanner
---

Confirm that repository scope and the owner-approved threat model are saved. Ask for the severity floor (default high) and maximum new tasks per regular review (default 10). Load `security-sources`, `security-findings` and `security-reporting`. Preview one approved lockfile if enabled and a small sample of the selected reports, or a clearly labeled example if none are available. Show gaps, proposed tasks and deferred count. Do not dispatch work, write a checkpoint or post to Slack.

Ask whether to enable **Monday at 09:00 UTC** reviews. Save the answer independently of machine and Slack choices. Find this space's `weekly-review` schedule. With explicit approval and completed onboarding, save both flags in `settings.md`, call `schedule_resume` and verify its status. Otherwise mark onboarding complete with weekly opt-in off, and pause the schedule if it was enabled at install. Report the actual schedule state, any errors and how to request a manual review. Finish this task.
