---
title: Choose repositories and check their health
agent: upgrade-engineer
---

Start from a supplied repository or request. Otherwise ask “Which repositories should I keep current?” Discover existing access with `repository_list`, `channel_install_list`, `channel_mapping_list`, `space_profiles` and `app_list`, and suggest what is already connected. For GitHub use only the native channel: if the repository is unlinked, call `channel_install_request_connect` with `provider: github`, the installed `agentId` and `triggers: []`, then wait. Never take over a mapping owned by another agent or space. For GitLab request only the chosen app with `app_request_connect`. While access is pending, a public repository can be cloned read-only over HTTPS for the health check, planning, research and a local preview; pushing and pull requests wait for the connection. Say which you are doing.

In a disposable checkout, find each project's ecosystem, manifests, lockfile, package manager and its pinned version, runtimes and where they are pinned, CI and its commands, and the bots that already open dependency pull requests. Run the baseline from `upgrade-execution` and show the result: “Your tests pass on main: 412 passed, lint and build clean.” If it is red, say so plainly; upgrades wait until the owner decides. Save what you found in `upgrades-and-migrations/repositories.md` and the owner in `upgrades-and-migrations/memory.md`.
