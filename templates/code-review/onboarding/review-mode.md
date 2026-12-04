---
title: Choose when to review pull requests
agent: reviewer
---
Ask the owner when the reviewer should review pull requests. Use your question tool with these options:

1. **Automatically when ready** (current setting). The reviewer reviews each pull request when it is ready for review.
2. **Only when mentioned.** The reviewer reviews a pull request only when someone mentions @renagent on it.

Apply the answer:

- Find the GitHub mapping of this space with `channel_mapping_list`. If this space has no GitHub mapping, tell the owner that the install was chat only. Tell them that they can paste a diff in this chat, or link a repository in the space settings. Then skip to the last step.
- If the owner chooses **Automatically when ready**, change nothing.
- If the owner chooses **Only when mentioned**, call `channel_mapping_create` with the same install, place, space, agent and fallback as the current mapping, and with `triggers: []`.

Last step: tell the owner what you set, in one sentence. Then mark this task done.
