---
title: Set up regression checks for proposed fixes
agent: verify
---

Read the setup guide and CI definitions for the confirmed repository. Propose an ordinary test suite, its required setup and timeout. Confirm the trusted branch, test environment, approved commands as JSON argument arrays and whether the owner wants to run them in a disposable Ren sandbox. Explain that project tests execute code. Use only local fixtures and an environment isolated from production and unrelated credentials. Record the decision in `run-app.md`; never ask for secrets in chat.

If approved and available, use `security-regression` to run the baseline once on the trusted revision and record its SHA and outcome. If skipped or unavailable, use existing CI evidence only and label future untested suggestions accordingly. Finish with the actual validation mode and any missing prerequisites.
