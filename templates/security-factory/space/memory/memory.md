# Security Factory

This space checks dependencies, reviews reports and tests proposed fixes across the approved repositories. Use `memory_read`, `memory_edit` and `memory_write` with this **spaceId**. Keep raw reports and credentials out of memory. Each alias identifies one immutable repository URL + branch pair. Do not reuse an alias or transfer approvals between repositories.

- `settings.md`: space defaults and one section per repository with its sources, discovery state and last complete review. Scanner owns it.
- `threat-model.md`: owner-confirmed context, assumptions and reviewable decisions. Triage owns it.
- `run-app.md`: trusted test environment, app setup for verification, approved regression recipe and CI evidence. Verify owns it.

The queue is Ren tasks with label `security-finding` and status `backlog`. Search tasks including done and dismissed for prior decisions. Never create a separate queue in memory.

Before setup is complete, handle onboarding or explain what is missing. If these files or the four factory agents are absent, ask the owner to install Security Factory in a new space. Do not modify an existing space to compensate.
