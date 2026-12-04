---
title: Send PostHog error alerts to the fixer
agent: fixer
---
Connect PostHog to the fixer through the PostHog app. You make the webhook destination in PostHog yourself; the owner only pastes one signing secret.

1. List the PostHog projects you can read, and ask the owner which one to watch. Switch to it, and save the project's name and ID in space memory, in `memory.md`.
2. Ask the owner what sends an error to the fixer. Offer these events, and let them pick one or more:
   - A new issue: `$error_tracking_issue_created`
   - A reopened issue: `$error_tracking_issue_reopened`
   - A spike in an issue: `$error_tracking_issue_spiking`
3. Read the URL of this space's `posthog-errors` webhook.
4. List the project's destinations. If one already sends to that URL, update it instead of making a second one.
5. Read PostHog's built-in HTTP Webhook template (`template-webhook`) for the names of its inputs. Then make a destination from it with `cdp-functions-create`:
   - Type: `internal_destination`.
   - Name: `Ren Bug Fixer - error alerts`.
   - Inputs: the webhook URL, method `POST`, and signing format HMAC-SHA256 (`hmac_sha256`). Leave the signing secret empty.
   - Filters: the events from step 2.
   - Enabled: false.
6. Make a link to the new destination in PostHog. Tell the owner to finish it in two steps, and never to paste the secret in this chat:
   1. In Ren, open the `posthog-errors` webhook of this space (Automations → Webhooks), make a signing secret, and copy it.
   2. Open the destination in PostHog, paste the secret into **Signing secret**, turn on **Enabled**, and save.
7. When they say it is done, ask them to send a test from the destination in PostHog. Find the request on the webhook, and check it with the webhook test. When the signature passes, turn the webhook live.

If PostHog refuses to make the destination, for example because the connection cannot write destinations, give the owner the same settings to enter themselves: **Data pipelines → Destinations → New destination → HTTP Webhook**, with the URL, `POST`, HMAC-SHA256, the events and the signing secret from Ren.

If the owner wants a daily sweep too, turn on the `daily-sweep` schedule.

Tell the owner, in one sentence, what reaches the fixer now. Mark this task done.
