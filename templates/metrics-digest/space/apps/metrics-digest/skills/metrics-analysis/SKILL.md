---
name: metrics-analysis
description: Pull a team's key product metrics for fully closed periods from their analytics tool, check tracking health, compare fairly against earlier weeks, separate real changes from noise and find which segment moved.
---

Read `metrics-digest/metrics.md` for each metric's name, definition, source, query or insight link, kind (count or rate), segments and minimum volume. Compute every number from the data the tool returns; never estimate from a chart image.

## 1. Use the connected tool's read tools

Check `space_profiles`, `app_list` and `app_get` for the analytics app and inspect its actual tools before calling them. PostHog, Amplitude and Mixpanel run their own MCP servers; GA4, Heap, Plausible, Statsig and warehouses such as BigQuery or Snowflake have their own tools. Prefer the saved insight, chart or query for each metric, so the digest matches what the team already looks at. Use only read and query tools.

## 2. Check tracking first

Before comparing anything, look for reasons the numbers might be wrong: an event whose volume dropped to zero or near it, a new or renamed event, a property that stopped arriving, a release or consent change, a known outage, or data that has not finished processing. Compare the event's daily volume with its usual level. If tracking looks broken for a metric, report it as a **data problem** and do not interpret that metric's change.

## 3. Pull closed periods

Pull daily values for the last fully closed week and the 8 weeks before it, in the project's time zone and week start. Never include today or the running week. For a rate, pull the numerator and denominator separately. For a funnel or retention metric, leave out cohorts that have not had the full window to convert, and say so.

## 4. Compare

Run from this skill's directory with the daily values as JSON (see the script's header):

```sh
python3 -I scripts/compare.py < metrics.json
```

It returns each metric's current and previous week, the baseline mean and spread over complete earlier weeks, the changes, a z-score and flags. Treat a change as real only when `signal` is true: the week is complete, volume is above the minimum, the baseline has at least four weeks, and the change is at least two baseline spreads (`|z| >= 2`). Report flagged metrics as "not enough data" rather than as changes. Never round a rate into a misleading percentage; say "points" for a rate's change.

## 5. Find where it moved

For each real change, break the metric down by the saved segments, such as platform, country, plan, acquisition channel or new versus returning users, through the same tool. Name the segments that contributed most to the change, with each segment's share. Check whether another saved metric moved at the same time, and look for an obvious event in the period: a release, an incident, a campaign or a pricing change, from sources the space can read. Present these as hypotheses, never as causes, and say what would confirm each one.

Keep the links: the insight, chart or query URL for every number you will report.
