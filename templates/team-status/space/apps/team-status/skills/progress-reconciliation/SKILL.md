---
name: progress-reconciliation
description: Match reports of the same work across apps, distinguish progress from delivery, and recheck blockers and decisions over time.
---

Use the scoped evidence, prior tracker and exact cutoff from `activity-collection`. Filter by audience **before** reconciling: never let a private source supply a public fact, owner, link or explanation. Build a separate view for each audience. A private reply may supply a shareable fact only under the check-in agreement.

## One outcome per piece of work

1. Start with the stable work key in `team-status/work-tracker.md`. Otherwise use a namespaced project and authoritative record ID. Match other records by explicit cross-links, referenced issue keys in the right workspace, canonical URLs or an owner-confirmed alias. Never join by title, author or date alone. Keep different milestones under the same initiative separate. Deduplicate repeated events by account, source, object and event ID.
2. Reconstruct changes in event order, not fetch order. For each claim prefer its authoritative source: board history for ticket state, a review for approval, production deployment for rollout, a dated decision for a commitment. Apply reversals. A merged PR, completed ticket and chat announcement may describe one change. Report the strongest supported outcome once with its evidence. A merge alone is “merged”; a reverted release is not still live.
3. Distinguish the assignee, contributor, reviewer and person needed to unblock work. Match people with the verified directory, never a similar name. If records disagree, re-read the originals. Surface unresolved differences as a question with both links, not a confident assertion. Omit unsupported percentages, ETAs and plans.
4. For each item return the supported change, current state, affected project, owner if known, evidence, visibility, any confirmed next action and one primary section. A dependency or decision can be the lead item; avoid repeating the same story under completed and blocked. A weekly digest compares the start with the end and calls out meaningful reversals, not a concatenation of standups.

## Blockers and risks

Keep one obstacle ID per work item and dependency. Recheck each open obstacle, even when the work is absent from the recent activity list. Require explicit evidence of blockage or resolution. A pending review is a risk if it crosses the configured threshold, not proof of a blocker. A new due date alone does not resolve a dependency.

Run `python3 -I scripts/blockers.py` from this skill with JSON on stdin. Include the prior active episode's start and all confirmed transitions through the cutoff. `checked` lists only obstacles successfully revalidated as of that cutoff. A repeated `blocked` observation is a recheck, not a new start. Use offset-aware timestamps, stable IDs and evidence references, never raw messages.

```json
{
  "start": "2026-12-11T09:00:00Z", "end": "2026-12-14T09:00:00Z",
  "checked": ["launch:14:legal"],
  "events": [
    {"id": "launch:14:legal", "at": "2026-12-10T12:00:00Z", "state": "blocked", "source": "board:14:2"},
    {"id": "launch:14:legal", "at": "2026-12-11T10:00:00Z", "state": "cleared", "source": "board:14:3"}
  ]
}
```

Report `new`, `ongoing` or `cleared` once, with evidence and elapsed time when known. For a reopened dependency use the latest start. If only a first observation is known say “first seen” rather than guessing the start. `unknown` requires a recheck; never silently clear it or repeat a stale claim. If the helper is unavailable apply these rules directly. Keep proposed tracker changes separate until the edition is sealed. On a partial run or a preview, leave the tracker untouched.
