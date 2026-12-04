---
title: Send PostHog error alerts to the fixer
agent: fixer
---
Ask the owner which PostHog project to watch. List the projects you can read with PostHog, and let them pick one. Save the project's name and ID in space memory, in `memory.md`.

Then help them send the project's error alerts to the fixer:

1. Find the `posthog-errors` webhook of this space, and read its URL.
2. Make a random secret of 32 characters. Set it as the webhook's signing secret.
3. Tell the owner to open **Error tracking → Alerts** in PostHog, add an alert for new issues, and add a webhook destination with the URL. Tell them to add a header `x-ren-secret` with the secret.
4. When they say it is done, turn the webhook live.

If the owner wants a daily sweep too, turn on the `daily-sweep` schedule.

Tell the owner, in one sentence, what reaches the fixer now. Mark this task done.
