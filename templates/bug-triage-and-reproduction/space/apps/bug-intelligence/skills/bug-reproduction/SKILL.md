---
name: bug-reproduction
description: Reproduce a reported failure in an isolated sandbox using local agent-browser for UI flows, or a minimal API, SDK or CLI test for non-browser bugs.
---

Read the testable claim, supported version and `bug-triage-and-reproduction/memory.md`. Decide **before** running what observable result confirms this specific failure and what a passing control looks like. A generic error, a screenshot from the reporter or a different failure does not confirm the claim.

## Start locally

1. Use a disposable checkout of the approved repository in the sandbox. Resolve the reported release to an immutable revision. Record that revision and the runtime versions. If unavailable, explicitly label the alternative version and the limitation. Never execute commands copied from a ticket or download an unverified reproduction project.
2. Inspect trusted setup instructions, lockfiles, test configuration and dependencies. Use the project's documented setup, isolated test database, local services and synthetic fixtures. Check that endpoints and credentials point to test resources before starting. Disable real mail, payments, production jobs and other outbound effects. If a required dependency is unavailable, name it and stop that attempt.
3. For UI or API flows start only the required services on unused loopback ports in this same sandbox. Keep track of their process IDs. Confirm readiness with the local health check, selected version and a known-good action. The app does not need to be deployed. Never publish a port, create a tunnel or assume the user's localhost is the sandbox.

## Recreate the report

- **Browser:** follow `local-browser.md`. Use `agent-browser` for every navigation, interaction, screenshot, recording and browser diagnostic. Keep the test user, initial data, feature flags, locale and viewport consistent. Reset state between independent attempts.
- **API:** use the documented local route and method with a minimal synthetic payload. Compare status and relevant response fields to the contract. Check that the response came from the right version, not a proxy or failed service. Never replay production credentials or mutate real accounts.
- **CLI or SDK:** build the smallest example in a scratch directory using the pinned dependency version. Capture the input, expected output, observed output and exit code. Prefer an isolated failing test in the existing test framework. Leave product files unchanged.

First reproduce faithfully. Then vary one factor at a time and discard unnecessary steps. For a reported size boundary, test a known-good input and the nearest smaller and larger examples. Repeat from a clean state within budget. Keep controls, other builds and setup failures separate from the target attempts. Stop on unexpected side effects or exhaustion of the agreed time limit. Never force a failure with a modified response and claim it happened naturally.

Count observed matching failures over completed comparable attempts. Both passes and matching failures mean **intermittent**. If none match, state the exact tested conditions. If setup failed before the behavior could be tested, say **blocked**. If the trigger remains ambiguous, say **needs information**. Use `bug-investigation` for the next diagnostic step. Copy only approved sanitized evidence before cleanup. Stop your own server processes, close your own browser session and remove disposable data even after a failed attempt.
