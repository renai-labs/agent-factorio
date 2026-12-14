# Enable collection only for the chosen meetings

Choose one intake route per source and scope. Manual use skips this page. Always check the provider's actual plan, permissions and meeting filters. Ren records webhook bodies even in Debug. Never register a feed whose delivered payloads would expose unapproved data in this space. Filtering later cannot undo collection. Prefer the narrowest authorized scope; otherwise offer scoped reads or pasted notes.

## Choose and test

1. Check `channel_provider_list` for a native meeting-ready event. Reuse a matching authorized mapping if available. Never treat a generic message, calendar start or meeting end as transcript readiness. Never reassign a place to another space or agent.
2. Otherwise inspect the selected registry app's presets and reachable profile. Check `webhook_list` first: one preset per app per space. Reuse only a verified match for this agent and account. If already live or shared, don't interrupt or change it for setup. For a missing hook call `webhook_create` with `spaceId`, the actual coordinator's `agentId` and `source: {_tag: "preset", appId: APP_ID, preset: PRESET_KEY}`. It starts `listening` (Debug). Keep the webhook URL and secret private.
3. Configure the provider through its authorized MCP or API when possible. Match subscriptions by destination, account, scope and event first; after a timeout check again before retrying. Never replace an existing secret just to inspect it. If dashboard setup is needed, use Browser (`ren-browser`), load `browser-use` and use `manage_browsers` and `browser_repl`. Confirm the official site, account and event. Pause for sign-in, consent and sensitive fields in the live browser. Keep the form available for the owner, then close the browser per its skill.
4. In code mode return only `{webhookSetup: {id: hook.id, spaceId: hook.spaceId}}` from `webhook_create` or `webhook_get` for the inline setup card where available. Keep app connection calls separate. Use the card or the webhook settings page to transfer private fields: the owner copies the Ren URL and any Ren-generated secret, or saves the provider's signing secret directly. Never paste protected values into messages, browser scripts, screenshots, logs or memory. Never request secret disclosure to the agent.
5. Confirm a fresh authenticated request received after the last signing or configuration change with `webhook_test`. Require `passed`, the right event and occurrence ID, and a successful scoped source read. A ping or dummy test alone doesn't prove access. Keep untested rules inactive. Save only IDs, scope and status. Never replay setup data as new work.

## Supported preset examples

| App / preset | Sending side |
| --- | --- |
| `granola` / `note-generated` | Subscribe to `note.generated` only, preferably filtered by approved folders. The owner saves Granola's signing secret. Check transcript access separately. |
| `fireflies` / `meeting-transcribed` | Select `meeting.transcribed` on Webhooks V2, set Ren's signing secret, and enable resends only for requested corrections. Check whether the sender receives workspace-wide events. |
| `fathom` / `meeting-content-ready` | Select the approved recording scope and minimum required content, such as action items only. Save Fathom's signing secret. Confirm that even the metadata and action items can be received in this space. |

## Optional schedules and activation

For unavailable or incompatible events, offer `check-meeting-notes` only if the owner explicitly chooses it and listing and reading the scoped notes both work. Do not substitute unsigned webhooks. For reminders use the separate `meeting-follow-ups` job. With `schedule_list` confirm the installed ID, slug, assigned agent and space. Keep both paused while configuring `schedule_update` with `when: {cron, timeZone}`. Confirm the local cadence, lookback, limits and any missed-run policy.

After a real preview and explicit confirmation, record activation and verified bindings. Enable only selected and tested routes using the native mapping, `webhook_update` with `mode: live` or `schedule_resume`. Read back the actual mode or next run. Exclude meetings before activation, including late deliveries. Keep unresolved routes manual. To pause, disable the rule first, pause its owned jobs and set dedicated hooks to `listening`. To stop receiving data, separately confirm removal of the provider subscription and verify it; Debug still receives requests.
