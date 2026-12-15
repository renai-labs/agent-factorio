# One intake workflow

Verify the current space, source IDs, reader permissions and audience. Keep intake manual until the owner has reviewed a real example and approved the rules. Use only one intake mode per scope.

## GitHub: native channel only

1. Use `channel_install_list`, `repository_list`, `channel_place_list` and `channel_mapping_list` to find the selected repository. Use its native installation for `gh` and `git`. Never request a GitHub registry app, webhook or second credential. If the repository is unlinked, use `channel_install_request_connect` with `provider: github`, the installed `agentId` and `triggers: []`. Never take over a mapping from another agent or space.
2. Check `channel_provider_list` for `issue_opened`. If unavailable, the mapping is occupied, or labels arrive later, offer the scheduled check only with existing authorized repository access. Otherwise stay manual. A PR trigger is not an issue trigger.
3. After approval, reread the compatible mapping. Use `channel_mapping_create` with the same `installId`, `place`, `spaceId`, `agentId`, `fallback` and existing `fallbackUserId` if present. Preserve all unrelated triggers and prompts. Add only `issue_opened` with the prompt “Verify this repository and triage eligible new issues using the saved bug intake rules.” Verify the result and save the mapping ID and activation time. Never broaden fallback access for unknown senders. To pause, remove only this owned trigger.
4. Verify the channel event against the saved mapping. Match `repositoryId`, `number` and `issueId` by reading the issue with `gh` in the approved repository. Check labels, author, creation time and prior handoffs before testing. Skip bots, PRs, edits, reopens, out-of-scope reports and retries. Keep results in Ren unless a tracker update was separately authorized.

## Other providers

1. Check `channel_provider_list` for an exact new-issue event. Do not treat a Slack mention as an inbox subscription. For selected apps inspect `space_profiles`, `app_list`, `app_get` and actual tools. For missing access use `app_registry_list` and `app_request_connect` in the owner's chat. If no suitable native trigger exists, inspect the selected app's installed presets.
2. Check `webhook_list` for an existing binding. Do not repoint a hook used by another agent. Even in Debug the space can receive full payloads before filtering. If this audience cannot receive the entire feed, use a narrower scheduled read instead. With permission use `webhook_create` with this `spaceId`, installed `agentId` and `source: {_tag: "preset", appId: APP_ID, preset: PRESET_KEY}`. Keep it listening during setup. Only the Ren webhook endpoint receives events. The application under test stays private on loopback.
3. Check for an existing provider subscription before registering one through an authorized integration API. Otherwise have the owner complete the provider's webhook settings using Ren's setup card or settings. Keep URLs and signing secrets out of chat, scripts and memory. Do not automate sign-in or open a separate hosted browser. Verify a fresh authenticated creation with `webhook_test` and confirm its identity via the provider. A ping is not enough. After preview approval, save the hook ID and cutoff, activate with `webhook_update` and read back the mode. Leave failed tests inactive.

| Preset | Scope and runtime verification |
| --- | --- |
| Linear `issue-created` | Select Issues for the intended team and save the provider signing secret in Ren. Check the signed `webhookTimestamp` in milliseconds against Ren's `receivedAt`, not chat start time. Skip if more than 60 seconds apart. Match organization, team, project and issue ID. |
| Atlassian `jira-issue-created` | One Jira Cloud site per secure admin webhook. Restrict by project and issue type with JQL. Resolve the issue by ID in the bound site and verify project ID and type. |

At runtime check trusted Ren origin, `webhook_request_get` and `webhook_get`: require verified request, current chat, live approved hook, space, agent and correct provider after activation. Re-read the record in the bound account. Ignore earlier issues, test deliveries, self-generated reports, ineligible types, edits and replays. Filter before any expensive reproduction. The presets report creation only. If eligibility depends on a later label or escalation, use the scheduled route instead.

## One optional fallback job

Use `check-bug-inbox` only where polling was selected. Verify the installed ID, owner, space and agent with `schedule_list` and `schedule_get`. Configure `when: {cron, timeZone}` via `schedule_update` while paused. After approval, `schedule_resume` once for all selected fallback sources and verify `nextRunAt`. For each run require a matching `schedule_run_list` entry with `trigger: timed`, current session ID and `scheduledAt` after activation. A manual test is private and read-only.

- Read the selected bug queue, filtered GitHub/GitLab issues, Zendesk or Intercom escalations, or approved Slack channel and threads using available read operations. Never depend on scheduled public Slack search. For a connected error project, prefer stable grouped error IDs to per-occurrence reports. If a source lacks the necessary reads, offer a pasted report instead.
- Page in stable timestamp and ID order from the last completed cursor to `scheduledAt`, exclusive. Use change time for later eligibility and verify the transition. Ignore bot comments and the agent's own labels. Use the source account, project, record ID and last substantive human revision to detect repeats. Check existing handoffs before processing overlapping sources. Limit each run to the approved number of reports; preserve progress through the last fully handled item, not the end of a truncated page.
- After a verified report or confirmed skip, update only that route's cursor using exact `memory_edit`. Keep failures retryable without retrying confirmed writes. Do not call missing access an empty inbox. To pause, disable the rule first, then pause the schedule if unused or put the owned hook back in Debug. Remove the provider subscription with authorization to stop delivery entirely.
