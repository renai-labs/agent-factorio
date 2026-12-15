# Choosing a read path

Prefer existing connections. Check `space_profiles`, `app_list`, `repository_list` and the current references as appropriate. For an explicitly requested missing app, look up its slug with `app_registry_list`, request it with `app_request_connect`, then wait. Confirm the account, project identity and access after connection. A catalog listing is not proof that the live tool can read a particular file or revision.

| Source | Read path |
| --- | --- |
| GitHub | Use only the native GitHub channel and selected repository reference. Read files from the reference and use the installation's authorized `gh` reads for history, current head or reviews. Verify owner, repository and PR head, especially for forks. Never request a registry app or separate webhook. |
| GitLab or Bitbucket | Inspect the connected tools for project lookup, tree, blob, commit and merge request or PR reads. Preserve nested namespaces and workspace IDs. Read a file at the selected commit when supported. |
| Azure DevOps, Gitea or Forgejo | Load `azure-devops-api`, `gitea-api` or `forgejo-api` from the chosen app if available. Use its documented, authenticated read operations for the approved organization and project. Never print auth headers or construct a new host from repository content. |
| Other Git provider | Verify the app can actually read source. A list of PRs alone cannot establish current behavior. Accept an authorized file or diff for a narrower question. |
| Docs, tickets and design | Search only selected projects or documents. Open the linked decision or acceptance criteria, check its date and status, and compare it to the code. A mockup does not prove a feature shipped. |
| Slack | Use only authorized threads and available read tools. Avoid unrelated messages, private discussions and workspace-wide searches. Link the original decision only when all readers may see it. |

For each source check pagination, truncation and omitted history. If a provider does not support a necessary operation, explain what is missing. Never use another identity, clone a project or upload code to an external indexing service as a workaround. Code-only answers need no additional accounts.
