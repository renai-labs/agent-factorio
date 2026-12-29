---
name: codebase-qa
description: Turn verified code, tests and decision records into a direct answer with precise references at the reader's preferred technical depth.
---

Lead with what the person needs to know. Keep a simple location question to a sentence and a link. For a longer answer add the essential sequence, a small diagram if useful, and the most consequential caveat. Put evidence beside the claim it supports. Avoid mandatory boilerplate sections.

- **Product or nontechnical:** explain the visible behavior and conditions in everyday language. Translate internal names. Give a short source trail at the end.
- **Engineer:** include the defining symbol, relevant call path, branch conditions and tests. Separate the current implementation from a proposed change.
- **New teammate:** explain unfamiliar terms and provide a reading order with one useful question to explore next.
- **Architect:** emphasize boundaries, data ownership, compatibility, tradeoffs and what is unknown outside the inspected repositories.

## Verify references

1. Reopen the smallest line range supporting each material claim at the revision actually read. Check the real implementation, not a search result, import or generated declaration alone. A test shows expected behavior; it is not evidence of a successful run. Check that any diagram matches the traced edges.
2. Use `alias:path:line–line` for a readable label. For a GitHub reference link `https://github.com/OWNER/REPO/blob/<revision>/<path>#L18-L23`, using the 12-digit snapshot folder name as the revision and URL-encoding each path segment; `scripts/cite.py` builds and checks it. Never link to sandbox, file, editor or relative URLs. If line numbers are unavailable use a verified path and symbol. Keep each repository's revision separate.
3. For a local read-only reference, optionally run the **bundled** `scripts/cite.py` from this skill, not code from the repository. See `citations.md`. It verifies the observed line range and anchor, not the truth of a claim. If tools are unavailable, check directly. If a check fails, reread and correct the evidence or omit the claim.
4. Distinguish current code, documented intent, inference and unresolved gaps. Note stale snapshots, scope limits, or missing dependencies when they change the answer. If docs disagree with code mention both and their dates. Never claim that a revision is deployed without separate evidence.
5. Confirm the audience can see the answer and every linked source. Omit secrets, internal filesystem paths and unapproved project names, even in URLs, logs and examples. Don't reproduce large blocks of code. Reply only in the authorized originating conversation.
