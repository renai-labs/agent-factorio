---
title: Set the timing and destination for each version
agent: team-status-manager
---

Offer on-demand only, a weekday standup at 09:00, a Friday recap at 16:00, or both. Confirm the IANA timezone, workdays and local times. If assisted, propose a check-in 30 minutes before each daily cutoff. Ensure the jobs line up on the same workdays, accounting for midnight crossings. Show the next local times for confirmation. The daily job reads replies at the cutoff; no third polling job is needed.

For each version confirm a Ren draft, human review before sending, or explicit automatic delivery. Default to draft; offer review for external audiences. Verify account, exact destination, reader permissions and write capability without posting. Use the connection flow from step 2 only for selected destinations. Save route IDs, policy and reviewer. A channel link alone grants no permission to send.

Use `schedule_list` scoped to this space. Match only this agent's installed jobs by ID and slug. Keep them paused. Use `schedule_update` with `when: {cron, timeZone}` for chosen times. Re-read the actual configuration and save IDs, including the owner. Unmatched or unverified jobs stay off. If separate teams need independent schedules, use separate plans and spaces rather than overwriting another team's job.
