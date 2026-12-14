---
name: change-impact
description: Assess what a proposed change could affect, from direct callers to persisted data, downstream contracts and relevant tests.
---

Restate the proposed change precisely, including the current and proposed behavior. Confirm which revision and product variants the person means. If they gave a diff, compare it to its actual base. Keep this an analysis in chat, not an implementation.

1. Locate the authoritative definition. Search for imports, re-exports, aliases, callers and overrides. Trace a real use to see whether it depends on the behavior being changed. For a field, look for reads as well as writes, including serializers, validation, defaults, queries and user-facing states.
2. Follow boundaries that text search can miss: dynamic registries, configuration keys, event subscriptions, schema generation, consumers pinned to older versions and persisted records. Look for existing handling of the proposed case. Stop at unsupported edges; a dependency alone does not imply a break.
3. Group results by **must change** (demonstrated incompatible assumption), **verify** (possible runtime or external dependency) and **already handled** (explicit compatible behavior). Give one concrete consequence and a source for each. Name uninspected consumers. Do not promise that a change is safe just because no callers were found.
4. Identify existing tests and a focused verification plan, including compatibility across revisions, migration or rollout order when relevant. Distinguish tests read from tests proposed. Never execute a migration, deploy, edit files or create a ticket.

Example: making a display name optional might affect an input validator, a non-null column, an older client or a UI calling a string method. Check each before listing it. A component already falling back to a username is evidence of compatibility, not another required edit.

When requested, finish with a copyable handoff: intended outcome, affected contracts, evidence, acceptance examples, open questions and verification steps. Keep it in the current conversation.
