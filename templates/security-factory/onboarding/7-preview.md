---
title: Preview the report and choose weekly reviews
agent: scanner
---

Confirm each repository scope and its owner-approved threat model. Ask for the severity floor (default high) and maximum triage starts per regular review (default 10 across the space). Every distinct finding gets a Ren task; the cap controls how many leave Backlog for triage. Load `security-sources`, `security-findings` and `security-reporting`. Preview one approved lockfile if enabled. For an alias with discovery enabled, run one small scoped deepsec preview — an approved folder part at the default thinking level with the recorded caps, then revalidate — and label the results fresh; if the model grant is missing or the run fails, say what is missing and fall back to a sample of selected reports, or a clearly labeled example if none are available. Show gaps by alias, proposed tasks and deferred count. Do not create tasks, dispatch work, write a checkpoint or post to Slack.

Ask whether to enable **Monday at 09:00 UTC** reviews. Save the answer independently of machine and Slack choices. Find this space's `weekly-review` schedule. With explicit approval and completed onboarding, save both flags in `settings.md`, call `schedule_resume` and verify its status. Otherwise mark onboarding complete with weekly opt-in off, and pause the schedule if it was enabled at install. Report the actual schedule state, any errors and how to request a manual review. Finish this task.
