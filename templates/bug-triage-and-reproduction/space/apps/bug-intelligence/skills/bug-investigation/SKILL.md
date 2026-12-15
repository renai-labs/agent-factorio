---
name: bug-investigation
description: Narrow a failure to a minimal trigger, check for regressions and explain probable causes without changing product code.
---

Start with the original claim, actual observations, controls and the exact build. Keep an evidence trail a second engineer could follow. Distinguish the first incorrect state from the later symptom.

1. Align the observed action with the application's local response, logs, test output or first relevant stack frame. If authorized, use a narrowly scoped Sentry, Datadog or PostHog event, Jam report or LogRocket session via connected read tools to compare release, feature flags and error signatures. Summarize only relevant fields. Historical telemetry is supporting evidence, not an independent reproduction. Do not open remote sessions in a browser.
2. Trace the observed path through the approved repository at the tested revision. Check the expected contract, validation, error handling and relevant recent changes. Rank a few competing explanations. For each, identify a prediction and one cheap test that would distinguish it. Example: if a size limit is expected, compare the API's validation response with whether the UI exits its loading state.
3. Use `bug-reproduction` for targeted repeats, including all browser work. Compare the same input on the reported build and a known-good supported revision when available. Hold environment, fixtures and role constant. If a previously shipped fix is absent from the tested build, identify the version gap. Call it a **possible regression** until the evidence demonstrates a changed outcome. A recent commit near a failing line does not establish causation.
4. For inconsistent results, report the failure count and denominator per condition. If blocked or unable to reproduce, list what was tested, conflicting evidence and the smallest missing input. Only call something **expected behavior** when the relevant contract confirms it, and separately consider whether the feedback reveals a usability or documentation problem.
5. Give the strongest supported explanation with file, symbol, line and revision when verified. Label hypotheses and confidence. Include a falsifying observation or next diagnostic check. If unknown, say so. Pass a minimal replay or failing test and the expected regression assertion to `bug-handoff`. Never patch the implementation to test a theory.
