---
name: release-publishing
description: Deliver a saved edition under each destination's own policy, verify the result and recover interrupted sends without duplicate announcements.
---

Read this space's settings, the stored edition and the pending delivery keys in `release-notes/release-history.md`. Only deliver a complete, confirmed shipment or completed recap with a matching enabled route. Re-read its policy before every write. A preview, a private draft or an unverified release cannot be published.

## One route at a time

1. Resolve the exact product, release line and stable edition ID, format, locale and account/target IDs. Use the same IDs on retries. Check the destination's live capabilities and permissions. Do not assume an installed app can write. If a target changed, the content can't be verified, or access is missing, keep the copy in Ren and explain the gap. Never substitute a different account, page or channel.
2. From this skill's directory, pass the exact rendered text on stdin to `python3 -I scripts/receipt.py --product PRODUCT --edition TYPE:LINE:ID --format AUDIENCE:LOCALE --target APP:ACCOUNT:DESTINATION`. Use stable IDs, not display names. Save the returned key and digest with the edition. Use the same identity for every delivery of the same release. For combined releases use one product edition ID across components. Changing the prose changes the digest, not the key.
3. For **draft** keep the copy in Ren. For **review** create or reuse a native Ren task for this edition and route. Attach the proposed text, digest, destination, audience and evidence. Use `task_review` with `humanReview: true` and a short safe reason. Wait for the designated person's approval. Check the actual reviewer identity, task history, exact approved text, edition and destination. Any change invalidates approval. Never approve your own work. For **automatic**, require the owner's explicit standing choice for this route and trigger. A one-off send requires the owner's explicit instruction naming the exact draft and destination.
4. Before sending, read `deliveries/<key>.md`. For a new key reserve it with `memory_write` in `create` mode. Store state `sending`, session, timestamp, digest, source edition, target and review reference. A conflict means another run owns it: re-read, don't send. For an existing key follow recovery below. Never send if the reservation failed.
5. Use the selected app's supported operation. Update an existing version's notes in place, preserving human edits. For a docs change request, report the request link as **proposed**, not live. For a repository changelog provide a patch in Ren. For a linked Slack destination use the confirmed channel ID with `slack_send_message`; for a reply to the requesting Slack thread omit `channel_id`. Never broadcast to other audiences. A connector action that emails subscribers is an external send.
6. Verify the provider's returned target, record ID, URL or message ID and actual state, reading back when available. Distinguish queued, draft, proposed, delivered and published. Store the receipt with `memory_edit` and update the edition's pending list. Report results separately. A successful destination stays successful when another fails.

## Recovery

- Same key, confirmed receipt: skip. Changed text: show a correction for review; update the exact existing record only if authorized. Never create another announcement automatically.
- Sending, queued, timeout or ambiguous response: check for an active run, then look up the provider record by stable identity or receipt. Reconcile a confirmed send even if updating the index previously failed. If uncertain, request human review instead of retrying blindly.
- Confirmed failure with no remote effect: retry only that route after rechecking policy. Claim the prior failed record with an exact `memory_edit` from its previous contents to the new sending record; stop on conflict. Pass the stable key as provider idempotency key where supported. Never store tokens or full webhook URLs in receipts.
