# Release history

No editions yet. Keep one index section per product. Use `memory_edit` on only that section and re-read on conflicts. Save:

- Per repository: initial baseline, last complete source check and last confirmed shipped revision (these can differ).
- Current private unreleased draft reference, pinned heads and pending changes.
- Completed release IDs, component ranges and evidence links; last complete weekly window separately.
- Pending edition references and outstanding delivery keys. Keep the index short; archive old sections by product and year.

Under `releases/<product>/` keep `unreleased.md` and one file per stable edition ID (use a safe slug or hash, never a payload path). Include the exact drafts by route, private evidence, revision map, review task and receipt references. `deliveries/<key>.md` holds each route's durable send record. A generated draft is not a publication receipt.
