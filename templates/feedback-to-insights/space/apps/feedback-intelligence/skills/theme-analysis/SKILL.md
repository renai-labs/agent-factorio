---
name: theme-analysis
description: Build a team-specific taxonomy and reconcile feedback into stable themes, keeping cross-posts, distinct customers and emerging problems separate.
---

Read `feedback-to-insights/taxonomy.md`, `feedback-to-insights/business-context.md` and this product's Drive theme index. A product area is where it happened, a type is what kind of feedback it was, and a theme is the recurring problem or desired outcome. Don't make these the same label.

## Calibrate first

Use a balanced sample of recent customer evidence. Suggest categories based on actual workflows, not a universal SaaS list. Show a few representative examples and one borderline case. A shop might separate checkout, delivery and returns; a developer tool might separate setup, runtime reliability and integrations. Confirm what should stay separate, including how the owner treats documentation requests, praise and pricing objections.

## For each observation

1. Search existing theme names, aliases, representative evidence and backlog references for the same underlying task and obstacle. “Remember my preferences” and “stop resetting my filters” might both mean lost filter settings. “Filters are slow” is a different problem. Different remedies can point at the same need. Do not group by keyword, sentiment or requested feature alone.
2. Distinguish a retry, an explicit repost and an independent report. Reuse the same observation ID on retry. For a confirmed quote, forward or mirrored ticket, reference the original observation with `duplicate_of`. Preserve its provenance but don't count it again. Similar wording alone is not proof of a duplicate. If the identity or match is uncertain, hold the proposed merge for review.
3. Reuse stable theme IDs. Give a novel issue a provisional theme, never silently force it into the nearest category. Promote a pattern only after the configured evidence minimum or an owner decision. A single severe case can warrant attention without being called widespread. Keep contrary evidence and mention important segment differences.
4. Show proposed merges, splits and example rows for human confirmation. Keep a dated alias and rule history. Renaming a theme preserves its ID. For a historical correction update the specific rows with newer revision times, including verified copies, and recompute the affected periods. Never silently reinterpret older records after a new rule. Use `feedback-management` for storage.
