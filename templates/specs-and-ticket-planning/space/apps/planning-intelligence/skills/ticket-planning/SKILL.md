---
name: ticket-planning
description: Break an accepted spec or a small request into independently testable tickets and reuse matching work from the backlog.
---

Start from an accepted spec revision, an existing PRD the person identifies as approved, or the short brief for a tickets-only request. Keep the selected project's ticket format. Read the duplicate findings from `product-research` and the previous mapping in `specs-and-ticket-planning/ticket-history.md`.

Prefer the smallest end-to-end change that demonstrates one outcome. Keep validation and tests with that change. Split shared prerequisites, incompatible migrations, separately releasable changes or distinct owners only when useful. Don't generate one ticket per file, an empty umbrella or a generic QA task by default. A small request can be one ticket.

## Draft each item

- Stable local ID (T1, T2, …), action (**create**, **update**, **reuse** or **defer**), exact destination and existing ID when relevant. IDs survive edits and reordering. Never silently create a replacement for missing or inaccessible work.
- A verb-led title, who needs the change, why, expected behavior, boundaries and requirement IDs. State relevant verified technical context and safe links to the spec, source, code or design. Keep enough context for someone who has never seen the planning conversation.
- Concrete acceptance checks covering success and relevant failure or recovery, plus a way to verify them. Give suggested priority with rationale when useful. Only include labels, owners, dates, story points or milestones as write fields if confirmed by the person and valid for the selected project.
- List actual prerequisite IDs and why each blocks progress. Separate parent grouping and related issues from blocking relationships. For updates show the exact proposed field changes. For reuse explain what is already covered. For deferred items name the decision or missing dependency.

Example: **T2 · Show saved templates in the catalog** (R2, depends on T1's saved-items read). A signed-in user can filter the catalog to their own saved items. Verify the empty list, removal of the last item and retry after a failed load. Excludes shared collections. If a matching filter already exists, verify it and propose only the missing behavior.

Run `dependency-mapping` before presenting a review. Show counts, a compact table of ID, action, title, requirement and blockers, and the actual ticket bodies or a reviewable draft containing them. Include skipped duplicates and unresolved items separately. Invite edits or a specific subset, for example “Create T1 and T3, keep T2 as a draft.” Recheck dependencies after every selection. Never create a prerequisite by implication.
