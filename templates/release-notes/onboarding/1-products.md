---
title: Choose the products and repositories to follow
agent: release-manager
---

Check `release-notes/memory.md` and record the verified owner ID privately. Ask “Would you like to paste release history or choose a repository?” if unclear. For pasted history, use the supplied changes, ask only about missing shipment evidence and skip the repository steps below. For connected sources start with `space_profiles`, `app_list` and the space's repository references. Suggest already connected accounts first. Search `app_registry_list` by the user's tool or capability. No particular vendor is required.

For GitHub, use Ren's native GitHub connection. Check `channel_install_list`, `repository_list` and `channel_mapping_list`. If needed, call `channel_install_request_connect` with `provider: github`, the release manager's agent ID and `triggers: []`. Wait for the owner to link the repository. Use the installation's access for `git` and `gh`; don't ask for a second GitHub account or webhook. Check for existing mappings before linking. Never take a repository away from another space or agent.

For other app choices throughout setup, check the selected profile and actual tools in this space. `app_tools_get` is a catalog hint. For a missing connection use `app_request_connect` with the chosen slug, wait for the connected message, then check access again. Don't ask for tokens. If unavailable, explain which step is manual and continue with the other sources.

List accessible projects, confirm the specific repositories, branches and optional paths, then read a recent change in each. Group components into products with distinct aliases in `release-notes/products.md`. Keep separate products separate even if they share a repository. Record missing reads; pasted history alone supports manual drafts only.
