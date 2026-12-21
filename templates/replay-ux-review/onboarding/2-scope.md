---
title: Choose what to review
agent: replay-reviewer
---

Find the project's busiest pages in recorded sessions of the last 7 days with one `execute-sql` query on `session_replay_events` grouped by `first_url` path, and show the top ten with their session counts. Ask which pages or flows matter most, such as signup, onboarding, checkout or settings, and suggest the ones with the most sessions and errors. Then propose a budget per run: 30 sessions triaged and 5 watched on video, and say that each video scan costs PostHog Replay Vision credits (about $0.02–$0.15 a session). Check `vision-quota-get` and show the remaining credits. Save the scope, period and budget in `replay-ux-review/memory.md`.
