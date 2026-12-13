# Security Factory

This space checks dependencies, reviews reports and tests proposed fixes for one repository. Use `memory_read`, `memory_edit` and `memory_write` with this **spaceId**. Keep raw reports and credentials out of memory.

- `settings.md`: owner, scope, enabled sources, notification choices and last complete review. Scanner owns it.
- `threat-model.md`: owner-confirmed context, assumptions and reviewable decisions. Triage owns it.
- `run-app.md`: trusted test environment, approved regression recipe and CI evidence. Verify owns it.
- `findings-backlog.md`: durable queue and task index. Only the lead scanner writes it.

Before setup is complete, handle onboarding or explain what is missing. If these files or the four factory agents are absent, ask the owner to install Security Factory in a new space. Do not modify an existing space to compensate.
