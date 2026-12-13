---
title: Select existing reports and optional apps
agent: scanner
---

Load `security-sources`. Offer existing GitHub code-scanning and Dependabot alerts separately. Verify read access for each selected feed. Offer saved deepsec, OSV or SARIF exports as an alternative. Ask separately about Snyk and Semgrep. Neither is required.

For a selected but disconnected registry app, use `app_request_connect` for its slug (`snyk` or `semgrep`) and wait for the connected message. If unlisted, inaccessible or skipped, continue setup and offer an export. Use Ren's profile connection flow, never a token in chat.

- Snyk: confirm the profile name, region, organization and project IDs for this repo. Explain the Enterprise REST requirement.
- Semgrep: confirm profile name, deployment slug, repository name, ref and products. Explain the Web API permission requirement.

Record confirmed mappings and access gaps in `settings.md`. Distinguish off, enabled and requested but unavailable. Ask for the Ren identities allowed to accept risk; default to the verified owner only. Finish with a coverage summary.
