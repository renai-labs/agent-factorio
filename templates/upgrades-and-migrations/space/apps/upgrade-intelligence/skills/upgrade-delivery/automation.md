# Scheduled upgrades

Read `upgrades-and-migrations/automation.md` with the current `spaceId`. Keep both jobs paused until the owner has seen one real upgrade preview and approved the policy, the repositories and the authority.

## The two jobs

| Job | Does | Default |
| --- | --- | --- |
| `weekly-upgrades` | Full `upgrade-planning`, then execute and deliver the top eligible groups within the open pull request limit, and refresh open upgrade pull requests | Monday 09:00 in the owner's time zone |
| `daily-security-check` | Only known vulnerabilities in resolved versions, from Dependabot alerts, the audit command and deps.dev advisories. Skips the cooldown | Weekdays 08:00; optional |

1. Use the installed jobs, or ones created in this chat when the template was added to an existing space. Verify each ID, owner, space and agent with `schedule_list` and `schedule_get`, including any name suffix. Set `when: {cron, timeZone}` with `schedule_update` while paused. After approval call `schedule_resume` for the chosen jobs only and confirm the status and `nextRunAt`. Save the IDs, cutoff and scope.
2. For each timed run require a matching `schedule_run_list` entry with `trigger: timed`, the current session ID and `scheduledAt` after activation. A manual test run is private: it may plan and verify, and it pushes nothing unless the owner says so in that chat.
3. Work through the approved repositories in a stable order. Process at most the batch limit (default 2 upgrades per run) and never exceed the open pull request limit. Leave the rest for the next run, noted as deferred with the reason.
4. Report only changes: pull requests opened or updated, CI results, a security finding, a broken baseline, a decision needed or lost access. A short weekly summary may list what was deferred and when it becomes eligible. Stay silent when nothing changed.

## The ledger

One line per open upgrade pull request and per deferred item: `repository | packages | from -> to | kind | state | pull request | head commit | CI | next check`. An item's key is repository, package set and target versions. Skip a key that already has an open pull request or a recorded decision to skip. Remove a line when its pull request is merged or closed, or when the deferral expires and the item is re-planned. No logs, secrets or diffs here.

## One writer at a time

Before pushing or editing the ledger, use `memory_edit` on `upgrades-and-migrations/automation.md` to replace the exact line `Writer: idle` with `Writer: <session ID> <time>`. If another session holds it, report the deferral and stop without pushing. Recover an abandoned claim only after confirming that session ended and checking the remote branches for its effects. Release it by matching the exact line, also after a failure. Update the ledger only after the remote effect is verified.

## Pausing

To stop, `schedule_pause` the jobs and say so. Keep the ledger and open pull requests; a later resume continues from them without opening duplicates.
