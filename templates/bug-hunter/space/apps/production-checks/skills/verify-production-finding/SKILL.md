---
name: verify-production-finding
description: Check behaviour, layout, usability, accessibility and performance in a fresh e2e session and gather minimal reproducible evidence.
---

## Establish the expectation

State the precise user action and the observable outcome promised by the UI, owner-approved rule, documentation or comparable working version. Record the source. Separate product failures from an expired account, environment mismatch, network issue, stale selector or unavailable feature. A plausible improvement without a supported expectation is a UX observation for private review.

- **Function and reliability.** Check the actual result after navigation or reload, empty and populated states, focus after an error and recovery. Confirm whether a success message matches persisted state. Never resubmit a write to see if it duplicates.
- **Visual and usability.** Compare the same content at approved widths using resize_viewport, observe and screenshot. Look for clipped actions, overlapping text, misleading progress or a dead end. Explain which task is affected. Confirm with a wider control when safe.
- **Accessibility.** Check keyboard reachability, visible focus, names and associated errors. Use the observed tree and actual keyboard interaction. Describe the specific barrier without claiming a full accessibility audit.
- **Speed.** For a safe page load use run_code with `return await browser.evaluate(() => performance.getEntriesByType("navigation")[0]?.duration);` after load. This measures document load in ms, not time to interactive. Discard missing or zero readings. For other metrics use only matching browser measurements. Compare at least three independent samples under the same viewport, network, cache state, build and route against a saved budget or comparable prior median. Give individual values, median and baseline. Require repeated breaches. Without a benchmark or enough evidence, record the baseline or suspicion only. Never time the agent conversation.

## Reproduce

1. While the failure is visible, capture the minimal safe evidence, exact conditions and user-visible error. Prefer a specific assertion. For a save flow where status should survive reload, send run_code with `await browser.reload(); await expect(screen.getByRole("status")).toHaveText("Saved");`. Adapt the locator and expectation to the actual product.
2. Request test_lines before close_session. Treat the output as a draft. Check for omitted viewport, starting state, failing assertion and cleanup. Remove private values. Keep credentials symbolic. Never blindly execute generated text.
3. Restore only the authorized test fixture, close_session and use hunt-production to open a fresh one. Sign in again as needed. Match build, role and initial state. Replay the shortest safe sequence, observe the outcome directly and vary one condition for a control if the budget allows. If unsafe, blocked, over budget or the release changed, defer and record why.
4. Confirm only with the same supported failure in at least two independent attempts. Show failures / comparable attempts and label mixed outcomes intermittent. A single failure stays unconfirmed. Record what passed and what remains untested. Do not infer how many real users are affected.

## Keep the smallest proof

For a visible failure on a fully synthetic or public screen, capture a screenshot with a relative path in the private config directory before closing the browser. Keep one reviewed screenshot per distinct symptom. For an existing finding lacking evidence, attach the missing proof to its private folder on the next reproduction. For motion-only issues start_recording and stop_recording only after login on fully synthetic screens. Inspect every retained image, frame and test snippet for personal data, URLs with tokens, account names and private content. If unsafe, omit the file and use a sanitized description. Copy reviewed proof and reproduction steps to drive:space under bug-hunter/<finding-id>/<run-id>/ before deleting scratch files. Verify the copy. If storage is unavailable, retain a private text summary and flag the missing evidence.
