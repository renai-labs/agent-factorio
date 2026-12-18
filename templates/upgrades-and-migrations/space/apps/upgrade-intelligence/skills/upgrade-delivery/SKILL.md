---
name: upgrade-delivery
description: Open a reviewable draft pull request for a verified upgrade or migration, explain it with sources and evidence, confirm CI on any provider and keep it current until a person merges it.
---

Deliver only work that `upgrade-execution` verified, under the authority in `upgrades-and-migrations/memory.md`. Use `automation.md` for scheduled runs, the ledger and the open pull request limit. You never merge, approve, enable auto-merge, force-push or push to a default or protected branch.

## 1. Before opening

Check the ledger in `upgrades-and-migrations/automation.md` and the open pull requests (`gh pr list -R OWNER/REPO --state open --search "head:ren/upgrade-"`) for the same packages. Update an existing upgrade pull request instead of opening a second one, and stay within the open pull request limit. Check that the default branch has not moved in a way that conflicts; if it has, rebase your local branch before the first push only, or merge the default branch into it later. In **report** mode, or without approval in **propose** mode, show the diff and stop.

## 2. Open a draft pull request

Push a branch named `ren/upgrade-<short-name>` with `git push origin HEAD:ren/upgrade-<short-name>` and open a draft with `gh pr create --draft`. Add the repository's existing dependency label if it has one; do not create labels without approval. For GitLab use the `gitlab` app's commit and merge request tools. Title: `Upgrade next 15.5.2 -> 16.1.0`, or `Upgrade 6 dev dependencies (minor and patch)`.

Write the description from the research note and the verification:

- **Why:** the advisory, end-of-life date, deprecation or blocked upgrade that motivated it, with links.
- **Changes:** a table of package, from, to, kind and direct or transitive; runtime and configuration files touched.
- **Release notes read:** links to the notes, changelog entries and migration guide for every version crossed.
- **Breaking changes handled:** each change, what you did, where, and whether a codemod or a manual edit did it, with the command.
- **Not affected (checked):** the breaking changes that do not apply here and how you checked.
- **Verification:** the commands, before and after, with exit codes and test counts; what could not run and why.
- **Risk and rollback:** behaviour that tests may not cover, a short manual check list if useful, and "revert this commit" or the step to revert.
- **Deferred:** what was left out and why, such as a release inside the cooldown or a peer that is not ready.

Link code at the exact commit, `https://github.com/OWNER/REPO/blob/SHA/PATH#L10-L12`. Mark anything you could not confirm as unverified.

## 3. Confirm CI

Read the checks on the pushed commit from this skill's directory:

```sh
python3 -I scripts/checks.py --repo OWNER/REPO --pr NUMBER --logs
```

It reads GitHub Actions and every other provider that reports to the pull request, with their links and IDs, and excerpts failed Actions logs. Read another provider's failed job through its connected app. Report **CI passing** only when the provider reports success on the pushed commit. If a check fails because of the upgrade, research and fix it as in `upgrade-execution`, push a new commit and check again, up to the saved attempt limit. If it also fails on the default branch, it is not the upgrade's failure: say so with both links. Mark the pull request ready for review only when CI passes and the owner's rules allow it.

## 4. Keep it moving

On later runs, refresh your open upgrade pull requests: merge the default branch in when it conflicts (never force-push), rerun the verification, and apply newer eligible patch releases of the same packages to the same pull request. Address review comments only when the owner allowed it, and only on your own upgrade pull requests. If a person pushes to the branch, stop changing it and report. Close nothing; if an upgrade is no longer wanted, report it and let a person close it.

Record each pull request in the ledger only after GitHub shows it: the number, packages, versions, head commit and CI state.
