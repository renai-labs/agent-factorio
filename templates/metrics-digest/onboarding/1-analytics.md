---
title: Connect your analytics
agent: metrics-analyst
---

Ask “Where do your product metrics live?” Check `space_profiles`, `app_list` and `app_get` for a connected analytics app, such as PostHog, Amplitude, Mixpanel, Google Analytics, Heap, Plausible or Statsig, or a warehouse, and suggest it. For a missing one, find it with `app_registry_list` and call `app_request_connect`, then wait. Verify access with one real read: list the projects and open one recent chart. Confirm the project, its time zone and the week start. Save them and the owner in `metrics-digest/memory.md`.
