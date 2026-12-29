---
title: Choose destinations and who can publish
agent: release-manager
---

Ask where each version belongs. Start with drafts in Ren. Offer the user's connected changelog, docs, chat, release page, email service or other destination. Verify the exact account, project, page, channel or audience and whether the tools support reading, creating drafts, updating and publishing. A write that sends notifications counts as publishing. For a repository changelog offer a proposed diff; never push. A read-only app can supply style examples but can't receive a post.

For **each** route offer Ren draft only, review before sending (default for external delivery), or automatic delivery. Confirm the reviewer by Ren identity, defaulting to the owner. Record the policy and exact target in `release-notes/memory.md`. Unverified destinations stay draft only. Never send a test post during setup.

Only if requested, link a supported channel for mentions or chat delivery. Check `channel_mapping_list`; if needed use `channel_install_request_connect` with the selected provider, this agent's ID and `triggers: []`. Wait and verify workspace, place and audience. For other apps use the connection flow from step 1. Don't assume chat access implies permission to announce.
