# One delivery per intended effect

Run `python3 -I scripts/delivery.py` from this skill with JSON on stdin. The helper has no network access. It cannot identify a reviewer or grant authority. Verify the real human or saved rule first. Never include credentials or private source text.

```json
{
  "operation": {
    "kind": "task", "item": "launch:A1", "target": "ren:space-id",
    "version": "meeting-42:v1", "action": "create",
    "payload": {"title": "Send the revised deck", "status": "backlog"}
  }
}
```

- Use stable scoped values. For `task` or `assignment`, `item` is the persistent project and action ID, not the latest meeting. For `recap` use the canonical meeting occurrence. For `reminder` use the stable upcoming occurrence plus recipient and reminder purpose. The target includes service, account, project or exact channel, document or approved recipient set. Sort recipient sets. Do not use a delivery attempt time or title as an identity. Use the same target on retry.
- `version` identifies the reviewed snapshot. `payload` contains every exact reviewed field and link. For an `update` include `remoteId` and `base` (last reviewed revision) in the operation and the freshly read `current` revision at the top level. Keep assignment separate if the provider needs a second call. A changed owner, time, audience or payload requires new authorization.
- Compute the digest from the preview before seeking approval. After a verified decision use that stored digest as `approved`. For a standing rule only after rechecking eligibility, record the matching rule ID, revision and authorized digest before execution. Do not treat a generated digest as proof of permission. Use the digest for provider idempotency if supported.
- Read `deliveries/<key>.md` with this space's ID. Distinguish absence from read failure. Pass any prior receipt as `prior: {key, state, digest, remoteId}`. `reserve` allows a new claim with `memory_write` in `create` mode. `reclaim` requires an exact `memory_edit` of the previous record, preserving the prior remote ID. A successful claim stores `writing`, key, digest, target, decision reference, version, session and time. Stop on conflict; never act without a successful claim.
- `skip` means already confirmed. `review` or `conflict` means stop and show the difference. `reconcile` means inspect the prior session and provider first. A queued operation, timeout or interrupted write is never safe to retry blindly. If no remote effect is confirmed, set `failed-no-effect`; otherwise keep it `unknown` until resolved. Never create a second task for a confirmed action, even after rewording. Use an explicitly reviewed update on the same record instead.
- After read-back, change the claim to `confirmed` with the real ID, revision and safe link using `memory_edit`. Then update the action and occurrence indexes. A failed receipt save leaves a claim to reconcile. If the helper, identity, durable state or verification is unavailable, return drafts and manual next steps only.
