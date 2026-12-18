---
name: upgrade-planning
description: Inventory outdated, vulnerable, deprecated and end-of-life dependencies and runtimes in any ecosystem, and decide what to upgrade now, defer or skip.
---

Read `upgrades-and-migrations/memory.md` for the policy and `upgrades-and-migrations/repositories.md` for the repository. Work in a disposable checkout of the approved repository at its default branch head, inside the workspace rather than `/tmp`. Use `ecosystems.md` for each package manager's commands; detect the manager from the lockfile and never use another one on the same project.

## 1. Inventory

For each manifest and lockfile record the direct dependencies, the version the lockfile actually resolves, and whether each is runtime, development or build tooling. Then collect, without changing anything:

- **Outdated:** the package manager's own outdated command. For each candidate run from this skill's directory:

  ```sh
  python3 -I scripts/versions.py --system npm --name next --current 15.5.2 --cooldown 7
  ```

  It reads deps.dev and returns newer releases with their age and kind (patch, minor or major, where each 0.x minor counts as major), `latestEligible` after the cooldown, `majorChain` (the newest eligible release of each major to cross, in order), advisories on the current and target versions, deprecation and the source repository link. Pre-releases are excluded unless the owner asked for them.
- **Vulnerable:** Dependabot alerts with `gh api repos/OWNER/REPO/dependabot/alerts --paginate -f state=open`, the ecosystem's audit command, and the advisories `versions.py` reports. Note whether the vulnerable package is direct or transitive and which direct parent pulls it in.
- **End of life:** runtimes, frameworks and base images from `https://endoflife.date/api/v1/products/PRODUCT/`, compared with the versions the project pins in its manifests, version files, Dockerfiles and CI configuration.
- **Deprecated or abandoned:** `isDeprecated` from deps.dev and the registry's deprecation notice.

If a read fails, say which and continue; never report missing data as "up to date".

## 2. Decide

| Decision | When |
| --- | --- |
| **Now, first** | A known vulnerability in a version the project resolves, with a fixed release. Security fixes skip the cooldown. |
| **Now** | A runtime or framework at or near end of life; a major that blocks other upgrades; minor and patch releases past the cooldown. |
| **Defer** | Released within the cooldown (default 7 days); a peer or parent not yet compatible; a held package in memory; an open upgrade PR already covers it; over the open PR limit. Record why and when to look again. |
| **Skip** | Pre-releases, deprecated targets, packages the owner excluded, and versions that only change metadata. |

Prioritize in that order. Within each step prefer direct dependencies; fix a transitive vulnerability through its direct parent first, then the ecosystem's override mechanism with a comment naming the advisory and the condition for removing it.

## 3. Group

- One pull request per major upgrade, and one per runtime or framework version.
- Group minor and patch updates of one ecosystem together, up to the policy's group size, and keep tightly coupled packages together, such as a framework and its plugins or a type package with its library.
- Cross several majors one at a time in `majorChain` order, and include any intermediate stop the migration guide requires. Each step is a separate commit; the pull request may carry the chain only when the owner allowed it.
- Never mix a migration or refactor into a version bump.

Write the plan as a table: package, current, target, kind, reason, decision and group. Show it before executing anything that was not already approved.
