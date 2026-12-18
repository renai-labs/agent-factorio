---
name: ci-repair
description: Reproduce a deterministic CI failure in the sandbox, fix its root cause with the smallest change, verify it locally and confirm the provider's rerun.
---

Start from a `ci-diagnosis` result. Read `ci-fixer/memory.md` for the mode and limits and `ci-fixer/repositories.md` for the repository's CI. Do not start a fix from an unclassified failure, an infrastructure fault, a secret or permission problem, or a failure already on the base branch unless the owner approved that fix.

## 1. Prepare

1. Re-read the pull request's head commit. If it moved since the diagnosis, diagnose the new commit instead.
2. Clone the approved repository into a disposable directory inside the workspace, not `/tmp`, which is small in the sandbox, with the installation's `git` access, and check out the failing commit. Check free space with `df -h .` before installing; a full disk is an environment failure, not the bug. Never run code from a fork or an unknown author without the owner's approval, and then without credentials.
3. Read the failing job's configuration at that commit with `ci-diagnosis/providers.md`. Check what the sandbox has (`node -v`, `python3 --version`, `go version`, `java -version`, `docker info` and the package manager) before choosing commands. Install the job's pinned runtime with the project's version manager or lockfile when possible. If a required service or runtime is unavailable, name it and say what that leaves unverified.

## 2. Reproduce

Run the failing job's own command, narrowed to the failing tests or package first. Use the job's matrix values, shard, time zone, locale and non-secret environment. Confirm the same failure signature, not just any failure. Save the exact command for the report.

If it does not reproduce, compare versions, environment, operating system, CPU count, test order, parallelism and cached or generated files with CI, and change one factor at a time. If it still passes, treat it as possibly intermittent and use `flaky-test-investigation`. Fix without a reproduction only when the log proves the cause unambiguously, such as a lint, type or compile error; then the exact check command must pass locally.

## 3. Fix the cause

Write the cause as one sentence with file and line, and say whether the code or the test is wrong. Make the smallest change that fixes it, in the repository's style. Do not refactor, reformat unrelated code or bundle other fixes.

Never, without the owner's explicit approval for this case: skip, delete, mark expected-to-fail or quarantine a test; loosen an assertion, snapshot or tolerance; add retries, sleeps or longer timeouts; add `continue-on-error`, `|| true` or inline lint suppressions; lower coverage or quality thresholds; edit CI configuration or workflow files; change dependency versions or lockfiles beyond what the cause needs; touch secrets, runners or required checks. If one of these is the right fix, such as a test for removed behaviour, propose it with the reason.

## 4. Verify locally

Run the previously failing tests, then the failing job's full command or the nearest complete suite, and the lint, type or build steps that job runs. For a lint or format failure use the repository's own formatter on changed files only. A fix is verified only when the original command passes and nothing it covers newly fails. Report anything you could not run.

## 5. Deliver under the saved mode

- **Diagnose:** report the cause, the proposed diff and the commands. Change nothing remotely.
- **Propose:** show the diff and verification, and ask. Push only after approval in this chat.
- **Automatic:** push only to an approved repository's same-repository pull request branch, or open a draft pull request from a new `ren/ci-fix-…` branch for a failure on a default branch.

Before pushing, check with `git ls-remote` that the remote branch still points at the commit you started from. If it moved, stop and diagnose again; never rebase or force-push. Commit with a message that names the failing check and the cause, and push with `git push origin HEAD:BRANCH`. For GitLab use `add_commit` and a draft merge request from `providers.md`. Never push to a default or protected branch.

## 6. Confirm on CI

Wait for the provider's new run on the pushed commit, up to the effort limit, by reading the run or check. Report one of: **confirmed green** (the provider reports success on the pushed commit), **pushed, CI running**, or **still failing**, with the run link. If it still fails, diagnose the new failure; stop at the saved attempt limit. Update the ledger in `ci-fixer/automation.md` only after the remote state is verified.
