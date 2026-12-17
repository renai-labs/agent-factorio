# Evidence and history

Resolve the writable `drive:space` mount for this chat. Use an approved, dedicated `competitive-intelligence/` directory, with a separate child per product if necessary. Never guess the mount path or write to organization Drive. Confirm that every space member may see the evidence. Use just normalized observations, public links and short summaries. Keep raw pages, personal details, customer lists, secrets and private links out. Without a reliable mount or Python 3.9+, offer a limited in-chat preview and keep automation off.

## Run one check

Use `scripts/watch.py` from this skill. It reads local history and JSON on stdin; it does not fetch pages or verify their truth. Run one small check per company and stream. Preview is read-only. For multi-step onboarding use a fresh private scratch root, remove it after the preview, then replay only approved baselines to the dedicated Drive folder.

```sh
python3 -I scripts/watch.py "$ROOT" < check.json
python3 -I scripts/watch.py "$ROOT" --apply < check.json
```

Illustrative **first** plan check:

```json
{
  "company":"acme", "stream":"plans-us", "at":"2026-11-01T12:00:00Z", "baseline":true,
  "status":"verified", "facts":[
    {"kind":"profile","key":"plan-audience","topic":"positioning","value":"Small teams","url":"https://example.org/pricing"},
    {"kind":"price","key":"pro","topic":"pricing","value":"480","basis":{"currency":"USD","months":12,"billing":"yearly","seats":10,"market":"US","unit":"seat"},"url":"https://example.org/pricing"},
    {"kind":"feature","key":"pro-us-annual-exports","topic":"reporting","value":"100 exports per month","url":"https://example.org/pricing"}
  ]
}
```

- `at` is the actual source observation instant with offset, to the second. Use stable lowercase IDs (letters, digits, hyphens, underscores) for company, stream, topic and key. Never put page text into paths. Each company, stream and UTC second identifies a check. Retry with exactly the original check. Distinct reads for the same stream need distinct times. Commit in time order per company.
- For every new price include the verified payment schedule (`billing`: `monthly`, `quarterly`, `yearly` or `upfront`) separately from commitment length (`months`). Include the actual positive integer `seats` for a seat price or any seat-dependent offer. Enter the term total per stated unit, not the team total for a seat. If these settings cannot be verified, record a gap without price facts.
- Use `baseline:true` only for initial or explicitly reset coverage; omit it on normal runs. First verified read per stream is silent, including a verified news search with no results. A new non-event field establishes its first value silently. Company, kind, key and price basis identify a fact across streams. Give each field one owner. Encode market or plan distinctions in non-price keys. A missing field preserves the last observation; look at `at` before describing it as current.
- `verified` means the checked scope was successfully read and each fact confirmed. For `blocked`, `partial` or `unconfirmed` use `facts:[]`. Never save a broken read as a successful empty result. Split independent sources into separate checks. Record missing coverage and uncertain leads separately in a dated review note. Do not advance failed cutoffs.
- Keep each value under 1,000 characters. Use plain decimal strings for term totals, `quote` for explicit custom pricing or `withdrawn` for a confirmed removal. Store non-price limits as feature facts. URLs must be canonical public HTTPS pages without credentials, query strings or fragments. Where the public URL needs parameters use the canonical source page plus a safe public document ID in the summary. Verify that references still identify the evidence.
- A news fact looks like `{"kind":"event","key":"exports-v2-ga","topic":"reporting","value":"Export v2 generally available","date":"2026-11-05","url":"https://example.org/releases/v2"}`. Resolve identity before writing. Reuse the same company and event key for syndication even if headlines differ. Additional sources on later checks join the original event. Use a separate key for a new milestone, correction or retraction. Never silently change the event date.

## Persist safely

1. Serialize every write, including report and receipt writes, with `memory_edit` on `competitor-and-market-monitoring/automation.md`. Replace the exact `Writer: idle` line with `Writer: <session ID> <run ID> <UTC instant>`. On conflict defer, don't overwrite. Before recovering a stale claim verify the former session ended and reconcile its data and any pending deliveries. Don't hold the claim while waiting for review or performing a provider action.
2. After acquiring, reread the current data. Preview before `--apply`. The source of truth is `snapshots/<company>/YYYY-MM.csv` with normalized facts per check. The helper rebuilds `competitors.csv`, `pricing.csv`, `features.csv`, `market-events.csv`, `changes.csv` and `coverage.csv`. Never edit derived indexes. Each file is replaced separately; on interruption replay the same check to rebuild indexes and reconcile undelivered changes by ID. Empty replay output alone is not evidence that a delivery succeeded.
3. Verify persistence through space file tools after mount synchronization. Check affected records and indexes, not just file existence. Use the full mounted CSV for computations if tool output is truncated. Only then update the relevant completed cutoff and release the exact writer claim. Defer analysis while data is changing. Stop at the lower of deployment and helper limits; agree on retention and archive closed periods before the dataset outgrows the available memory or storage. Save a fresh verified baseline for continuing coverage after archival.
4. For a read-only trend query supply `{"window":{"start":"2026-11-01T00:00:00Z","end":"2026-12-01T00:00:00Z"}}` without `--apply`. Results count field changes and distinct companies by topic in `[start,end)` by detection time. Count material moves separately after grouping related changes. Check `coverage.csv` against expected jobs, including missing runs. Use Python's CSV reader for targeted rows and source links rather than passing whole datasets into chat. Spreadsheet-sensitive display values have an extra leading apostrophe; the original is preserved in the snapshot facts.
