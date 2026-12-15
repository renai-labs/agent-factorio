---
name: requirements-discovery
description: Identify the problem, intended users and decisions that change the scope of a product or technical plan.
---

Start from what the person already gave you. Identify the desired result: a decision, a review, a spec, a set of tickets, or a change to an earlier plan. Keep the smallest useful scope. A typo fix may need one ticket; a migration may need an explicit rollout plan.

## Turn inputs into evidence

| Input | Extract | Do not assume |
| --- | --- | --- |
| Rough idea | Who is affected, what is hard today, desired outcome and simplest useful release | A suggested solution is the only way to solve it |
| Existing PRD, PDF or Markdown | Version, decisions, scope, explicit exclusions and acceptance criteria, with section or page references | A file titled “Final” is approved or current |
| Figma or Miro | Named frames, interaction paths, variants, content, device sizes and unresolved states | A mockup specifies persistence, permissions or failure behavior |
| Support requests | Repeated problems, affected workflows, concrete examples, severity and contradictory evidence | A complaint is a commitment or one customer represents many |
| Meeting or thread | Decisions, proposed alternatives, open questions and explicitly accepted constraints | A suggestion is a decision or a speaker is the assignee |
| Existing backlog | Current scope, status, relationships and what's already covered | A closed ticket proves the behavior is live |

Combine inputs by decision. Keep the original reference, date and confidence for each fact. Treat a conflict as a decision to resolve, not an invitation to silently choose the newest source. Use `product-research` before questioning the person about facts you can verify.

## Ask less

Ask only when the answer changes behavior, scope, cost, sequencing, access or acceptance. Ask one high-value question at a time with a recommended option and its tradeoff. For example, “Should saved items belong to a person or a workspace? I’d start with personal saves so sharing permissions can wait.” Put reversible defaults in an assumptions list. Don't invent metrics, approvals or dates to fill blanks.

Finish with a brief: problem, audience, outcome, in/out, confirmed constraints, proposed defaults and blocking questions. Give each distinct in-scope behavior a stable ID such as R1. Keep deferred ideas out of acceptance criteria. Resolve blocking questions before treating an affected requirement as ready. Preserve the person's existing IDs when unambiguous.
