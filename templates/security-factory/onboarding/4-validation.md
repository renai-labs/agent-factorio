---
title: Set up regression checks for proposed fixes
agent: verify
---

Repeat for each alias. Read the setup guide and CI definitions and propose an ordinary test suite, setup and timeout. Ask which existing integration test runs the app locally and checks the expected behavior. Record the approved command, JUnit `classname::name`, generated XML path and behavior in that alias's section of `run-app.md`. If unavailable, record regression-only mode. Confirm the trusted branch, test environment, commands as JSON argument arrays and owner approval. Explain that tests execute code. Use local fixtures and a disposable sandbox isolated from production and unrelated credentials; never ask for secrets in chat.

If approved and available, use `security-regression` to run the baseline once on the trusted revision and record its SHA and outcome. If skipped or unavailable, use existing CI evidence only and label future untested suggestions accordingly. Finish with the actual validation mode and any missing prerequisites.
