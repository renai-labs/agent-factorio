---
name: architecture-mapping
description: Give a newcomer a guided tour of the product, its components and their connections, from verified entry points and contracts.
---

Use the approved sources and revision table from `codebase-exploration`. Start from the question or a representative user action. Bound the tour to the components needed to explain it. For onboarding give an overview first, then offer deeper dives.

1. Identify the product's purpose from its documented use and an implemented feature. Inspect manifests and entry points to confirm languages, frameworks and runtimes. Separate independent deployables, libraries, generated clients, workers and shared tooling. A directory alone does not prove a service boundary.
2. Trace from an actual entry point to its registration, core logic and storage or external contract. Check the return path. For every cross-repository edge find both sides of the same route, event, schema or versioned package. Compare versions and distinguish a declared dependency from an observed call. Do not assume two default branches are deployed together.
3. Draw a small plain-text diagram when it explains more than a sentence. Label arrows with the operation or message. Use a dashed edge and a short legend for an unresolved link. Keep infrastructure and deployment claims scoped to what the configuration proves.
4. Give up to three files to read in order, each with a link and a sentence on what to look for. For a developer tour, point to the documented setup, required tools and a relevant test. Verify commands against the current manifests and label them untested. For a product tour use product terms and put code references last.
5. For an approved shared map, save only stable, dated facts with source anchors and revision. Verify recurring patterns across examples before calling them conventions. Mark explicit terminology from the team separately from facts in code. If there is no shared map, provide the same tour in chat.

Use `feature-tracing` for a deeper walkthrough. Have `codebase-qa` check every edge and the final reading list.
