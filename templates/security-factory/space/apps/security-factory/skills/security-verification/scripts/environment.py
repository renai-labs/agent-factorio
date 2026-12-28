"""Infer how to set up and start the app from one trusted revision. Never executes anything."""

import argparse
import json
import os
import re
import shlex
import subprocess
from pathlib import Path

MAX_READ = 256 * 1024
WATCH_HINT = re.compile(r'watch|--inspect|nodemon|hot reload|live reload', re.IGNORECASE)
ENV_NAME = re.compile(r'^[A-Z_][A-Z0-9_]*$')
LOCKFILES = ('package-lock.json', 'pnpm-lock.yaml', 'yarn.lock', 'bun.lockb')


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], timeout=30,
                                   stderr=subprocess.DEVNULL, env={
                                       'PATH': os.environ.get('PATH', os.defpath), 'GIT_TERMINAL_PROMPT': '0'})


def head(repo):
    return git(repo, 'rev-parse', 'HEAD').decode().strip()


def read(root, relative):
    path = root / relative
    if not path.is_file() or path.stat().st_size > MAX_READ:
        return None
    try:
        return path.read_text('utf8', errors='replace')[:MAX_READ]
    except OSError:
        return None


def existing(root, *names):
    return next((name for name in names if (root / name).is_file()), None)


def from_package_json(root):
    raw = read(root, 'package.json')
    if raw is None:
        return {}
    try:
        manifest = json.loads(raw)
    except json.JSONDecodeError:
        return {'sources': ['package.json'], 'gaps': ['package.json did not parse']}
    scripts = manifest.get('scripts') or {}
    sources, setup, start, gaps = ['package.json'], [], None, []
    manager = manifest.get('packageManager')
    if manager and isinstance(manager, str) and len(manager) <= 80:
        core = shlex.split(manager.split('#')[0].strip())
        install = {'npm': ['npm', 'ci'], 'pnpm': ['pnpm', 'install', '--frozen-lockfile'],
                   'yarn': ['yarn', 'install', '--immutable'], 'bun': ['bun', 'install', '--frozen-lockfile']}
        tool = core[0].split('@')[0] if core else None
        if tool in install and (root / next((name for name in LOCKFILES if (root / name).is_file()), 'x')):
            setup.append({'run': install[tool], 'inferred': True, 'source': 'packageManager'})
    for name in ('start', 'serve'):
        candidate = scripts.get(name)
        if isinstance(candidate, str) and candidate.strip():
            argv = shlex.split(candidate)
            if argv and len(candidate) <= 300:
                start = {'run': argv, 'inferred': True, 'source': f'package.json:scripts.{name}',
                         'watch': bool(WATCH_HINT.search(candidate))}
            break
    for name, value in scripts.items():
        if isinstance(value, str) and 'test' in name and name != 'pretest' and len(value) <= 300:
            setup.append({'run': shlex.split(value), 'inferred': True, 'source': f'package.json:scripts.{name}'})
            break
    if start is None:
        gaps.append('No start or serve script in package.json')
    for container in ('.env.example', '.env.sample'):
        raw = read(root, container)
        if raw is not None:
            names = sorted({line.split('=', 1)[0].strip() for line in raw.splitlines()
                            if re.match(r'^[A-Za-z_][A-Za-z0-9_]*\s*=', line)})
            return {'sources': sources + [container], 'setup': setup, 'start': start, 'gaps': gaps,
                    'envVarNames': [name for name in names if ENV_NAME.match(name)][:40]}
    return {'sources': sources, 'setup': setup, 'start': start, 'gaps': gaps, 'envVarNames': []}


def from_compose(root):
    name = existing(root, 'docker-compose.yml', 'docker-compose.yaml', 'compose.yml', 'compose.yaml')
    if name is None:
        return {}
    raw = read(root, name) or ''
    ports, services = [], re.findall(r'^\s{2}([A-Za-z0-9._-]+):\s*$', raw, re.MULTILINE)
    for port in re.findall(r'-\s*["\']?(\d{2,5}):\d{2,5}', raw)[:10]:
        if port.isdigit():
            ports.append(int(port))
    health = re.findall(r'test:\s*\[?\s*["\']?CMD[^,]*,[^]]*?(https?://[^\s"\']+)', raw)
    return {'sources': [name], 'ports': ports, 'services': services[:10],
            'healthEndpoints': health[:5], 'inferred': True}


