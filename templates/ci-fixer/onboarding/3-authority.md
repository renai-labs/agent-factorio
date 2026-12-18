---
title: Decide what the fixer may change
agent: ci-fixer
---

Ask “When a check fails, should I only diagnose it, prepare a fix for you to approve, or push verified fixes myself?” Explain the three modes in one line each: **diagnose** reports the cause and a proposed change; **propose** tests the fix in the sandbox and pushes only after approval in chat; **automatic** pushes verified fixes to approved pull request branches. Recommend propose to start.

Then confirm, one at a time and only if relevant: whether to open a draft pull request for a failure on the default branch, reply to review threads with fixes, merge the base branch to resolve conflicts, and how many reruns per failure are allowed for flake measurement or confirmation. Confirm the fix-attempt limit (default 2) and an effort limit per failure. State the fixed limits: it never merges, approves, force-pushes, pushes to protected branches, edits secrets or required checks, or hides a failure; CI configuration and dependency version changes always need approval.

Save the mode, the allowed actions and limits in `ci-fixer/memory.md`. Leave monitoring off.
