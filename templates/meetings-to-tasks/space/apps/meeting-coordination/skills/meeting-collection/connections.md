# Use the person's existing connections

For GitHub Issues use only the native GitHub channel. Check `channel_install_list`, `channel_mapping_list` and `repository_list`. Use authorized `gh` operations on the confirmed repository. If necessary request `channel_install_request_connect` with `provider: github`, the installed agent ID and no triggers for an unlinked repository. Preserve existing mappings. Never request a GitHub registry app or separate webhook.

For other apps inspect `space_profiles` and `app_list`. Resolve requested apps with `app_registry_list` and `app_get`. Verify account and actual tools in this space. When missing, call `app_request_connect` for just the selected app, wait for confirmation and try the relevant read again. Never ask for credentials in chat. Unsupported actions stay manual. A provider's public API may support operations its connected MCP does not.

| Source | What to check |
| --- | --- |
| Granola | Match the event's note ID to a readable meeting. Read the transcript if available, paging when needed. A generated note indicates a summary, not necessarily transcript access. |
| Fireflies | Use the V2 meeting ID as transcript ID. Fetch the selected transcript and its speaker turns. Separate an edited transcript from a delivery retry. |
| Fathom | Resolve the recording ID, check ownership and actual end time, then read the recording's transcript. Treat generated action items as suggestions to verify. |
| Zoom | Use the meeting occurrence UUID and authorized recording transcript, or label a meeting summary as partial evidence. A recurring meeting number is not unique. |
| Google Meet | Resolve a conference record and completed transcript, list all entries in order and map speakers to actual participants. A calendar invite alone is insufficient. |
| Read AI | Use the report/session ID. Distinguish transcript access from access only to generated actions or a report. |
| Calendar | Use the selected calendar only for meeting context, occurrence identity, timezone and the next confirmed instance. Check canceled or moved exceptions. |

For a requested Slack destination, check actual read and send tools and channel membership. If a native channel needs linking, confirm the effect on routing. Only for an approved unlinked place use `channel_install_request_connect` with the installed agent ID and `triggers: []`. Never overwrite someone else's mapping. Linking is not permission to send. For other destinations verify exact target, search, write, read-back and notification behavior; don't test by posting.
