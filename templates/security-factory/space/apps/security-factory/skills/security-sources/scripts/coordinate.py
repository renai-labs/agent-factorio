"""Collect approved report inputs in parallel. The Ren lead owns tasks and checkpoints."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatchcase
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.request import urlopen


KEV = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
SHA = re.compile(r'[0-9a-f]{40}(?:[0-9a-f]{24})?')


def git(repo, *args):
    return subprocess.check_output(['git', '-C', repo['checkout'], *args], timeout=45,
                                   stderr=subprocess.DEVNULL, env={
                                       'PATH': os.environ.get('PATH', os.defpath), 'GIT_TERMINAL_PROMPT': '0'})


def changed(repo, previous):
    sha = repo['sha']
    if not previous or not SHA.fullmatch(previous):
        return None
    try:
        git(repo, 'merge-base', '--is-ancestor', previous, sha)
    except subprocess.CalledProcessError:
        return None
    # Include both paths of renames and deleted files so existing evidence is reconsidered.
    raw = git(repo, 'diff', '--no-ext-diff', '--no-renames', '--name-only', '-z', previous, sha, '--')
    return [os.fsdecode(p) for p in raw.split(b'\0') if p]


def changes(repo):
    sha = repo['sha']
    if not SHA.fullmatch(sha) or git(repo, 'rev-parse', '--verify', sha + '^{commit}').decode().strip() != sha:
        raise ValueError('Invalid revision')
    paths = changed(repo, repo.get('previous'))
    model_paths = paths if repo.get('model_sha') == repo.get('previous') else changed(repo, repo.get('model_sha'))
    patterns = repo.get('watch', [])
    hits = [path for path in model_paths or [] if any(fnmatchcase(path, pat) for pat in patterns)]
    # Unknown history requires full reconciliation, never an empty change set.
    return {'status': 'complete', 'mode': 'full' if paths is None else 'incremental',
            'changed': paths, 'model_review': model_paths is None or not patterns or bool(hits),
            'model_changes': hits}


def kev():
    # No repo, package, CVE or customer identifiers go to CISA.
    with urlopen(KEV, timeout=15) as response:
        feed = json.load(response)
    items = feed['vulnerabilities']
    if not items or len(items) != feed['count']:
        raise ValueError('Incomplete KEV feed')
    return {'status': 'complete', 'as_of': feed['dateReleased'], 'ids': {v['cveID'] for v in items}}


def read_report(command, source, key=None):
    env = {k: os.environ[k] for k in ('HOME', 'PATH', 'HTTPS_PROXY', 'NO_PROXY', 'SSL_CERT_FILE', 'SSL_CERT_DIR')
           if k in os.environ}
    if key:
        prefix = {'semgrep': 'SEMGREP_APP_TOKEN__', 'snyk': 'SNYK_TOKEN__'}[source]
        if not re.fullmatch(prefix + r'[A-Z0-9_]+', key):
            raise ValueError('Incorrect profile')
        if key in os.environ:
            env[key] = os.environ[key]
    proc = subprocess.run(command, capture_output=True, env=env, stdin=subprocess.DEVNULL, timeout=155)
    data = json.loads(proc.stdout)
    if (not isinstance(data, dict) or data.get('source') != source or not isinstance(data.get('findings'), list)
            or not all(isinstance(row, dict) and isinstance(row.get('advisories', []), list)
                       and all(isinstance(item, str) for item in row.get('advisories', [])) for row in data['findings'])
            or data.get('status') not in ('complete', 'partial', 'not_checked')
            or (proc.returncode != 0 and data['status'] == 'complete')):
        raise ValueError('Invalid reader output')
    return data


def lockfile(repo, manifest, reader):
    path = Path(manifest)
    if (path.is_absolute() or '..' in path.parts or str(path) != manifest or manifest.startswith('-')
            or not SHA.fullmatch(repo['sha'])):
        raise ValueError('Invalid manifest')
    entry = git(repo, '--literal-pathspecs', 'ls-tree', '-z', repo['sha'], '--', manifest)
    if not entry.startswith((b'100644 blob ', b'100755 blob ')):
        raise ValueError('Expected a tracked file')
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git(repo, 'cat-file', 'blob', repo['sha'] + ':' + manifest))
        data = read_report([sys.executable, '-I', reader, folder, manifest], 'osv')
    if data['status'] == 'complete' and (set(data['checked']) != {manifest} or data['not_checked']):
        raise ValueError('Incomplete manifest coverage')
    return data


def collect(repo, kind, spec, readers):
    if kind == 'revision':
        return changes(repo)
    if kind == 'osv':
        return lockfile(repo, spec, readers.osv)
    if kind == 'deepsec':
        mode = {'data': '--data', 'json': '--json'}[spec['type']]
        node = Path.home() / '.local/share/ren-deepsec/2.3.16-node26.15.0/bin/node'
        return read_report([node, readers.deepsec, spec['project'], mode, spec['path']], kind)
    command = [sys.executable, '-I', getattr(readers, kind), '--token-env', spec['key']]
    if kind == 'snyk':
        command.extend(['--org', spec['org'], '--region', spec['region'], '--project', spec['project']])
    elif kind == 'semgrep':
        command.extend(['--deployment', spec['deployment'], '--repo', spec['repo'], '--product', spec['product']])
        if spec.get('ref'):
            command.extend(['--ref', spec['ref']])
    return read_report(command, kind, spec['key'])


def attempt(fn, *args):
    try:
        return fn(*args)
    except (OSError, HTTPException, ValueError, TypeError, AttributeError, KeyError, subprocess.SubprocessError):
        return {'status': 'not_checked', 'error': 'Reader failed, input missing or scope invalid'}


def coordinate(plan, readers):
    result = {}
    jobs = {}
    scopes = set()
    if not plan['repositories']:
        raise ValueError('No approved repositories')
    for repo in plan['repositories']:
        scope = (repo['repository'], repo['branch'])
        if not all(scope) or scope in scopes or not re.fullmatch('[a-z0-9-]+', repo['alias']) or repo['alias'] in result:
            raise ValueError('Use distinct aliases and repository/branch pairs')
        scopes.add(scope)
        result[repo['alias']] = {'repository': repo['repository'], 'branch': repo['branch'],
                                 'sha': repo.get('sha'), 'sources': {}}
    with ThreadPoolExecutor(max_workers=readers.workers) as pool:
        feed = pool.submit(attempt, kev) if plan.get('kev') is True else None
        for repo in plan['repositories']:
            alias = repo['alias']
            inputs = [('revision', None)] if repo.get('checkout') or repo.get('sha') else []
            inputs.extend(('osv', path) for path in dict.fromkeys(repo.get('manifests', [])))
            for kind in ('deepsec', 'snyk', 'semgrep'):
                inputs.extend((kind, spec) for spec in repo.get(kind, []))
            for index, (kind, spec) in enumerate(inputs):
                label = f'osv:{spec}' if kind == 'osv' else f'{kind}:{index}'
                jobs[alias, label] = pool.submit(attempt, collect, repo, kind, spec, readers)
        intel = feed.result() if feed else {'status': 'off'}
        ids = intel.pop('ids', set())
        if intel['status'] == 'complete':
            intel['additional_matches'] = sorted(ids.intersection(plan.get('advisories', [])))
        for (alias, label), future in jobs.items():
            data = future.result()
            if intel['status'] == 'complete':
                for row in data.get('findings', []):
                    row['kev_matches'] = sorted(ids.intersection(row.get('advisories', [])))
            result[alias]['sources'][label] = data
    for repo in result.values():
        # The revision comparison is metadata, not a checked security source.
        states = [item['status'] for key, item in repo['sources'].items() if not key.startswith('revision:')]
        revision = repo['sources'].get('revision:0', {})
        if not states or all(state == 'not_checked' for state in states):
            repo['status'] = 'not_checked'
        elif revision.get('status') == 'not_checked' or intel['status'] == 'not_checked':
            repo['status'] = 'partial'
        else:
            repo['status'] = 'complete' if all(state == 'complete' for state in states) else 'partial'
    return {'kev': intel, 'repositories': result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=4)
    for name in ('osv', 'deepsec', 'snyk', 'semgrep'):
        parser.add_argument('--' + name, type=Path, help='Absolute path from the installed registry skill')
    args = parser.parse_args()
    for name in ('osv', 'deepsec', 'snyk', 'semgrep'):
        reader = getattr(args, name)
        if reader and not reader.is_absolute():
            parser.error('Use the installed registry skill absolute path')
    try:
        report = coordinate(json.load(sys.stdin), args)
    except (KeyError, ValueError, TypeError, AttributeError):
        parser.error('Invalid review plan; check repository aliases, branches and inputs')
    print(json.dumps(report))
    if any(repo['status'] != 'complete' for repo in report['repositories'].values()):
        raise SystemExit(1)
