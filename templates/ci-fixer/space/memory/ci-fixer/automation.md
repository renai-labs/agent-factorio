# Monitoring

Monitoring: manual. Schedule: paused. Mentions: not linked. Reports: this chat.

For the approved route keep the owner, space, agent, schedule ID, cron and time zone, activation cutoff, repositories and pull request scope, batch limit and where reports go. Keep the GitHub channel mapping ID, whether `workflow_failed` is on and when it was activated, and each provider failure hook's ID, preset, scope and activation time.

Ledger: one line per open failure as `repository | pull request or branch | head commit | provider | check | provider run or job ID | attempt | state | fixes tried | last update`. Remove a line once its check passes on a newer commit or the pull request closes. No logs, secrets or diffs here.

Writer: idle
