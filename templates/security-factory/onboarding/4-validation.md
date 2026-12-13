---
title: Detect and try the project's existing tests
agent: verify
---

This is automatic setup. For each confirmed alias, load `security-regression` and follow **Discover the recipe**, and load `security-verification` for the app setup used by exploit verification. Read the README, package.json and lockfiles, Dockerfile and Compose files, and CI configuration at the confirmed revision; the `environment.py` helper can produce the first inferred setup plan. Infer dependency setup, local startup, tests, readiness and cleanup. Respect existing opt-outs and space policy. For reports-only scopes, record CI-only mode and continue.

Try the baseline in the isolated sandbox. Save the recipe, the app start setup with port and readiness path, evidence and outcome in the matching `run-app.md` section as reusable configuration for later verification runs. Synthetic data and test accounts only; record environment variable **names**, never values. Do not ask the owner to enter or confirm commands, name tests, supply XML paths or choose timeouts when the repository answers those questions. Ask one short question only if an essential fact is missing or conflicting after investigation. Never ask for secrets. Missing optional integration tests or reports do not block onboarding. Finish with a one-line result per repository.
