---
title: Choose lockfiles, deepsec discovery and optional sources
agent: scanner
---

Load `security-sources`. Configure each alias separately. List its supported tracked lockfiles. Explain that checks send package identifiers and versions to OSV, and ask which manifests are in scope. Record exact approved relative paths. If declined, leave live dependency checks off.

Offer native deepsec discovery for the alias: Ren runs deepsec in this space's sandbox — pattern discovery, AI review, revalidation and export — using the team's Ren model, with no user key and no Vercel account. It needs the space's model grant (`REN_MODELS_URL` and the `ren:MODELS` placeholder key); if the grant is absent, say discovery stays off and why. Ask which folders are in scope for the first repository-wide run and record the working caps: thinking level (default high), a per-stage duration cap and a revalidation severity floor (default high). Also ask for the deepsec project ID and an existing data directory or exported JSON file if the owner already has one, as an additional saved source. Distinguish a durable source accessible in future sessions from a one-time attachment. Never store a temporary sandbox path as a recurring source. Explain that the optional public CISA catalog is downloaded without sending findings.

Offer existing GitHub code-scanning and Dependabot alerts separately. Verify read access for each selected feed. Offer saved OSV or SARIF exports as an alternative. Ask separately about Snyk and Semgrep. Neither is required.

For a selected but disconnected registry app, use `app_request_connect` for its slug (`snyk` or `semgrep`) and wait for the connected message. If unlisted, inaccessible or skipped, continue setup and offer an export. Use Ren's profile connection flow, never a token in chat.

- Snyk: confirm the profile name, region, organization and project IDs for this repo. Explain the Enterprise REST requirement.
- Semgrep: confirm profile name, deployment slug, repository name, ref and products. Explain the Web API permission requirement.

Record confirmed mappings and access gaps in `settings.md`. Distinguish off, enabled and requested but unavailable. Ask for the Ren identities allowed to accept risk; default to the verified owner only. Finish with a coverage summary.
