# CI Fixer

Setup: preview. Owner: unset. Mode: diagnose. Pushes, review replies, conflict resolution and reruns: off.

Record the owner, the mode (diagnose, propose or automatic) and exactly which actions it covers: pushing to same-repository pull request branches, opening draft pull requests for failures on a default branch, replying to review threads, merging the base branch into a pull request, and reruns per failure for flake measurement or confirmation. Record the fix-attempt limit per failure (default 2), the effort limit per failure and who is told when a fix needs a decision. Record owner corrections and dates.

Use `ci-fixer/repositories.md` for repositories and their CI, and `ci-fixer/automation.md` for monitoring and progress. The CI provider holds run history and the code host holds pull requests. No separate database or default Drive files. Keep secrets in Ren's credential store, never in these files.
