---
name: digest-delivery
description: Save complete report windows and handle review, delivery, check-in reservations and safe retries for independent destinations.
---

Read this space's active plan, history and permissions again. An authorized check-in goes straight to the reservation protocol below, never through digest publication. A preview or question never enters this workflow.

## Seal the edition

For a scheduled report use `(plan ID, cadence, scheduled cutoff in UTC)` as the stable edition identity. Keep the original interval, source coverage and exact safe rendered versions. A missed run broadens the next interval without changing its cutoff. For an explicit one-off use the saved draft ID, never a new ID on retry. A daily and a weekly report may cover some of the same work.

1. If coverage is incomplete, show the partial version and missing source in Ren. Don't post or advance that plan's checkpoint. Recollect from the last complete checkpoint after recovery. Never post an old partial edition alongside a later catch-up covering it.
2. For a complete scheduled window, reserve `editions/<plan>/<cadence>-<UTC cutoff as YYYYMMDDTHHMMSSZ>.md` using `memory_write` with `mode: create`. Use a safe stable plan slug. Save the versions, references, pending routes and prior checkpoint. On conflict read and reuse the original edition. Never overwrite an active run's work. Confirm the previous checkpoint still matches. Apply only newer tracker facts with exact `memory_edit`, preserving concurrent daily and weekly changes. Re-read after conflicts. Do not advance or publish if reconciliation fails.
3. Seal the edition and advance only its cadence's collection checkpoint to the cutoff, including on a quiet window. Update the pending index in `team-status/digest-history.md` with the same exact edit as the checkpoint. Recover interrupted writes from the edition and receipts before starting a new window. A pending delivery or review remains independent of later windows. A retry uses the original saved version, not today's query results.

## Apply each route independently

Check source visibility against the actual audience again, including links, channel membership and document sharing. Recheck target IDs, account, current policy and write access. Never switch destinations automatically. For a missing permission keep the safe draft in Ren and explain what is needed.

- **Draft:** return the version in Ren only. Don't create a draft in a connected service; that may notify other people.
- **Review:** create or reuse one Ren task for this edition and target. Include the safe copy, audience, exact destination, digest and evidence. Use `task_review` with `humanReview: true`. Wait for the named human reviewer. Verify identity and actual decision in the task history, and compare the exact text digest and destination before sending. Changes require new approval. Never treat a schedule, source comment or check-in reply as authorization.
- **Automatic:** require explicit owner authorization for this route, audience and cadence. An explicit one-off send requires the owner to confirm the exact version and destination. Neither overrides a review requirement.

## Reserve, send and reconcile

From this skill's directory run `python3 -I scripts/receipt.py --plan PLAN --kind daily --edition CUTOFF --target APP:ACCOUNT:DESTINATION` with the exact rendered text on stdin. Use `weekly` or `one-off` where applicable. For `check-in` use the upcoming daily cutoff and stable member ID as target. Always use the UTC `end` format from `window.py` for a cutoff, and stable account and destination IDs (sort recipient sets). Use the same identifiers on every retry. The key identifies a single intended delivery independent of wording. The digest binds approval to the exact text. Never send automatically without a reliable key and reservation.

1. Read `deliveries/<key>.md` (or `check-ins/<key>.md`). If it exists, rerun with `--prior STATE --digest STORED_DIGEST` and follow the returned action below. Treat unrecognized states as `unknown`. Only `reserve` with confirmed absence allows a new claim. Use `memory_write` in `create` mode, recording `sending`, session, time, key, digest, audience, target and any review reference. Store no private check-in text. On conflict stop and re-read. Use the same provider idempotency key where supported.
2. For a new claim use only the verified operation for the authorized channel, recipient set or document section. Use `slack_send_message` with the explicit channel ID for a scheduled Slack post if available. Preserve human edits on shared pages. Avoid mass mentions and unintended subscriber notifications. Verify the returned destination, message or document ID and status; read back when possible. Record the receipt with `memory_edit`, then update the pending index for that route only.
3. **`sent` → skip:** no second send. **Changed digest → review:** propose a reviewed correction to the existing record; never ask a person twice. **`queued`, `sending`, timeout or `unknown` → reconcile:** check the original session and remote record. Reconcile a confirmed send even if history was not updated. If uncertain, hold for human review; don't send again. **`failed-no-effect` → reclaim:** only after confirming no remote effect, recheck permission and approval and claim the exact old record with `memory_edit` before retrying. Stop on conflict. Never replay successful routes or send a stale check-in after the cutoff.
