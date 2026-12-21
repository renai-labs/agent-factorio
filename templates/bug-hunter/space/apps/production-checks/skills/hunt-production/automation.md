# Activate one mode

Use the approving owner's current space and installed agent. Keep status paused during configuration. Use the minimum connections. A public URL and e2e suffice for continuous coverage.

## Find a production signal

For GitHub use channel_provider_list, channel_install_list, repository_list, channel_place_list and channel_mapping_list. Use the native GitHub channel only. If selected access is missing return the channel_install_request_connect result with provider github, the installed agent ID and triggers [] for inline setup. Verify read access to the chosen repository. Never change a mapping owned by another space or agent, including a PR tester.

Prefer deployment_succeeded when offered. Confirm the exact production environment and the successful deployment revision. Only use pull_request_merged when requested for a specific branch with a separate reliable live revision check. If merges precede deployment, use polling for the actual rollout. A stable production version endpoint or deployment record can also support polling without repository events. Verify the source once and store the initial marker as the starting baseline, without claiming it was tested.

## Apply after confirmation

- Continuous or release polling: locate the installed Check live journeys schedule by space, agent and owner via schedule_list and schedule_get. If absent in an existing space, only after approval use schedule_create with spaceId, agentId, target new-chat, the agreed when, name and a message to read bug-hunter/memory.md and follow hunt-production for verified timed runs. Creation starts active. Keep the memory rule paused during verification. Never adopt an unrelated name match. For an existing paused job set when with cron and timeZone via schedule_update. Default to hourly UTC. Save its ID and the approved mode, then schedule_resume only if paused and verify nextRunAt. Polling checks the marker first and stays quiet when it has not changed.
- Native release events: leave the schedule paused. Re-read the mapping. If compatible, use channel_mapping_create preserving installId, place, spaceId, agentId, fallback, existing fallbackUserId and all unrelated triggers and prompts. Add just the approved trigger with "Check the verified production revision using Bug Hunter's saved release rules." Never replace an existing trigger prompt owned by someone else. Verify and save the mapping ID and exact change. Confirm sender access without broadening fallback. If delivery is unavailable or mapping conflicts, offer polling.
- Manual: keep the schedule paused and no owned trigger enabled.

Save activation time and set active only after successful verification. Keep failed setup paused. On pause or change, first set status paused, then schedule_pause the owned job or remove only the unchanged trigger this installation added. Re-read to verify, preserve others' edits and report any unresolved state. Never silently activate a fallback or run both modes.
