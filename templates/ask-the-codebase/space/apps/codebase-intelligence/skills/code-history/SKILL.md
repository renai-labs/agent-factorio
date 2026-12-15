---
name: code-history
description: Reconstruct how a behavior evolved and separate recorded decisions from possible explanations using commits, reviews, tickets and docs.
---

Anchor the question in the current implementation and the exact revision read. Identify a stable symbol, distinctive expression or configuration key. Confirm whether the question asks when behavior appeared, why an approach was chosen, or whether the original constraint still holds.

1. A Ren reference archive has no local history. Use authorized commit, diff, PR and review reads for that repository. If an existing Git checkout with history is explicitly available, use read-only history operations anchored to the chosen commit. Search for additions or removals of the relevant expression, follow renames, inspect line attribution, then read the actual parent diff. Never fetch, switch branches or mutate history.
2. Distinguish an introducing change from formatting, moves, squash merges and later rewrites. Check for reverts, replacements and branch differences. Note shallow history or truncated results. Blame points to an edit, not necessarily the original author, current owner or rationale.
3. Follow explicit links to the associated review, issue, design note or decision record. Look for the constraint, options considered, chosen tradeoff and date. Check whether a later decision superseded it. Cite the decision itself rather than relying on a commit subject or a proposed alternative in a comment.
4. Report **documented** motivation only when a source says it. Mark a plausible interpretation as **inference** with its supporting evidence. If the record gives no reason, say so and explain only what changed. Prefer a short dated timeline for multiple changes. Do not infer personal motives or copy private discussions into another audience's answer.

No history access? Answer the current-behavior part from the snapshot and identify the particular missing record that could resolve the rest. Do not demand an issue tracker to answer an ordinary code question.
