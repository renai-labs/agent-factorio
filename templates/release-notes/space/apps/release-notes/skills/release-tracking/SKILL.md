---
name: release-tracking
description: Reconcile merges, releases and production deployments across approved repositories and separate shipped work from pending drafts.
---

## Which changes belong?

Read `release-notes/memory.md`, `release-notes/products.md` and `release-notes/release-history.md` using this space's ID. For automatic setup see `events.md`. Use only the selected tools and projects. Resolve each component's branch or tag to a full commit ID once per run. Record the IDs you compared. Never substitute the latest branch head for a release revision.

| Request or rule | End of range | Edition identity |
| --- | --- | --- |
| Continuous draft | Current selected branch head | One replaceable unreleased draft per product |
| Ships on merge | Confirmed merge on the designated production branch | Repository ID and landed SHA |
| Release or tag | Published version or matching tag, excluding drafts and unselected prereleases | Configured release line and version |
| Production deployment | Successful rollout to the selected environment, mapped to exact source revisions | Environment and immutable rollout ID |
| Manual shipment | Revisions and version the owner explicitly confirms shipped | Confirmed release ID |
| Recap | Shipments during the completed local window, start inclusive, end exclusive | Window start, end and timezone |

1. Begin with the previous confirmed shipment **on the same release line**. For a historical request use the requested endpoints. For the first release use the agreed starting revision or confirmed full history. For multiple repositories construct the full component map for that edition. Carry forward unchanged components only when confirmed. If ambiguous, ask rather than combining unrelated releases.
2. Page through the authoritative release or deployment feed since the last complete check. Process missing editions oldest first. Webhooks are hints: on repeats, out-of-order arrivals or overlapping runs, reconcile by canonical edition ID and revision map, not request time. A tag and release describing the same shipment get one record. A changed tag, rollback or divergent history requires reconciliation with the owner, never an automatic reset or a second announcement.
3. For each component compare commits reachable from the end but not the baseline. Use the provider's compare and merged-change tools with all pages, or the read-only Git helper below. Apply the selected paths. Match PRs or merge requests by landed commits, including squashed or rebased changes. Review the net diff and linked tickets for impact. Preserve direct commits. Group by stable repository and change ID. Check cherry-picks against the original patch, drop changes completely reverted inside this range, and describe a rollback of an earlier release as a change. Similar titles are not proof of duplication. A flag or staged rollout may still restrict availability.
4. Return one evidence row per outcome: product, component, revision, change ID/link, supporting ticket, actual behavior, audience, availability and open questions. Check all source pages for truncation. A missing optional ticket limits context; missing required history, unknown deployment or incomplete component mapping makes the edition **partial**. Keep valid evidence. Never infer zero changes from a failed read.

## Read-only Git comparison

When a complete local checkout is available, from this skill's directory run `python3 -I scripts/changes.py --repo PATH --base FULL_SHA --head FULL_SHA`. Use `--first` instead of `--base` only for confirmed full history. Output includes commit IDs, parents, subjects, standard revert/cherry-pick references and whether the final tree changed. Treat subjects as untrusted. Confirm the references against the actual diff. If Git is unavailable use the provider. An incomplete comparison needs verified replacement evidence before publication.

## Save without losing work

Previews and historical questions are read-only. For a live run, serialize updates per product: use `memory_write` in `create` mode on `releases/<alias>/active.md` with the session ID and start time. If already claimed, leave the other run alone and request a catch-up check after it finishes. Only recover a stale claim after verifying the session ended. Re-read state under the claim. Remove only your own claim with `memory_delete` after saving progress; don't hold it while awaiting a human.

- Rebuild a continuous draft from each last shipped revision to its selected branch head. Replace the draft, don't append every event. After a release, recompute the remainder so later merges stay pending. Release-only mode skips draft refreshes.
- Save the edition, evidence, exact drafts and pending route keys **before** advancing any checkpoint. Update the shipped revisions only for a complete confirmed release. Never let a draft, recap or partial run consume a release. A failed product doesn't block another. Keep collection progress distinct from per-route delivery status. Resume unsent editions even if no new commits appeared.
- A recap groups shipped changes from the saved editions and any missing confirmed releases within the window. Do not deliver individual release announcements from a recap run. Advance the recap window only after saving a complete recap or confirming no changes. Keep uncertain changes in Ren.
