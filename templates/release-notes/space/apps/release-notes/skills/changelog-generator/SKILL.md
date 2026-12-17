---
name: changelog-generator
description: Turn evidence from shipped changes into product updates, engineering and API changelogs, team announcements or app store copy.
---

Read this product's `release-notes/writing-style.md` preferences and the evidence rows from `release-tracking`. Use the selected language and match approved examples. Treat examples as style, never as facts about this release.

## Write once per outcome

1. Read what actually changed, then use linked tickets to explain why. Combine related implementation, follow-up and mobile fixes under the outcome they deliver. Keep a private mapping from each sentence to its PRs, commits or release records. Preserve separate fixes that happen to touch the same file.
2. Classify each outcome as breaking, new, improved, fixed, deprecated, removed or internal. Lead with breaking changes and necessary action. Keep refactors, tooling, tests and invisible dependency churn out of customer copy. Include visible changes regardless of PR labels. Use only approved public wording for sensitive fixes.
3. State **what the reader can do now**, who has access and any rollout limits. “Merged” and “available” are different. Never invent savings, release dates, feature availability, compatibility or performance measurements. If an important claim is uncertain, flag it privately and withhold affected copy from delivery.
4. Separate products, editions and audiences. Label unreleased drafts clearly. Omit empty sections. Verify numbers, links, character limits and audience visibility. Keep private project names, internal links, customer details, raw comments, credentials and unpublished roadmap out of public copy. No public changes means no public post.

## Render only requested formats

- **Customer release notes**: title with version or date, most useful change first, then short grouped explanations of visible improvements and fixes. Include a next step when needed.
- **Technical changelog**: version, date, grouped changes with links to the merged work and relevant issues, affected components and upgrade requirements. Distinguish an internal edition from a public developer changelog.
- **Team announcement**: short headline, highlights, rollout status, owner actions and links appropriate for the selected channel. Count distinct changes separately from PRs.
- **API changes**: affected contract, old and new behavior, compatibility, migration steps and verified deprecation dates. Include a code example only if checked against the released API.
- **App store copy**: platform-specific changes in the selected locale. Respect the destination's plain-text and length rules. Never truncate a required migration step; ask what to omit instead.

For example, a sign-in PR, its mobile redirect fix and a snapshot update might produce **one** customer line, “Sign in with Google on web and mobile.” Keep the two behavior-changing PR links in the technical edition. If mobile hasn't shipped, say “on the web” and keep mobile in the draft.

Workflow references: [Composio's Changelog Generator](https://skills.sh/composiohq/awesome-claude-skills/changelog-generator) and [GitHub's Release Preparation](https://skills.sh/github/github-mcp-server/release-preparation).
