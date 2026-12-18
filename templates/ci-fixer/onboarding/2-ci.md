---
title: Connect the CI that runs your checks
agent: ci-fixer
---

Find which CI runs each repository's checks before asking. Run `ci-diagnosis/scripts/failing_checks.py` on a recent pull request or default-branch commit, and read the CI configuration files at that commit. Show what you found, for example “Your checks run on GitHub Actions with Blacksmith runners, plus a Buildkite pipeline for end-to-end tests.” Ask “Is that right, and is there another CI I should know about?”

Connect only the providers the owner chooses, using `ci-diagnosis/providers.md`. GitHub Actions needs nothing beyond the GitHub installation, whatever runner it uses. For GitLab CI, CircleCI, Buildkite, Jenkins, Azure Pipelines, Bitbucket Pipelines, Bitrise, Codemagic or Harness, check `space_profiles`, `app_list` and `app_get`, then request a missing app with `app_request_connect` and wait. For another provider, offer its official MCP server if it has one, or pasted logs. Never ask for tokens in chat.

Verify each connection with one real read: a recent job's log and test results, and say whether reruns are possible. Discover the jobs' runtimes, package managers, setup and test commands, services, runners and required checks. Ask only what you could not find. Save providers, identifiers, commands, sandbox differences and gaps in `ci-fixer/repositories.md`.
