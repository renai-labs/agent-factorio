---
name: upgrade-execution
description: Apply a planned upgrade or migration in the sandbox one step at a time, run official codemods first, let the package manager write the lockfile, fix what breaks and prove the result against a recorded baseline.
---

Start only from a plan from `upgrade-planning` and a research note from `upgrade-research`. Read `upgrades-and-migrations/repositories.md` for the commands and known differences. Use `migrations.md` for library swaps, API deprecations and other changes across many files.

## 1. Baseline

1. Clone the approved repository into a disposable directory inside the workspace, not `/tmp`, which is small in the sandbox, with the installation's `git` access, and branch from the current default branch head. Check free space with `df -h .` before installing; a full disk is an environment failure, not a repository failure. Check that the runtimes, package manager and services the project pins exist in the sandbox (`node -v`, `python3 --version`, `go version`, `java -version`, `ruby -v`, `dotnet --version`, `docker info`). Install a missing one with the project's version manager when possible; otherwise name it and stop.
2. Install with the lockfile exactly (`npm ci`, `pnpm install --frozen-lockfile`, `uv sync --locked`, `bundle install`, and so on). Then run the commands CI runs for this repository: install, build, type check, lint, tests and a start-up smoke test if there is one. Record each command, its exit code and the test counts.
3. If the baseline is not green, stop and report it as **baseline broken**, with the failing commands. Without a green baseline you cannot tell new failures from old ones. Continue only if the owner accepts named pre-existing failures that you can reproduce identically before and after.

## 2. One step at a time

For each step in the plan, such as one minor/patch group or one major in the chain:

1. Run the official codemod or upgrade tool the research named, at its pinned version, before any manual edit. Review its diff; revert anything outside the upgrade's scope.
2. Change the version with the package manager (`upgrade-planning/ecosystems.md`) so it regenerates the lockfile. Read the lockfile diff: it should contain the intended packages and their necessary transitive changes, not unrelated churn or a different registry.
3. Apply the remaining changes from the research note's **affects us** list, smallest first and in the repository's style.
4. Rerun the full baseline. Treat every new error, warning that turns into an error, type error, test failure, peer conflict and deprecation warning introduced by the step as caused by it until evidence shows otherwise. Fix the cause using the docs; when a failure is not explained by the notes, research it before editing.
5. Commit the step on its own: `chore(deps): upgrade next 15.5.2 -> 16.1.0`. One step, one commit, so a revert undoes exactly one step.

Stop and report instead of forcing it when a step needs more effort than the saved limit, a dependency has no compatible release yet, or a fix would change product behaviour beyond what the upgrade requires.

## 3. Never hide breakage

Never, without the owner's explicit approval for this case: downgrade, pin or override a package to dodge a failure; skip, delete or loosen tests; update snapshots or baselines to match new output without checking the change is intended; add `--force`, `--legacy-peer-deps`, ignore comments or lint suppressions; lower coverage or warnings thresholds; or mix refactoring and unrelated fixes into the upgrade. If one of these is the right answer, such as an override for an unfixed transitive vulnerability, propose it with the reason, the advisory link and the condition for removing it.

## 4. Prove it

Compare the final run with the baseline: every command, exit code and test count. Report what you could not run and why, such as a service or secret the sandbox lacks. A change is ready only when the baseline commands pass with no new failures or warnings you have not explained. Then hand over to `upgrade-delivery`.
