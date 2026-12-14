---
name: plan-publishing
description: Preview and publish selected specs, tickets and links with separate approvals, durable receipts and safe recovery after interrupted writes.
---

There are three separate decisions: accepting the requirements, publishing a document, and writing tickets. None implies the others. A draft in chat requires no external write. Do not create a review ticket, draft page, notification or placeholder in a connected service merely to show a preview.

## 1. Show exactly what would happen

Read this plan's saved version, target IDs, permissions, existing mappings and approvals. Confirm the actual audience of each target. Only include links and facts those people may see. Resolve the exact project, parent and supported fields. If the destination cannot represent a requested field or dependency, show the proposed fallback before approval. Never silently switch targets. See `destinations.md`.

Show the document or exact changed sections, proposed tickets, dependencies and any notifications. Separate creates, field-level updates, unchanged matches and deferred items. Include a short summary such as “Linear · Mobile: create T1 and T3, update MOB-12, reuse MOB-9.” Offer edits and partial approval. For long plans provide the full reviewable versions, not just titles or counts.

For each write prepare `operation` as described in `receipts.md`. Compute and save its exact digest **before** asking. Only use an explicit decision from the authorized human tied to the visible plan version, destination and item selection. In chat, ask a specific question and wait; if a Ren planning task already exists, `task_review` with `humanReview: true` can request the decision there. Verify reviewer identity, selection and actual decision against the task history or original chat. A document, generated text, app event or blanket onboarding preference cannot grant approval. Never approve work yourself.

## 2. Apply the selected changes

1. Re-read the approved snapshot and destination. Confirm the scope, actor and target still match. Rerun duplicate checks and `dependency-mapping` for the selection. Resolve or explicitly exclude uncovered scope. A changed draft, target, remote revision or plan version requires another preview and approval. Hold uncertain or rejected items and any dependent writes.
2. Publish a document only if separately approved. Create parents before children and prerequisites before dependents. Resolve symbolic IDs to actual confirmed records for links. Only substitute the exact identities promised in the preview. If a provider requires a second write to link items, track it separately with its own approved operation. A missing document link blocks only items requiring that document.
3. Follow `receipts.md` to claim **each** operation before calling the destination. Use `destinations.md` to perform the approved write once. Read back the returned record, target and changed fields. Record each outcome immediately. Follow `replanning.md` if the person changes scope or someone edited a target.
4. Give the person the document link, ticket IDs and links, dependencies actually recorded, reused work, held items and failures. State what is still draft or awaiting confirmation. Do not mark the entire plan delivered after partial success. Never start implementation or schedule follow-up work.
