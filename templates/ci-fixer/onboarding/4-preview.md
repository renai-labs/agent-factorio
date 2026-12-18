---
title: Investigate a real failure and choose monitoring
agent: ci-fixer
---

With permission pick a recent failed check in scope, or one the owner supplies. Run a private preview through `ci-diagnosis` and, if it is deterministic or flaky, `ci-repair` or `flaky-test-investigation` up to local verification. Show the cause, the decisive log and source lines with links, the class, the proposed diff and the verification. Push nothing, post nothing and rerun nothing during the preview unless the owner asks in this chat and the mode allows it. If blocked, name the missing access or tool and ask for it. Never invent a result.

Apply corrections to the saved rules. Then offer monitoring with `ci-diagnosis/monitoring.md`: “Should I check open pull requests for failing CI every 30 minutes on working days, or would you rather just call me when something breaks?” Prefer events to polling: GitHub's `workflow_failed` trigger for GitHub Actions, and the failure preset for CircleCI, Buildkite, GitLab CI, Azure Pipelines, Bitbucket or Jenkins. Offer the schedule only for what has no event. If GitHub mentions are wanted, link the repository with no triggers. If the schedule is chosen, set its time and scope while paused, resume it only after approval and start after an explicit cutoff so old failures are not reprocessed. Report what is active, the next check time and how to pause. The owner may stay manual.
