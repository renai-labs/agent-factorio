---
name: task-publishing
description: Apply only authorized tasks, assignments, recaps and reminders, verifying outcomes and reconciling retries independently.
---

Read the current rule, safe snapshot, proposed changes and delivery history. Check membership, destination IDs, audience, notifications and live tool capabilities before each operation. Recheck the task match and current revision. If evidence, authority or safe read-back is missing, keep the item in Ren for review. Never switch accounts or destinations to bypass a gap.

## Permission for this output

- **Draft:** return the text in the authorized Ren conversation. Don't create even a draft page or placeholder in another app. For review-first automation keep a pending review in Ren. If requested, use a single approved internal review task per meeting version, with `task_review` and `humanReview: true`; no external links that would broadcast a review request. Never treat that task as a meeting commitment.
- **Review:** show exact content, proposed changes and destinations. Verify the configured human's explicit selection in chat or the actual review decision and history. Bind it to the specific version and payload using `receipts.md`. Never self-approve. Apply edits and re-preview changed items. Approving tasks does not approve sending a recap, assigning people or contacting them.
- **Automatic:** require a previously confirmed rule for this source, scope, action, audience and target. Only new, clear, first-version commitments with verified ownership, resolved or absent deadlines and a complete backlog check qualify for automatic creation. Without assignment permission keep them unassigned. Existing-task edits, changed transcripts, uncertain matches and disputed decisions need review. A recap or reminder needs its own independent rule and safe final content. A reminder can only be sent through `follow-up-tracking`.

## Write and verify

Follow `receipts.md` for each task, assignment, recap destination and reminder. Reserve before the write. Verify the returned object, target and actual state, and record the receipt immediately. A retry only handles unresolved operations. Never trigger task execution.

- **Ren Tasks:** create via `task_create` in the selected `spaceId` with an action title, outcome, approved evidence pointer and initial `status: backlog` unless otherwise approved. Use confirmed owner ID and `dueAt` only when authorized and supported. Avoid setting agent, labels or priority by default. Ren can automatically link a task to the originating Slack thread and notify it. When inappropriate, keep the preview in the authorized conversation and require an approved Ren chat for creation. For `task_update`, check `canUpdate`, `updatedAt` and the exact reviewed fields. Assignment changes use a separate `task_assign` with `start: none`. Never archive, start, close or move existing work. Return the actual identifier and `/tasks/<id>` link.
- **External tracker:** use the selected app’s supported create/update operation and confirmed project, type and initial state. Preserve original human edits. Do not add assignees, subscribe people or change visibility without permission. Don't assume an email address is a tracker ID. For missing capability return a copyable action list.
- **Recap:** use the final audience-specific copy from `transcript-analysis`. Include only verified task links and accurate pending states. Recheck any review after inserting links. Use explicit Slack channel IDs for approved scheduled posts, never implicit broadcast. For an existing thread reply only in that thread. Use exact approved recipients for email and only authorized sections for documents. Distinguish draft, queued and delivered. Do not send an additional recap for a retry or correction.

Report each outcome in Ren with links, proposed versus actual owners and deadlines, pending approvals, conflicts and gaps. Do not let one successful route conceal a failed one.
