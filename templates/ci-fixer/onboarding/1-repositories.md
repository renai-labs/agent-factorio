---
title: Choose the repositories to keep green
agent: ci-fixer
---

Start from a supplied pull request, run link or repository. Otherwise ask “Which repositories should I help keep green?” Discover existing access with `repository_list`, `channel_install_list`, `channel_mapping_list`, `space_profiles` and `app_list`, and suggest what is already connected. For GitHub use only the native channel: if the repository is unlinked, call `channel_install_request_connect` with `provider: github`, the installed `agentId` and `triggers: []`, then wait. Never take over a mapping owned by another agent or space. For GitLab, Bitbucket or Azure Repos request only the chosen app with `app_request_connect`.

Verify real access with one read each: the default branch, an open pull request and its checks. Confirm the owner, the repositories, protected branches and which pull requests are in scope: all, the owner's team, a label or a list. Exclude forks unless approved. Save the result in `ci-fixer/repositories.md` and the owner in `ci-fixer/memory.md`. A pasted log is enough to try a one-off diagnosis first.
