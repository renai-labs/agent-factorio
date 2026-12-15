#!/usr/bin/env bash
# Run one local agent-browser action. Use the same unique session until close.
set -euo pipefail

reject() {
  echo 'Use a triage- session, a loopback app URL and a supported local action. See local-browser.md.' >&2
  exit 2
}

[[ ${1:-} =~ ^triage-[a-z0-9-]{6,40}$ ]] || reject
session=$1
shift

# Only allow the documented per-action flags. Never forward driver, attach or profile overrides.
case ${1:-} in
  open)
    [[ $# == 2 && $2 =~ ^https?://(127\.0\.0\.1|localhost):([1-9][0-9]{0,4})(/[^[:space:]]*)?$ ]] || reject
    (( BASH_REMATCH[2] <= 65535 )) || reject
    ;;
  snapshot) [[ $# == 1 || ( $# == 2 && $2 == -i ) ]] || reject ;;
  network) [[ ${2:-} == requests && ( $# == 2 || ( $# == 4 && $3 == --type && $4 == xhr,fetch ) ) ]] || reject ;;
  record) [[ ( $# == 2 && $2 == stop ) || ( $# == 3 && $2 == start && $3 != -* ) ]] || reject ;;
  close|console|errors) [[ $# == 1 ]] || reject ;;
  set) [[ $# == 4 && $2 == viewport && $3 =~ ^[0-9]+$ && $4 =~ ^[0-9]+$ ]] || reject ;;
  click|check|uncheck|press|wait|scroll|screenshot|fill|select|upload)
    for arg in "$@"; do [[ $arg != -* ]] || reject; done
    ;;
  *) reject ;;
esac

# Avoid project config discovery and inherited cloud, CDP, proxy and saved-session settings.
config=$(mktemp)
trap 'rm -f -- "$config"' EXIT
printf '{}\n' > "$config"
env -i HOME="$HOME" PATH="$PATH" agent-browser --config "$config" --session "$session" \
  --allowed-domains localhost,127.0.0.1 "$@"
