# Package manager commands

Use the project's own manager and the version it pins (`packageManager` in package.json, `.tool-versions`, `mise.toml`, `.nvmrc`, `.python-version`, wrapper scripts such as `./gradlew` and `./mvnw`). Check it exists in the sandbox first. Let the manager write the lockfile; never edit a lockfile by hand.

| Ecosystem (`versions.py --system`) | Detect by | Outdated and audit | Upgrade one package | Why is it installed |
| --- | --- | --- | --- | --- |
| npm (`npm`) | `package-lock.json` | `npm outdated --json`, `npm audit --json` | `npm install pkg@VERSION` | `npm explain pkg` |
| pnpm (`npm`) | `pnpm-lock.yaml` | `pnpm outdated --format json`, `pnpm audit --json` | `pnpm add pkg@VERSION` (workspaces: `-r` or `--filter`) | `pnpm why pkg` |
| Yarn (`npm`) | `yarn.lock` | `yarn outdated` (v1), `yarn npm audit` (v2+) | `yarn add pkg@VERSION` (v2+: `yarn up pkg@VERSION`) | `yarn why pkg` |
| Bun (`npm`) | `bun.lock`, `bun.lockb` | `bun outdated` | `bun add pkg@VERSION` | `bun why pkg` (recent Bun) |
| pip (`pypi`) | `requirements*.txt` | `pip list --outdated --format json`, `pip-audit` | Edit the pin, then reinstall in a fresh virtual environment | `pip show pkg` |
| uv (`pypi`) | `uv.lock` | `uv pip list --outdated`, `uv tree --outdated` | `uv add 'pkg==VERSION'` or `uv lock --upgrade-package pkg` | `uv tree --invert --package pkg` |
| Poetry (`pypi`) | `poetry.lock` | `poetry show --outdated` | `poetry add pkg@VERSION` | `poetry show --tree` |
| Go (`go`) | `go.mod` | `go list -m -u -json all`, `govulncheck ./...` | `go get module@VERSION && go mod tidy` | `go mod why -m module` |
| Maven (`maven`) | `pom.xml` | `mvn versions:display-dependency-updates`, `versions:display-plugin-updates` | Edit the version or property; for a BOM change the BOM | `mvn dependency:tree -Dincludes=group:artifact` |
| Gradle (`maven`) | `build.gradle*`, `libs.versions.toml` | `./gradlew dependencyUpdates` only if the project has the versions plugin; otherwise read the catalog and use `versions.py` | Edit the version catalog or build file; refresh `gradle.lockfile` with `--write-locks` if used | `./gradlew dependencyInsight --dependency name` |
| Cargo (`cargo`) | `Cargo.lock` | `cargo update --dry-run --verbose`, `cargo audit` if installed | `cargo update -p crate --precise VERSION`, or edit `Cargo.toml` for a major | `cargo tree -i crate` |
| NuGet (`nuget`) | `*.csproj`, `packages.lock.json`, `Directory.Packages.props` | `dotnet list package --outdated`, `dotnet list package --vulnerable --include-transitive` | `dotnet add package Name --version VERSION`, or edit central package versions | `dotnet nuget why` (SDK 8.0.4xx and later) |
| Bundler (`rubygems`) | `Gemfile.lock` | `bundle outdated`, `bundle audit` if installed | `bundle update gem --conservative` | `bundle exec gem dependency gem --reverse-dependencies` |

After every add, up or update, read the lockfile and check it resolves the **planned** version. A range such as `^1.20.0` can resolve to a newer release inside the cooldown. Use an exact version in the command (`pkg@1.20.0`), then restore the project's range style only if the lockfile keeps the planned version; when finishing a bot's pull request, start from the bot's lockfile.

Never use `npm audit fix --force`, `--legacy-peer-deps`, `--force` installs or similar commands that resolve conflicts by ignoring them. A peer conflict is information: upgrade the coupled package too, or defer.

Runtimes and tools also live outside manifests: `engines`, version files, Dockerfile `FROM` lines, CI setup steps such as `actions/setup-node` and `setup-python`, and `.github/workflows/*.yml` matrix values. Changing CI configuration or workflow files needs the owner's approval.
