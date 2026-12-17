---
name: product-research
description: Check selected designs, product decisions, feedback, code and backlog records for facts, conflicts, gaps and work that already exists.
---

Read the plan's scope and `specs-and-ticket-planning/product-context.md`. Use `connections.md` for access. Begin with direct links and the named project. Search only the sources relevant to this question. Do not require code access to plan a product change.

1. **Current product:** confirm the workflow and vocabulary from available materials. Record the revision, date and section or frame. For designs, inspect the requested frames, component variants and transitions. Note missing loading, empty, error, accessibility or mobile behavior only where relevant. Keep proposed behavior separate from current behavior.
2. **Feedback and discussions:** group by user problem, not requested feature. Collapse copies of the same report across threads. Distinguish observations, proposals and explicit decisions. If ranking themes, give the sample period, counts of independent reports and limits of the sample. Include dissent or contradictory examples. Never copy private transcripts or identify customers in a ticket.
3. **Implementation:** if authorized, trace a representative path from entry point to caller, service, storage or downstream contract. Verify reusable components, constraints, tests and likely migration needs against the actual revision. A reference may be a cached archive, not current production. For cross-repo claims verify both ends. Cite paths, symbols and lines only when read. With no code, write behavior-level requirements and label any proposed implementation as unverified.
4. **Prior work:** search the intended project for linked IDs, feature names, synonyms, labels and affected surfaces. Include active, backlog, completed and dismissed work; paginate. In Ren use `task_list` with `spaceId`, `includeDone: true` and relevant `search` or `linkedTo`, then `task_get` for candidates. Read the actual acceptance criteria and current status. Repeat before writing to catch tickets added during review.

Classify each match as **covered** (reuse the existing ID without writing), **overlap** (show exactly what's missing; propose a narrow edit or separate follow-up), **distinct** (state the difference), or **uncertain** (ask before creating). A similar title alone is not a duplicate. Never reopen completed or dismissed work automatically. Check that another proposed ticket doesn't already solve the same problem.

Return only relevant findings, with source IDs or safe links beside claims, significant contradictions and coverage limits. Missing pages, permissions or unreadable files are unknowns, not empty results. If the target backlog cannot be checked, keep the affected tickets as drafts.
