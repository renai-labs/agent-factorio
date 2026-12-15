---
name: feedback-to-tickets
description: Match feedback themes to existing work, prepare reviewed ticket changes and check whether complaints recur after a verified release.
---

## Match before proposing

Read this product's `themes.csv`, `linked-tickets.csv` and relevant evidence. Start with existing mappings. Search the authorized target for the workflow, obstacle, aliases, related links and previous decisions. Include open, completed and dismissed items; inspect the actual descriptions and statuses. For Ren use `task_list` with the exact `spaceId`, `includeDone: true`, targeted search and pagination, then `task_get` with `idOrSlug`. If a backlog read is incomplete, don't assume no match.

- **Same work:** reuse the existing ID and record the mapping. Propose adding only genuinely new evidence if useful. One ticket can cover several themes. Don't file per customer or per report.
- **Partial overlap:** show the missing behavior and a field-level update or separate follow-up. If matching is uncertain ask before creating. Never reopen dismissed or finished work on your own.
- **New problem:** propose one concise ticket with affected workflow, distinct reach and evidence window, observed impact, a safe example, known uncertainty and a verifiable acceptance or investigation step. A suggestion is not a confirmed solution. Offer a brief for Specs & Ticket Planning if discovery is needed.

## Publish only selected items

Show exact content, account, project and any notification effects. Obtain explicit human approval for each selected create or update. Recheck for duplicates and human edits. If anything changed, show the new diff and ask again. Use `insight-reporting/delivery.md` for each reservation and receipt. For Ren call `task_create` with the confirmed space, title, description and `status: backlog`. For `task_update` verify `canUpdate`, `updatedAt` and the affected fields. Do not assign, start, close or move work. A Ren task from a linked Slack thread may notify that audience; use an authorized Ren chat if needed. Use external tracker writes only when supported and confirmed. Read back actual IDs, status and links. Update `linked-tickets.csv` under the writer claim. Report reused and pending items separately.

## Check after a release

For `check-resolutions` and explicit questions, re-read the linked ticket and the verified release or rollout evidence for this product, cohort and environment. No release evidence means **delivery unconfirmed**. Record `released_at` only for the relevant fix. Compare equal-length periods before and after the rollout using the same sources, taxonomy and population. Exclude a partial rollout day or use exact timestamps. Check all linked fixes separately when release dates differ; the summary's `after_release` counts mentions since the latest linked release inside the requested window, not proof of resolution.

Show pre/post counts and exposure where available. Distinguish fewer reports, unchanged volume, a verified recurrence and insufficient evidence. Compare original observation dates, not import dates. Confirm new reports concern the same behavior on a version that includes the fix. Neither a closed ticket nor silence proves the issue disappeared. Update the theme status and propose a follow-up for review. Never silently reopen a ticket or contact a customer.
