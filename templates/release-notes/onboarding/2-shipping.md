---
title: Define when a change is shipped
agent: release-manager
---

Inspect recent releases, tags and available deployment records. Suggest the likely rule for each product and ask “When do customers actually get the change?” Offer merges to a named production branch, a published release or matching tag, a successful production deployment, or explicit confirmation. A merge to the default branch alone is not a shipping rule.

Confirm prerelease handling, release branches and production environment as relevant. For deployments, offer the user's deployment app and check it can identify the deployed revision. For a combined release ask how to identify the shipped version of each component, including unchanged ones. If Ren can't verify this, use manual confirmation of the revisions instead. Save rules in `release-notes/products.md`. Identify the latest confirmed shipment as a proposed starting point. Don't announce historical changes.
