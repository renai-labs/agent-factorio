---
title: Confirm what the team needs to protect
agent: triage
---

Draft a separate section of `threat-model.md` for each confirmed alias from the team's architecture notes, README, data models and deployment configuration available through read-only references. Label assumptions and cite the source of each important claim. Do not invent missing facts.

Ask only about gaps: what data matters most, which users and services should access it, what runs in production, which controls sit outside the repo, and which outcomes concern the owner most. Show the draft for correction. Save confirmed facts, remaining unknowns, approver, date and full revision when known. Agree on repository-relative watch patterns for material changes, e.g. `docs/architecture/*`, `deploy/*`, `infra/*`, `*schema*`, `*auth*` and `*routes*`, tailored to the actual structure. Finish after owner confirmation.
