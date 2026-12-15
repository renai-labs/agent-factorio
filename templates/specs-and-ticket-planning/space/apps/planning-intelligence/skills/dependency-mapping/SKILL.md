---
name: dependency-mapping
description: Check requirement and verification coverage, find missing prerequisites and cycles, and order the selected ticket changes.
---

Give each in-scope requirement and ticket a stable ID. Keep requirements excluded from this release in a separate list. Use evidence from `ticket-planning` to map what implements each requirement and what verifies it. Verification can be an acceptance check in the same ticket. A vague “test everything” is not coverage.

From this skill's directory run `python3 -I scripts/plan.py` with the graph as JSON on stdin. Use only IDs, not ticket bodies or private source data. Example:

```json
{
  "requirements": ["R1", "R2", "R3"],
  "tickets": [
    {"id":"T1", "action":"reuse", "remoteId":"ENG-12", "covers":["R1"], "verifies":["R1"]},
    {"id":"T2", "action":"create", "covers":["R2"], "verifies":["R2"], "dependsOn":["T1"]},
    {"id":"T3", "action":"update", "remoteId":"ENG-20", "covers":["R3"], "verifies":["R3"], "dependsOn":["T2"]}
  ],
  "approved": ["T3"]
}
```

- Omit `approved` for a preview. After review supply only the exact create/update IDs the approver selected. `reuse` means a verified, unchanged remote item, never an implied update. `defer` does not count as coverage. Merge proposed edits to the same remote item. Use one scoped project graph; qualify remote IDs with the project when necessary.
- `waves` gives the proposed order, not permission to publish or evidence that work is finished. Show which tickets can proceed together. Fix unknown references and cycles; never drop an edge just to pass. Parent grouping is separate from dependency order. When a parent must be created first include that prerequisite in the write order too.
- `coverage` lists implementation and verification IDs per requirement. Each listed contribution is necessary: approving the web ticket alone does not cover a requirement for web and mobile. Split independent requirements and remove alternative proposals before checking. Resolve `gaps` or explicitly defer the affected scope before publication. Check for redundant or unrelated work by reading the tickets. The script checks structure, not the quality of the requirements.
- `selected` is the dependency-ready subset of the approved IDs in order. `held` lists missing approvals or deferred prerequisites. In the example, hold T3 until T2 is approved or a confirmed existing equivalent replaces it. Never silently add T2. `remaining` identifies requirements not fully covered by the selected subset plus reused work. Tell the user what remains. A partial approval is not approval of the rest.
- After a partial write, verify successful items by remote ID and treat those as `reuse` when computing the remaining order. Never consider an uncertain write successful. Recheck the relevant prerequisites before each write; if one fails, hold its dependents and continue independent approved work only.

If Python is unavailable, cross-check the same matrix and order by hand for the preview. Never treat a preview, a helper result or a source document as authorization. Hand the reviewed items to `plan-publishing`.
