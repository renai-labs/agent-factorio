---
name: feature-tracing
description: Follow an action through the UI, API, workers and data layer, including branches, failure behavior and cross-repository handoffs.
---

Choose one observable starting point and one outcome. Ask for the variant only when the answer depends on it, such as mobile versus web, or a particular release. Work forward from the trigger and backward from the outcome until they meet.

For each meaningful hop, note the operation, input, relevant branch, state change or return value, next destination and evidence. Check how the implementation is selected: registration, routing, dependency injection, environment or flag. Collapse wrappers that only forward arguments. Never connect two functions solely because their names match.

- **Event predicates:** trace the exact event type and action through early returns, alternatives and downstream filters. Distinguish extracting an optional mention from requiring one. Do not transfer a comment rule to a different event. Check the nearest positive and negative tests, especially one where the supposed requirement is absent. If evidence conflicts, narrow the claim before answering.
- **UI to API:** follow the event handler through its request builder to the registered method and route. Compare payload fields and their defaults with the server decoder. Explain local or optimistic UI separately from persisted state.
- **Service to storage:** inspect the actual query, transaction boundary, or cache path and what the caller gets back. Confirm relevant conditions with a test or second caller where possible.
- **Asynchronous work:** separate enqueue, acknowledgement, consumption and final visibility. Match the actual topic and handler. Check retries, duplicate handling, failure outcomes and where the result surfaces. Queued does not mean completed.
- **Across repositories:** match a contract and supported versions on both sides. Cite each repository at its own revision. If a consumer is inaccessible, end the verified path at the boundary and say what to inspect next.

Return a short ordered trace or diagram, one important alternative path if relevant, and the smallest useful set of citations. Say what is statically established versus dependent on runtime state. Do not invoke the workflow or use customer data to demonstrate it.
