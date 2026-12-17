---
title: Choose when Ren should collect changes and write notes
agent: release-manager
---

Offer two modes: keep a private running draft after merges, or wait until release time to collect changes. Explain the first runs more often. Manual requests work in both. Ask which events to follow: merges, releases or tags, successful production deployments, and/or a periodic roundup. Keep the shipping rule from `release-notes/products.md` independent of the events that wake Ren. Confirm which routes are for each release and which are weekly.

Load `release-tracking` and follow `events.md`. For each source prefer a matching native channel trigger, then a registry preset configured through the app's MCP or API, then @Browser to complete the provider's setup form. Use the inline webhook card for secret entry and delivery verification. Save choices for activation after preview. Show which events are ready, still need a provider delivery or are unsupported. Leave newly created hooks listening until tested. Never silently substitute a timer for an event.

Offer `weekly-changelog` independently. Use `schedule_list` to check its state. Pause it during setup if already active. If requested, confirm the local time and IANA timezone and set `when: {cron, timeZone}` via `schedule_update`. Use separate schedules if cadences differ. Record selections and tested IDs in `release-notes/memory.md`. Leave everything else off.
