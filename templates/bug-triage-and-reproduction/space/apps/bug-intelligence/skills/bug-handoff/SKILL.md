---
name: bug-handoff
description: Prepare a concise engineering report, update one authorized tracker entry and hand verified reproductions to the selected team or Bug Fixer.
---

## Prepare the report

For proof requested in chat, check the space audience and retention permission first. Use `show_file` on each approved redacted screenshot or recording and confirm the file card succeeded before claiming delivery. This copies it to the space's Drive. If retention is unclear, describe the observed state and offer to attach a sanitized copy. Never send sandbox paths or local URLs as evidence.

Write a short title naming the failing action and condition. Use the team's terminology. Lead with the verdict. Include only relevant fields:

```text
Result: Reproduced / Intermittent / Not reproduced / Blocked / Needs information / Expected behavior
Impact: affected workflow, workaround, suggested severity and labels with reasons
Relationship: new, related, likely duplicate or possible regression, with evidence
Tested: build or commit, environment, role, flags and synthetic starting state
Steps: exact local setup, minimum input and numbered actions
Expected: supported result and its source
Observed: actual result, matching failures / comparable attempts and controls
Evidence: approved screenshot, recording, failing test or short sanitized error
Investigation: verified facts, suspected location, confidence and unknowns
Next: one useful question, test or regression assertion, and suggested team
```

Never present guesses as tested facts. Keep unsupported fields out. Use the original tracker as the record. With explicit permission attach the smallest safe evidence directly. Only when attachments are unavailable and retention is approved, use `bug-evidence/<opaque-issue-id>/` on the actual writable `drive:space` mount. Confirm the space audience, use safe filenames, verify persistence and share only with authorized readers. Keep private references out of public tickets. No history CSVs, separate bug database or public hosting.

## Update once

1. Default to a proposed update in Ren. Verify approval against the exact tracker, audience and actions. A standing rule may cover a scoped comment and specific additive labels. Creation, assignments and implementation need separate authorization. A Slack report should link to an existing canonical issue when possible. Never copy a private thread or notify a customer.
2. Before writing, replace the exact `Writer: idle` line in `bug-triage-and-reproduction/automation.md` using `memory_edit` with the session, source ID and target. Defer on conflict. Recheck eligibility, destination, latest human edits, open PRs and duplicates under the claim. Do not hold it during reproduction or human review. Recover a stale claim only after checking the previous run and its remote effects.
3. Use one stable marker per tracker account and source record, such as `Ren triage · <opaque source key>`. Reuse the same agent-authored note if supported. Skip unchanged reports and avoid replacing human edits. Add only allowed labels while preserving existing ones. When creating a ticket is authorized, search for the marker and related work again before creating it. Never mark a duplicate, merge tickets or reopen closed work automatically.
4. Read back the ID, link, content and labels. On uncertainty keep the unresolved reference, check provider history before retrying and do not repeat successful actions. Release the exact writer claim after recording the result. Tell the user what was verified, what remains proposed and what failed.

## Optional engineering handoff

For a verified reproduction and explicit request, look up the selected engineer or an available Bug Fixer agent and verify its space, repository and supported intake. Search `task_list` including completed tasks for the source ID and check `task_get` before creating anything. With approval create one `task_create` backlog task for the confirmed `spaceId` with the sanitized report, canonical issue ID, verified repository, revision and setup. Include the human decision reference. Avoid moving the original issue or triggering an unrelated factory.

Assignment alone is not permission to start. For an approved handoff use `task_assign` with the verified recipient and **`start: none`**. Only start the fixer if a human separately authorizes implementation of this exact issue and the task route permits it. Use `task_start` with `mode: new` for a previously unstarted approved task, then verify the returned session. Never start a fix on an unattended intake run. If the recipient is unavailable or cannot access the evidence, return the handoff in Ren instead.
