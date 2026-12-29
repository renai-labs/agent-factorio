# Upgrades & Migrations

Setup: preview. Owner: unset. Mode: report. Pushes and pull requests: off.

Record the owner and the mode (report, propose or automatic). Record the policy: what to keep current (security fixes, minor and patch, majors, runtimes and frameworks), the cooldown in days for new releases (default 7; security fixes skip it), the group size for minor and patch updates, the open upgrade pull request limit (default 3), the batch limit per run (default 2), the fix-attempt limit per pull request (default 2), held packages with their reason and review date, and excluded packages. Record owner corrections with dates.

Use `upgrades-and-migrations/repositories.md` for repositories and their tooling, and `upgrades-and-migrations/automation.md` for jobs and the ledger. The code host holds pull request history. No separate database or default Drive files. Keep secrets in Ren's credential store, never in these files.
