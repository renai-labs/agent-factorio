# Repositories and CI

For each approved repository keep the code host and stable ID, default and protected branches, and which pull requests are in scope: all, the owner's team, a label or an explicit list. Exclude forks unless the owner approved them.

For each CI provider used by the repository keep the provider, how it reports to the pull request (check name or status context), the connected app or profile, the project, pipeline or job identifiers, the configuration file, and whether logs, test results and reruns are readable through it. Keep required checks, the jobs' runners or images, runtime versions, package manager, setup and test commands, services, non-secret environment needed locally, known differences between the sandbox and CI, and known flaky tests with their measured rates and dates.
