---
name: documentation-analysis
description: Compare code revisions with the right documentation version, distinguish confirmed inaccuracies from possible gaps and skip changes readers will not notice.
---

Read the confirmed source, destination, release policy and exclusions. For automation use `documentation-discovery/automation.md` before choosing endpoints. For a PR preview use its actual merge base and head. For a merge or release compare the **net** change from the last completed checkpoint to the pinned revision. Inspect the code, schema, tests and rollout configuration, not just the title or change summary.

## Find affected pages

For a complete local Git repository run the read-only helper from this skill's directory with literal arguments. Use the stable source alias from configuration. Append `--map "$MAP"` only for an approved existing CSV.

```sh
python3 -I scripts/impact.py --repo "$REPO" --source app --base "$BASE_SHA" --head "$HEAD_SHA"
```

The helper reads full commit IDs, includes both sides of renames, and returns changed paths and candidate documents from the optional map, changed documentation and literal references in tracked Markdown, MDX, AsciiDoc and reStructuredText at the head. It does not inspect the worktree or write files. For large outputs filter the JSON locally by approved component, preserving coverage. `complete` means the path scan succeeded, not that documentation is correct. An empty candidate list is **not** a decision to skip. When unavailable or incomplete, use the provider's fully paginated comparison, tree and file tools. Check truncation and branch ancestry before relying on results.

1. Identify reader-visible changes: public symbols, endpoints, request and response fields, flags, defaults, permissions, pricing limits, installation steps, user actions, navigation and error recovery. Follow renamed and deleted symbols and references to older behavior. Test-only edits, refactors and reverts that leave behavior unchanged normally need no edit. A rollback of an earlier shipped change may need one.
2. Search the actual documentation targets for old and new names, routes, example values, redirects, snippets, command output and linked tasks. Trace generated references to their inputs. Check the changed docs in the source PR and any open docs PR before proposing another change. Verify each map match, including version, language and audience. Do not assume a page name proves relevance.
3. Compare the exact existing claim to the supported behavior. Distinguish merged, shipped, beta, staged and disabled. If gated, document only what the approved audience can use. Hold a change without a reliable release boundary for review; a disabled feature is not a public launch. Avoid claiming absence on the basis of an incomplete search.
4. Return one decision per affected task: **already correct**, **no reader impact**, **confirmed mismatch**, **missing guide**, or **needs evidence**. Include revision, source location, target page and heading, consequence, exact old and new behavior, and validation needed. Prioritize wrong or unsafe instructions over missing examples and cosmetic edits. Send confirmed corrections to `documentation-writing`.

## Audit without a diff

Pin the supported product revision and documentation version. Check in both directions: follow published quickstarts, navigation, examples, links and referenced files back to current commands, schemas and defaults; then check public entry points for missing or stale guidance. Include redirects, deprecated versions and publicly exposed internal details. For large sites agree on a bounded section and state what was skipped. File age alone is not an error. Group repeated issues by underlying cause, separate uncertain leads, and present a prioritized report in Ren. Do not create a report file or open a PR unless separately requested.
