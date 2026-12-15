# Space Drive data contract

Use one dedicated `feedback/` root per product (or `feedback/<product>/`). Never use source text to construct paths. The tables below are created as needed. JSON keys name tables, each value an array of complete rows. Dates in rows are ISO instants with `Z` or a UTC offset. Omit optional fields or use empty strings. Use stable, scoped opaque IDs, not email addresses. Keep link fields empty unless a canonical, audience-safe HTTPS link without credentials, query strings or fragments is available.

| Table | Path | Fields |
| --- | --- | --- |
| `records` | `records/YYYY-MM.csv` | `id`, `source`, `record_id`, `observed_at`, `updated_at`, `customer_id`, `theme_id`, `area`, `kind`, `sentiment`, `severity`, `churn`, `summary`, `url`, `duplicate_of`, `taxonomy`, `state` |
| `themes` | `themes.csv` | `theme_id`, `name`, `strategic` (0–3), `status`, `updated_at` |
| `customers` | `customers.csv` | `customer_id`, `segment`, `plan`, `revenue_band`, `updated_at` |
| `tickets` | `linked-tickets.csv` | `theme_id`, `target`, `ticket_id`, `status`, `released_at`, `url`, `updated_at` |
| `deliveries` | `deliveries.csv` | `key`, `digest`, `state`, `remote_id`, `version`, `url`, `updated_at` |

`id` identifies one observation, for example `source-alias:record-id:part-id`. Keep part IDs stable across edits; never derive them from a summary or current row order. For files without IDs assign a stable import alias and a persisted row mapping, or use a deterministic digest of immutable source fields. Never merge independent anonymous customers merely because their text matches. Use a blank `customer_id` if unknown. A confirmed `duplicate_of` names a direct original in the same theme. Keep the original's `observed_at` stable; partitions use its UTC month. `updated_at` is the actual revision or dated classification correction, not each scan time. Older revisions are ignored; conflicting equal revisions stop the import. All changes replace a whole row, so preserve existing fields.

`kind` and `area` follow the approved taxonomy. Use `positive`, `negative`, `mixed`, `neutral` or `unknown` for sentiment. `severity` is 0–3. Set `churn` true only for explicit cancellation intent. Default `state` is `active`. Use `withdrawn` for invalidated observations and review their copies. Use `released_at` only for verified rollout to the affected cohort, never the ticket close date. A ticket key combines theme, target and remote ID.

Example normalized batch (illustrative only):

```json
{
  "themes":[{"theme_id":"exports","name":"Exports time out","status":"provisional","strategic":2,"updated_at":"2026-09-09T11:00Z"}],
  "records":[{"id":"support:381:a","source":"support","record_id":"381","observed_at":"2026-09-09T10:00Z","updated_at":"2026-09-09T11:00Z","customer_id":"acct-5","theme_id":"exports","area":"Reporting","kind":"bug","sentiment":"negative","severity":3,"summary":"Large exports time out before a download starts.","taxonomy":"v1"}]
}
```

The helper returns storage totals including copies and withdrawn rows, changed partitions, and optional ranked results. Totals are not distinct reach. Exported text beginning with a formula character or apostrophe gets an extra leading apostrophe. Do not edit generated files in a spreadsheet and reimport them as independent feedback. Correct through the same IDs and a newer revision.
