---
title: Confirm the repository and branch
agent: scanner
---

Use `channel_mapping_list` to find the installed GitHub mapping. If absent and the owner wants GitHub access, use `channel_install_request_connect` for GitHub with the scanner's agent ID and no triggers. Wait for the owner's connected message. Ask the owner to confirm the exact owner/repository and branch or provide them for a reports-only setup. Record the scope in `settings.md`. Use read-only access. Never guess a repository from a report. Finish once scope is confirmed.
