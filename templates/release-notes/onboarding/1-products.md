---
title: Choose the products and repositories to follow
agent: release-manager
---

Check this space's `memory.md` and record the installing owner's verified Ren user ID. Ask “Where does your code live, and which repos should share release notes?” Start with `space_profiles`, `app_list` and the space's repository references. Suggest already connected accounts first. Search `app_registry_list` by the user's tool or capability. Offer other providers or a pasted release history. No particular vendor is required.

For GitHub, use Ren's native GitHub connection. Check `channel_install_list`, `repository_list` and `channel_mapping_list`. If needed, call `channel_install_request_connect` with `provider: github`, the release manager's agent ID and `triggers: []`. Wait for the owner to link the repository. Use the installation's access for `git` and `gh`; don't ask for a second GitHub account or webhook. Check for existing mappings before linking. Never take a repository away from another space or agent.

For other app choices throughout setup, check the selected profile and actual tools in this space. `app_tools_get` is a catalog hint. For a missing connection use `app_request_connect` with the chosen slug, wait for the connected message, then check access again. Don't ask for tokens. If unavailable, explain which step is manual and continue with the other sources.

List accessible projects, confirm the specific repositories, branches and optional paths, then read a recent change in each. Group components into products with distinct aliases in `products.md`. Keep separate products separate even if they share a repository. Record missing reads; pasted history alone supports manual drafts only.
