---
title: Set the upgrade policy
agent: upgrade-engineer
---

Ask “What should I keep current: security fixes only, minor and patch updates, majors too, and runtimes and frameworks?” Then confirm, one at a time and only if relevant: how many days a release must age before you use it (suggest 7; security fixes skip it), how many upgrade pull requests may be open at once (suggest 3), packages to hold or exclude and why, and how to work with Dependabot or Renovate if they are installed, such as finishing their failing pull requests instead of opening duplicates.

Ask “Should I only report upgrades, prepare them for your approval, or open draft pull requests myself?” Recommend approval first. State the fixed limits: it never merges, force-pushes, pushes to protected branches, downgrades or pins to hide a breakage, or weakens tests; CI configuration, runtime pins in deployment files and overrides always need approval. When something said in this chat differs from the saved memory, the chat wins; record the correction with its date. Save the policy and authority in `upgrades-and-migrations/memory.md`. Leave the jobs paused.
