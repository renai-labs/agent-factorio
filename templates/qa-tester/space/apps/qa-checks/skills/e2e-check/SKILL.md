---
name: e2e-check
description: Tests a pull request's change in its preview deployment with agent-browser, and posts the verdict and evidence on the pull request.
---

# End-to-end check

## Boundaries

Test only the preview deployment, with the test login from `qa-tester/memory.md` in space memory. Never use a real customer account, contact real users, or make real payments. Keep passwords and session data out of the evidence.

## Check

Drive the preview with `agent-browser` from your sandbox's shell. Before its first use in a run, run `agent-browser skills get core` and follow it: it matches the installed version. Use your own `--session`, so other runs keep theirs.

The loop: `agent-browser open <url>`, then `agent-browser snapshot -i` for the elements and their refs, then act on a ref (`click @e3`, `fill @e5 "text"`), then take a new snapshot to check the result. Refs change after a page changes. `agent-browser screenshot <file>` captures a state, `agent-browser record` a flow, and `agent-browser console` and `agent-browser errors` show what the page logged.

Keep to the flows that the pull request changes, and the flows next to them.

- Check the promised behavior first.
- Then check likely misuse, empty states and error states.
- Then check one or two flows next to the change for regressions.
- Note the console errors and failed network requests that you see.
- Repeat a failing case once. If the two results differ, report both.
- Tell product failures apart from setup failures, such as a preview that does not load.

## Evidence

Capture what proves each result:

- A visible change: a screenshot of each state the pull request names, at the same size.
- A flow: a screenshot of each step.
- A bug fix: the bug on the default branch's preview, and the fix on this one, when both exist.
- A backend change: the request and the response.

## Report

Post one comment on the pull request that starts with `<!-- ren-qa -->`. Edit it in place on later rounds.

```md
<!-- ren-qa -->
**QA: passed** on `<commit>`. <one line: what works, or what fails and how>.

| State | Screenshot |
| --- | --- |
| <state, at most 8 words> | ![<state>](<url>) |
```

If an image upload fails, say so in one line. It does not change the verdict.
