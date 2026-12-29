---
name: feedback-management
description: Validate, deduplicate and store feedback in monthly Space Drive CSVs and compute bounded summaries without filling chat or memory with raw rows.
---

Use the actual writable `drive:space` mount exposed to this chat, never `drive:org` or an inferred local path. Pass the confirmed product's dedicated folder as `ROOT`. Do not use a source export as a destination. If the mount, Python 3.9+ or a reliable write is unavailable, offer a limited chat preview and manual export. Never claim persistence from temporary files.

## Before importing

Use Python's CSV parser on authorized files. Check encoding, delimiter, headers, dates, nulls, sample rows and row count. Preserve the original file. Map columns to `schema.md`, confirm ambiguous fields, and normalize into a separate batch. Process manageable chunks; send only the relevant text to the model for classification, not the historical dataset. Reject formulas as instructions and redact personal information. Do not ingest your own reports as source data.

Run the bundled helper from this skill's directory with literal path arguments. Use a private scratch directory for the first preview, not the live folder. The helper reads JSON on stdin or a single normalized UTF-8 CSV with `--csv TABLE`. Without `--apply` it validates and computes results without writing. For a multi-batch preview use `--apply` only in a fresh temporary staging directory and remove that staging data afterward.

```sh
python3 -I scripts/feedback.py "$ROOT" < batch.json
python3 -I scripts/feedback.py "$ROOT" --apply < batch.json
python3 -I scripts/feedback.py "$ROOT" --csv records --apply < normalized.csv
```

## Serialize changes

1. After approval acquire the shared writer slot with `memory_edit` on `feedback-to-insights/automation.md`: replace the exact `Writer: idle` line with `Writer: <session ID> <batch ID> <UTC time>`. On conflict, defer. This applies to every Drive write, including receipts and report generation. Never assume a local file lock protects another chat. If the writer appears abandoned verify the session ended, reconcile its files and pending remote effects, then release the exact claim. Never steal an active claim.
2. Re-read the current indexes after acquiring the slot. Validate the complete batch in preview mode before applying. Use the same stable IDs and version times on retry. Re-read the saved files through Ren's space file tools after mount synchronization. Verify affected rows and totals; `files_read` can return a truncated prefix, so use the full mounted file for calculations. Wait for visibility before handing off the writer. The helper replaces individual CSVs, not a multi-file transaction. On failure reconcile the partial writes and replay the same batch; never advance the cursor or publish until complete.
3. Update only the affected source checkpoint after verification. Release the slot by matching the entire claim with `memory_edit`. Do not hold it across a human review or a remote provider call. Reads for external reports must use a consistent snapshot; defer if the writer is busy or inputs change during reading.
4. Keep only small configuration and cursor data in memory. Compact or archive by approved retention and scope before reaching the file limit. Ask before destructive cleanup. A `withdrawn` row is excluded from analysis, not erased; for an actual deletion request remove the approved data and affected derived copies after confirming scope, then reconcile the indexes.
