---
title: Send PostHog error alerts to the fixer
agent: fixer
---
Connect PostHog to the fixer through the PostHog app. You set up both ends yourself; the owner only picks what to watch.

1. List the PostHog projects you can read, and ask the owner which one to watch. Switch to it, and save the project's name and ID in space memory, in `bug-fixer/memory.md`.
2. Ask the owner what sends an error to the fixer. Offer these events, and let them pick one or more:
   - A new issue: `$error_tracking_issue_created`
   - A reopened issue: `$error_tracking_issue_reopened`
   - A spike in an issue: `$error_tracking_issue_spiking`
3. Read the URL of this space's `posthog-errors` webhook.
4. Set its signing secret with `webhook_setSigningSecret`, without a value. Ren makes a secret and returns it once. Pass it only to PostHog in step 6: never write it in the chat, in memory or in a file.
5. List the project's destinations. If one already sends to the webhook URL, update it in step 6 instead of making a second one.
6. Read PostHog's built-in HTTP Webhook template (`template-webhook`) for the names of its inputs. Then make the destination with `cdp-functions-create`:
   - Type: `internal_destination`.
   - Name: `Ren Bug Fixer - error alerts`.
   - Inputs: the webhook URL, method `POST`, signing format HMAC-SHA256 (`hmac_sha256`), and the signing secret from step 4.
   - Filters: the events from step 2.
   - Enabled: true.
7. Send a test invocation of the destination. Find the request on the webhook, and check it with the webhook test. When the signature passes, turn the webhook live. When it fails, set a new secret (step 4), update the destination with it, and test again.

If PostHog refuses to make or update the destination, for example because the connection cannot write destinations, tell the owner to enter the settings themselves in **Data pipelines → Destinations → New destination → HTTP Webhook**: the URL, `POST`, HMAC-SHA256 and the events. For the secret, they open the `posthog-errors` webhook in Ren (Automations → Webhooks), make a new signing secret there, and paste it into **Signing secret**. Then go on with step 7.

If the owner wants a daily sweep too, turn on the `daily-sweep` schedule.

Tell the owner, in one sentence, what reaches the fixer now. Mark this task done.
