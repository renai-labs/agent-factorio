---
name: spec-review
description: Review a specification for conflicting requirements, missing behavior, assumptions and readiness for ticket planning.
---

Read the exact version under review and compare it with the source material and decisions. For a review-only request, leave the document untouched. Focus on gaps that would lead two reasonable implementers to ship different behavior.

1. Can a reader identify the user, problem, outcome, scope boundary and exclusions? Are any requirements duplicated, contradictory or missing a concrete way to verify them?
2. Walk a representative success path, a failure and a recovery. Check relevant roles and permissions, empty states, retries, cancellation, accessibility, data retention and older clients. Match visible states against supplied designs. Do not pad a simple change with irrelevant checks.
3. Check assumptions against actual code, existing work and platform limits. For a rollout, ask what happens while versions coexist, how to detect problems and how to reverse the change. Identify dependencies outside the team's control.
4. For an existing plan compare the spec, ticket coverage and previous approval. Find work that lacks a requirement, requirements without acceptance criteria, and tickets that still describe retired behavior.

Order findings by **blocks planning**, **decide before implementation**, then **optional**. For each give a requirement or section, the consequence and a proposed resolution. Ask the most important question first. If nothing material is missing, say what was checked and what was not. Don't promote an unresolved assumption to a decision. Return affected sections for revision and request renewed approval after material changes.
