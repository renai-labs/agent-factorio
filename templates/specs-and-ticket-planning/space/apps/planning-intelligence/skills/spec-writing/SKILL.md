---
name: spec-writing
description: Write a concise product brief, PRD or technical plan with numbered requirements and observable acceptance criteria.
---

Use the discovery brief, verified research and the team's confirmed conventions. Write for the decision-maker first. Begin with the decision being requested and a one-sentence outcome. Use a working title, stable plan ID and revision. Keep the same IDs when rewording or reordering requirements. Do not replace an existing approved spec just to fit this format.

## Choose the right depth

- **Small change:** a problem, scope, numbered outcomes and a few checks. If tickets alone were requested, go directly to `ticket-planning` with this brief.
- **Feature:** identify the user, current pain and supporting evidence. Define the smallest useful release, non-goals and how to tell whether it worked. Add a simple flow when there are branches. Include the user stories and relevant edge cases, grouped by requirement, not repeated across sections.
- **Technical initiative:** include the current contract and consumers, proposed change, alternatives considered, compatibility, sequencing and the evidence needed to move between phases. For migrations cover existing data, mixed versions, observability, fallback and rollback conditions. Distinguish verified constraints from design proposals.

For each requirement include its ID, actor, trigger, expected result, priority if known, an observable acceptance example and supporting reference where useful. A result should be testable without prescribing an unverified implementation. Include failure and recovery behavior. Label proposed success measures as proposals; never invent a baseline.

Example: **R2 · Remove a saved template.** Given a signed-in person with a saved template, when they remove it, it disappears from their saved list and stays removed after refresh. If persistence fails, restore the prior state and let the person retry. Other people's saved lists are unaffected.

End with only unresolved decisions and their effect on scope. Run `spec-review`. Present the draft in chat before publishing. Ask for content approval of this version if tickets are next. If the user wants the spec published, show the exact document destination and operation separately. Never write a connected draft or make tickets from this skill.
