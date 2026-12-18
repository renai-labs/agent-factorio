"""Find the newer versions of one package, their age, kind and advisories, and the chain of majors to cross.

Usage: python3 -I versions.py --system npm --name next --current 15.5.2 [--cooldown 7] [--pre]

Systems: npm, pypi, go, maven, cargo, nuget, rubygems. Reads the public deps.dev API, so no credentials.
Prints JSON. A version without a publish date has unknown age; never treat it as past the cooldown.
"""

import argparse
from datetime import datetime, timezone
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

SYSTEMS = {'npm', 'pypi', 'go', 'maven', 'cargo', 'nuget', 'rubygems'}
BASE = os.environ.get('DEPS_DEV_URL', 'https://api.deps.dev/v3')
# Pre-releases across ecosystems: npm/Cargo/NuGet "-beta.1", Python "rc1", "a1", ".dev0", Maven "-M2", "SNAPSHOT",
# Go pseudo-versions "v0.0.0-2014…". Maven's ".RELEASE" and ".Final" and Python's ".post1" are releases.
PRE = re.compile(r'(?i)(-|\.dev\d*|(?<=\d)(a|b|rc|c)\d*$|(?<=\d)\.?(a|b|rc)\d+|alpha|beta|canary|nightly|snapshot|'
                 r'preview|insiders|experimental|milestone|\.m\d+|\bpre\b|\.cr\d*)')


def fetch(path):
    request = Request(f'{BASE}/{path}', headers={'Accept': 'application/json', 'User-Agent': 'ren-upgrades'})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def prerelease(version):
    core = version.split('+', 1)[0]
    return bool(PRE.search(core.lstrip('vV')))


def key(version):
    """Numeric release components for ordering, such as 1.0.0.RELEASE -> (1, 0, 0)."""
    core = re.split(r'[-+]', version.lstrip('vV'), maxsplit=1)[0]
    numbers = [int(part) for part in re.findall(r'\d+', core)[:4]]
    return tuple(numbers + [0] * (4 - len(numbers)))


def kind(current, target):
    a, b = key(current), key(target)
    # Before 1.0, semantic versioning treats each minor as breaking.
    if a[0] != b[0] or (a[0] == 0 and a[1] != b[1]):
        return 'major'
    return 'minor' if a[1] != b[1] else 'patch'


def age(published, now):
    if not published:
        return None
    when = datetime.fromisoformat(published.replace('Z', '+00:00'))
    return round((now - when).total_seconds() / 86400, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--system', required=True, choices=sorted(SYSTEMS))
    parser.add_argument('--name', required=True)
    parser.add_argument('--current', required=True, help='The version the project resolves today, from its lockfile')
    parser.add_argument('--cooldown', type=float, default=7, help='Days a release must age before it is eligible')
    parser.add_argument('--pre', action='store_true', help='Include pre-releases')
    args = parser.parse_args()
    if len(args.name) > 300 or not re.fullmatch(r'[\w@./:~+-]+', args.name) or not re.fullmatch(r'[\w.+~-]+', args.current):
        sys.exit('Invalid package name or version')
    package = f'systems/{args.system}/packages/{quote(args.name, safe="")}'
    now = datetime.now(timezone.utc)
    try:
        listing = fetch(package)
        try:
            installed = fetch(f'{package}/versions/{quote(args.current, safe="")}')
        except HTTPError as error:
            if error.code != 404:
                raise
            installed = {}
    except HTTPError as error:
        sys.exit(f'deps.dev returned HTTP {error.code} for {args.system}/{args.name}. Check the system and exact name.')
    except (URLError, OSError, ValueError) as error:
        sys.exit(f'deps.dev could not be read: {error}')

    versions = [entry for entry in listing.get('versions', []) if entry.get('versionKey', {}).get('version')]
    default = next((entry['versionKey']['version'] for entry in versions if entry.get('isDefault')), None)
    newer = []
    for entry in versions:
        version = entry['versionKey']['version']
        if key(version) <= key(args.current) or version == args.current:
            continue
        if prerelease(version) and not args.pre:
            continue
        days = age(entry.get('publishedAt'), now)
        newer.append({
            'version': version, 'kind': kind(args.current, version), 'publishedAt': entry.get('publishedAt'),
            'ageDays': days, 'deprecated': bool(entry.get('isDeprecated')),
            'eligible': days is not None and days >= args.cooldown and not entry.get('isDeprecated'),
        })
    newer.sort(key=lambda item: key(item['version']))

    target = next((item['version'] for item in reversed(newer) if item['eligible']), None)
    # Candidate stops: the newest eligible release of each major between current and target. All 0.x releases form one
    # group, because fast-moving 0.x packages would otherwise give dozens of stops; the migration guide decides which
    # stops are required. breakingSteps still counts every major and 0.x minor crossed.
    chain = {}
    for item in newer:
        if item['eligible']:
            chain[key(item['version'])[0]] = item['version']
    crossed = {key(item['version'])[:2] if key(item['version'])[0] == 0 else key(item['version'])[:1]
               for item in newer if target and key(item['version']) <= key(target)}
    crossed.discard(key(args.current)[:2] if key(args.current)[0] == 0 else key(args.current)[:1])
    details = {}
    for version in {target, default} - {None}:
        try:
            details[version] = fetch(f'{package}/versions/{quote(version, safe="")}')
        except (HTTPError, URLError, OSError, ValueError):
            details[version] = {}
    source = installed if installed.get('links') else details.get(default, {})
    links = {link['label']: link['url'] for link in source.get('links', []) if link.get('label') and link.get('url')}
    report = {
        'system': args.system, 'name': args.name, 'current': args.current, 'currentKnown': bool(installed),
        'currentAdvisories': [item['id'] for item in installed.get('advisoryKeys', [])],
        'currentDeprecated': bool(installed.get('isDeprecated')), 'registryDefault': default,
        'latestEligible': target,
        'targetAdvisories': [item['id'] for item in details.get(target, {}).get('advisoryKeys', [])],
        'majorChain': [chain[group] for group in sorted(chain)], 'breakingSteps': len(crossed), 'links': links,
        'cooldownDays': args.cooldown, 'newer': newer[-60:], 'newerTotal': len(newer),
    }
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
