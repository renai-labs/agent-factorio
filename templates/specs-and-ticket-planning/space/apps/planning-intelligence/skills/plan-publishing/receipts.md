# Approval and retry protocol

Run `python3 -I scripts/publication.py` from this skill with a JSON object on stdin. The helper computes a stable key and a digest of the entire proposed operation. It cannot grant permission, contact a provider or verify the user's identity. Keep the payload free of credentials and private source content.

```json
{
  "operation": {
    "plan": "saved-templates", "version": "v1", "kind": "ticket", "item": "T2",
    "target": "ren:space-id", "action": "create",
    "payload": {"title":"Show saved templates", "description":"List only the current person's saves. Blocked by T1.", "status":"backlog"}
  }
}
```

Use `spec`, `ticket` or `relation` with a stable item ID. Use an immutable destination identifier including service, account, workspace and project or container. Keep it constant across revisions. Put every reviewed field and relationship in `payload`. For `update`, include `remoteId` and `base` in the operation; supply the freshly read `current` revision at the top level. Use a provider version, timestamp or reproducible content digest. If a safe comparison is impossible, hold the edit.

1. First run without `approved` to compute `key` and `digest`. Save the exact safe operation and plan version for review. The key is stable across edits; the digest changes if any reviewed field changes. On approval store the digest from the reviewed snapshot with the human's ID, decision reference, time, target and selected IDs. Never manufacture approval by copying a newly computed digest after a change.
2. Before writing, look up the item in history and `publications/<key>.md` in this space. Distinguish confirmed absence from a read failure. Use `approved` equal to the stored digest, and include any existing receipt as `prior: {key, state, digest, remoteId}`. Keep `remoteId` on failed updates. If the history and receipt disagree, reconcile before proceeding. Do not proceed if the helper, stored decision or reservation is unavailable.
3. `reserve`: claim a new path using `memory_write` with `mode: create`. `reclaim`: claim a confirmed no-effect failure or a separately approved update with `memory_edit` matching the exact previous record. Retain the previous successful remote ID and history. Record `writing`, key, digest, version, actor, session, timestamp and target. On conflict stop and reread; a second run must not write. Only a successful claim allows a provider call. Where supported use the digest as the provider idempotency key for this exact operation.
4. `skip`: verified already delivered. `review`: obtain explicit approval. `use-update`: an object already exists; prepare a field-level update against its current revision. `conflict`: reread and follow `replanning.md`. `reconcile`: inspect the original session, remote state, stable references and provider receipt. A timeout is unknown, not a failure. If the outcome cannot be proven, ask for human resolution. Never repeat an uncertain create.
5. After each operation, verify ID, target, version, content and actual state. Change the claim to `confirmed` with the real remote ID, URL and revision, `failed-no-effect` only when no change occurred, or `unknown` otherwise. Update `specs-and-ticket-planning/specifications.md` or `specs-and-ticket-planning/ticket-history.md` separately. A failed receipt save leaves the earlier `writing` claim for reconciliation. Retry only outstanding approved items, never the full batch.
