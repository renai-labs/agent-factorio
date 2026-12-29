---
name: ci-diagnosis
description: Find the first real error in a failing CI check on any provider, compare it with the base branch and earlier attempts, and classify the failure before any fix.
---

Use `providers.md` to read a check from its provider and `monitoring.md` for setup or a scheduled run. Read `ci-fixer/repositories.md` first. Never call a check passing, failing or flaky without reading it.

## 1. Collect the failing checks

For a GitHub pull request or commit run from this skill's directory:

```sh
python3 -I scripts/failing_checks.py --repo OWNER/REPO --pr NUMBER --logs
```

Use `--ref SHA` for a branch commit. The script merges check runs and commit statuses from every provider, names each check's provider, keeps its link and parsed IDs, adds GitHub annotations and excerpts failed GitHub Actions logs with credentials redacted. A check from another provider still has to be read through that provider. For GitLab merge requests list the pipeline's jobs through the GitLab app instead. For a pasted log or screenshot work from what was supplied and say what you could not check.

Wait for pending checks only when their result matters, and say so. Note which failing checks are required with `gh pr checks NUMBER -R OWNER/REPO --required --json name,bucket,link`. If that read fails, say the requirement is unknown.

## 2. Find the first real error

Read the failed job from the start of the failing step, not just the last lines. The first error is usually the cause and later ones its consequences. Record the job, step, command, exit code, first error, failing tests with file and line, runner or image, tool versions, shard, attempt and duration. Distinguish a test failure from a build, lint, type, dependency, setup, timeout or cancelled job. A job cancelled because another failed is not a separate failure. Exit code 137, "no space left", lost runner, registry or network errors and rate limits point to infrastructure.

## 3. Compare before blaming

1. **Base branch:** check the same job on the base branch near the merge base, using the provider's run history. A failure already present on the base is not caused by the pull request.
2. **Same commit:** if an earlier or later attempt at the same commit passed, the failure is intermittent.
3. **The change:** compare the failing area with `gh pr diff NUMBER --name-only` or the provider's diff. A failure in untouched code after a dependency or toolchain update points to drift.
4. **Other pull requests:** search recent failures of the same test or job. A shared failure is not this author's regression.
5. **Known flakes:** read `ci-fixer/repositories.md` and, if connected, the team's flaky-test source such as Trunk, Buildkite Test Engine or CircleCI test insights.

## 4. Classify

| Class | Signals | Next |
| --- | --- | --- |
| Regression from the change | Fails on the head commit, passes on the base, failure touches changed code or its contract | `ci-repair` |
| Outdated test | The change intentionally altered behaviour the test asserts | `ci-repair`; update the expectation only when the pull request or its ticket states the new behaviour, otherwise ask |
| Flaky test | Passed and failed at the same commit, varies between runs, or depends on time, order, concurrency or the network | `flaky-test-investigation` |
| Already broken on the base | Same failure on the base branch | Report it with the base run. Fix it separately only with the owner's approval |
| Dependency or toolchain drift | Unpinned or newly released version, lockfile mismatch, changed runner image or cache | `ci-repair`; version changes need approval |
| Runner or infrastructure | Out of memory, disk, lost runner, registry, network, quota or architecture differences on hosted, Blacksmith, Depot, Namespace or self-hosted runners | Report the evidence. Rerun once only when the saved rules allow it and the evidence shows a transient fault. No code change |
| Configuration, permission or secret | Missing secret on a fork, expired credential, permission denied, invalid configuration | Explain the owner's action. Never touch secrets |
| Unknown | Evidence is incomplete | Say what is known and the one read or test that would decide it |

State the class, the confidence and the evidence for it. If two explanations remain, name both and the test that separates them.

## 5. Report the diagnosis

Lead with the cause in one sentence, then the check, provider, commit, the decisive log lines and source lines. Link the run or job URL that the provider returned. Link code as `https://github.com/OWNER/REPO/blob/SHA/PATH#L10-L12` at the commit that failed, after checking the lines exist there. Do not link a branch name for evidence. Keep logs short and redacted.
