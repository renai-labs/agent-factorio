---
title: Preview a real release and turn on the chosen automations
agent: release-manager
---

Use `release-tracking` and `changelog-generator` to show the previous release, or the last seven days when there is no release. Show the evidence, one preview per selected audience, what is still unreleased, missing sources and where each version would go. If no data is available, ask for a pasted example or use a clearly labeled illustration. Apply style corrections. The preview must not post, request publication, mark anything delivered or change a live checkpoint.

Summarize source scopes, proposed starting revisions, per-route policies, chosen triggers, local times and gaps. Ask the owner to confirm. Only then establish the starting baselines in `release-notes/release-history.md`, record activation time, mark setup complete and activate the confirmed, tested rules. This starting point is not a publication receipt. Exclude historical releases from automatic delivery. Leave unresolved products manual only.

For GitHub, activate the chosen repository triggers as described in `release-tracking` → `events.md`. For other providers use `webhook_update` with `mode: live` for verified hooks. Use `schedule_resume` for selected schedules. Read back mappings, actual modes and next run times, save them and report failures. Check for missed events since the confirmed starting point. Finish with how to request a draft or change these choices later.
