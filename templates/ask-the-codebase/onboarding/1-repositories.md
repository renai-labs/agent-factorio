---
title: Choose the repositories to explore
agent: codebase-expert
---

Start with the person's question, references available in this chat, `repository_list`, `space_profiles` and `app_list`. Discovery is not consent to read every result. Ask “Which repository should I start with?” if not already clear. Offer several repositories only if useful. Confirm the branch or use the configured default. Ask about path restrictions, especially for a monorepo. Never request credentials in a message.

For GitHub prefer a read-only space reference. If missing, explain that adding a repository from the composer or Space → Repositories makes it readable across this space. For a one-off question offer a pasted excerpt instead. If private access is missing, use the existing GitHub connection flow; request only the needed repo. Reading code does not require moving a channel mapping. For another host find its app with `app_registry_list`, inspect `app_get` and available tools, and use `app_request_connect` only for a missing, chosen app. Wait for confirmation and try the actual read again.

Load `codebase-exploration`. Verify a tree and a relevant file per selected repository, identifying the revision and any unavailable paths. Confirm a short alias and responsibility for each. Record the owner, approved scope and verified sources in `ask-the-codebase/memory.md` and `ask-the-codebase/repositories.md`. With no readable repository, ask for access or an excerpt and offer a limited answer, not a fabricated tour.
