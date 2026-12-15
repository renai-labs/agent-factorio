---
title: Confirm repositories and branches
agent: scanner
---

Ask which repositories and branches to include. Read this space's repository references and `channel_mapping_list`. A GitHub mapping is an entry point, not permission to include every accessible repository. If needed, use `channel_install_request_connect` for GitHub with the scanner's agent ID and no triggers. Wait for the owner's connected message.

For each confirmed HTTPS repository URL and branch, choose a distinct lowercase alias (letters, digits and hyphens). Avoid duplicate URL/branch pairs. Verify read-only access independently, or record reports-only mode. Save separate settings sections. Never infer scope from an alert. Finish with the list and access gaps. For later additions repeat the per-repo setup steps before enabling that scope.
