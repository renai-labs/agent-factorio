---
name: feedback-prioritization
description: Rank recurring problems by distinct customer reach, severity, growth and the team's chosen customer and business priorities.
---

Use the owner's saved priorities and the current taxonomy version. Use `feedback-management` to run its `scripts/feedback.py` in preview mode with a JSON window. Use calendar dates at local midnight, inclusive start and exclusive end. Supply `prior` only for a comparable previous period. Weekly runs cover the previous completed local week and the week before; monthly runs use whole local calendar months. For a rolling or custom interval name the exact dates. A query is read-only.

In the first draft show `raw_mentions` (includes forwards), `mentions` (after deduplication), distinct known accounts and unmatched observations separately. Only confirmed billing evidence or an explicit user mapping supports `paid` or `free` in the customer plan field. Leave other plans unknown, including named tiers without a verified mapping. Never infer revenue from company identity or count unidentified mentions as distinct paying accounts. If Python is unavailable, use the same counting rules directly on bounded samples. Without a tracker read, related tickets are unchecked.

```json
{
  "window":{"prior":"2026-11-02","start":"2026-11-09","end":"2026-11-16","zone":"Europe/Berlin","cadence":"weekly","comparable":true},
  "weights":{"reach":4,"severity":4,"growth":2,"segment":1,"strategy":1},
  "segments":["agency"],"revenue_bands":["high"]
}
```

The example is not a default. Without `weights`, reach and severity count equally. Only use confirmed weights. Each score is the weighted mean of these factors times 100, for ordering discussion, not an objective measure of value:

- `reach`: distinct verified people or accounts divided by ten, capped at one. Show actual counts even above the cap. Ten messages from one customer count once for reach; independent mentions remain visible. Unknown identity is shown separately, not counted as a distinct customer.
- `severity`: highest verified workflow impact divided by three. A rare blocker can still deserve attention. Inspect the underlying record before escalating.
- `growth`: positive proportional growth in distinct reach capped at one, only with at least three previous customers and comparable, fully matched evidence. Show raw counts and small sample warnings. No percentage from a zero baseline.
- `segment` and `revenue`: shares of distinct known identities matching approved segment or revenue-band lists. Missing enrichment earns no boost, not an assumption about revenue. Use only verified context. The index reflects current customer attributes; don't present these as historical subscriptions.
- `strategy`: owner-confirmed theme fit divided by three. Do not infer a strategic priority from repeated requests.

Check source coverage, identity quality, sampling, period length, taxonomy and cohort changes before comparing. Set `comparable: false` when history is missing, scope changed or a source failed. Never call unmatched customers a decline. Reports are limited to 20 ranked themes in stdout; the full comparable snapshot goes to Drive when authorized. For a specific question set `window.theme_id` or aggregate selected CSV rows directly with Python. Do not use the top 20 as the entire dataset.

For urgent rules inspect **all** new eligible observations separately, including those outside the ranking. Confirm evidence and thresholds in the configured window. A single explicit cancellation threat is different from general frustration. Independently verify any claim about behavior with narrowly scoped analytics, and describe correlation as such. Never let a score trigger an unapproved ticket, promise or customer response.