def from_dockerfile(root):
    raw = read(root, 'Dockerfile') or read(root, 'Dockerfile.web')
    if raw is None:
        return {}
    exposed = [int(port) for port in re.findall(r'^EXPOSE\s+(\d{2,5})', raw, re.MULTILINE)[:10] if port.isdigit()]
    names = [name.strip() for name in re.findall(r'^ENV\s+([A-Za-z_][A-Za-z0-9_]*)', raw, re.MULTILINE) if ENV_NAME.match(name.strip())]
    return {'sources': ['Dockerfile'], 'ports': exposed, 'envVarNames': names[:20], 'inferred': True}


def from_procfile(root):
    raw = read(root, 'Procfile')
    if raw is None:
        return {}
    match = re.search(r'^web\s*:\s*(.+)$', raw, re.MULTILINE)
    if not match or len(match.group(1)) > 300:
        return {'sources': ['Procfile'], 'gaps': ['Procfile has no web entry']}
    try:
        argv = shlex.split(match.group(1))
    except ValueError:
        return {'sources': ['Procfile'], 'gaps': ['Procfile web entry did not parse']}
    return {'sources': ['Procfile'], 'start': {'run': argv, 'inferred': True, 'source': 'Procfile:web'}, 'inferred': True}


def from_readme(root):
    raw = read(root, 'README.md') or read(root, 'readme.md')
    if raw is None:
        return {}
    health = re.findall(r'https?://(?:localhost|127\.0\.0\.1):\d{2,5}(/\w[\w/-]*)', raw)[:5]
    return {'sources': ['README.md'], 'healthEndpoints': health}


def merge(parts):
    plan = {'schema': 'ren-security-env/1', 'status': 'unavailable', 'sources': [], 'setup': [], 'start': None,
            'ports': [], 'services': [], 'healthEndpoints': [], 'envVarNames': [], 'gaps': [], 'inferred': True}
    seen = set()
    for part in parts:
        for source in part.pop('sources', []):
            if source not in seen:
                seen.add(source)
                plan['sources'].append(source)
        start = part.pop('start', None)
        if start and plan['start'] is None:
            plan['start'] = start
        for key in ('setup', 'ports', 'services', 'healthEndpoints', 'envVarNames', 'gaps'):
            plan[key].extend(part.pop(key, []))
        plan.update({key: value for key, value in part.items() if value is not None})
    plan['ports'] = sorted({port for port in plan['ports'] if isinstance(port, int) and 1 <= port <= 65535})
    plan['healthEndpoints'] = list(dict.fromkeys(plan['healthEndpoints']))[:5]
    plan['envVarNames'] = list(dict.fromkeys(plan['envVarNames']))[:40]
    if plan['start'] and plan['ports']:
        plan['status'] = 'complete'
        plan['confidence'] = 'medium' if plan['start'].get('inferred') else 'low'
    elif plan['start'] or plan['ports']:
        plan['status'] = 'partial'
        if not plan['start']:
            plan['gaps'].append('No start command inferred; confirm how the app runs')
        if not plan['ports']:
            plan['gaps'].append('No port inferred; confirm the listen address')
    else:
        plan['status'] = 'unavailable'
        plan['gaps'].append('No manifest, container or Procfile signals found')
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--commit', help='Expected full revision of the checkout')
    args = parser.parse_args()
    if args.commit and not re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', args.commit):
        parser.error('Use a full Git revision')
    if not args.repo.is_dir():
        parser.error('Use an existing checkout directory')
    plan = merge([from_package_json(args.repo), from_compose(args.repo), from_dockerfile(args.repo),
                  from_procfile(args.repo), from_readme(args.repo)])
    try:
        revision = head(args.repo)
        plan['revision'] = revision
        if args.commit and revision != args.commit:
            parser.error('The checkout HEAD does not match the requested revision')
    except (subprocess.SubprocessError, OSError):
        plan['revision'] = None
        plan['gaps'].append('Revision unavailable')
    print(json.dumps(plan, indent=2))
    return 0 if plan['status'] != 'unavailable' else 1


if __name__ == '__main__':
    raise SystemExit(main())
