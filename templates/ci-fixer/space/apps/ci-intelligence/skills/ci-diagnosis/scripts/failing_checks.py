"""List the checks on a GitHub pull request or commit from every CI provider, and excerpt failed GitHub Actions logs.

Usage: python3 -I failing_checks.py --repo OWNER/REPO (--pr NUMBER | --ref SHA) [--logs] [--lines 120]

Reads check runs and commit statuses with the installation's `gh` access. A check from another provider
keeps its provider, link and parsed IDs so the agent can read it through that provider's app.
"""

import argparse
import json
import re
import subprocess
import sys
from urllib.parse import urlparse

FAILED = {'failure', 'timed_out', 'cancelled', 'action_required', 'startup_failure', 'stale', 'error'}
PASSED = {'success', 'neutral', 'skipped'}
PENDING = {'queued', 'in_progress', 'waiting', 'requested', 'pending'}

# Check-run apps and status hosts. Anything else is reported as `other` with its link.
APPS = {
    'github-actions': 'github-actions', 'circleci-checks': 'circleci', 'circleci': 'circleci',
    'buildkite': 'buildkite', 'azure-pipelines': 'azure-pipelines', 'gitlab': 'gitlab',
    'bitrise': 'bitrise', 'codemagic': 'codemagic', 'harness': 'harness', 'jenkins': 'jenkins',
    'travis-ci': 'travis', 'semaphoreci': 'semaphore', 'vercel': 'vercel', 'netlify': 'netlify',
    'trunk-io': 'trunk', 'codecov': 'codecov',
}
HOSTS = [
    (r'(^|\.)circleci\.com$', 'circleci'), (r'(^|\.)buildkite\.com$', 'buildkite'),
    (r'(^|\.)dev\.azure\.com$|\.visualstudio\.com$', 'azure-pipelines'), (r'(^|\.)gitlab\.', 'gitlab'),
    (r'(^|\.)bitrise\.io$', 'bitrise'), (r'(^|\.)codemagic\.io$', 'codemagic'), (r'(^|\.)harness\.io$', 'harness'),
    (r'(^|\.)travis-ci\.(com|org)$', 'travis'), (r'(^|\.)semaphoreci\.com$', 'semaphore'),
    (r'(^|\.)vercel\.com$', 'vercel'), (r'(^|\.)netlify\.(com|app)$', 'netlify'), (r'(^|\.)codecov\.io$', 'codecov'),
    (r'(^|\.)bitbucket\.org$', 'bitbucket'), (r'jenkins', 'jenkins'),
]

# Keep tokens that a log or a summary may still contain out of the agent's context.
SECRETS = [
    re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}'), re.compile(r'github_pat_[A-Za-z0-9_]{20,}'),
    re.compile(r'glpat-[A-Za-z0-9_-]{16,}'), re.compile(r'xox[abposr]-[A-Za-z0-9-]{10,}'),
    re.compile(r'(?:AKIA|ASIA)[A-Z0-9]{16}'), re.compile(r'sk-[A-Za-z0-9_-]{20,}'),
    re.compile(r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'),
    re.compile(r'(?i)(authorization:\s*(?:bearer|basic|token)\s+)\S+'),
    re.compile(r'(?i)((?:password|passwd|secret|token|api[_-]?key)\s*[=:]\s*)[^\s\'"]{6,}'),
    re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)'),
]
MARKERS = re.compile(r'##\[error\]|\berror\b|\bfail(ed|ure|ing)?\b|traceback|exception|assert|panic|fatal|'
                     r'timed? ?out|segmentation fault|killed|exit code [1-9]|ERR!', re.I)
STAMP = re.compile(r'^﻿?\d{4}-\d\d-\d\dT[\d:.]+Z ?')
ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')


def redact(text):
    for pattern in SECRETS:
        text = pattern.sub(lambda m: (m.group(1) if m.groups() and m.group(1) else '') + '[redacted]', text)
    return text


def gh(*args, text=True):
    result = subprocess.run(['gh', *args], capture_output=True, text=text)
    if result.returncode:
        message = result.stderr if text else result.stderr.decode(errors='replace')
        raise RuntimeError(message.strip()[:300] or 'gh failed')
    return result.stdout


def pages(path, key):
    out = gh('api', '--paginate', '-H', 'Accept: application/vnd.github+json', path, '--jq', f'.{key}[]')
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def provider(app, url):
    if app in APPS:
        return APPS[app]
    host = urlparse(url or '').hostname or ''
    for pattern, name in HOSTS:
        if re.search(pattern, host):
            return name
    return 'other'


def ids(name, url):
    """IDs a provider's app needs, parsed from the check link. Absent when the link has another shape."""
    path = urlparse(url or '').path
    patterns = {
        'github-actions': r'/actions/runs/(?P<run>\d+)(?:/job/(?P<job>\d+))?',
        'circleci': r'/pipelines/(?P<vcs>[^/]+)/(?P<org>[^/]+)/(?P<project>[^/]+)/(?P<pipeline>\d+)'
                    r'(?:/workflows/(?P<workflow>[0-9a-f-]{36}))?(?:/jobs/(?P<job>\d+))?',
        'buildkite': r'/(?P<org>[^/]+)/(?P<pipeline>[^/]+)/builds/(?P<build>\d+)',
        'azure-pipelines': r'/(?P<org>[^/]+)/(?P<project>[^/]+)/_build/results',
        'gitlab': r'/(?P<project>.+?)/-/(?:pipelines|jobs)/(?P<id>\d+)',
        'jenkins': r'/job/(?P<job>.+)/(?P<build>\d+)/?',
    }
    found = {}
    if name in patterns and (match := re.search(patterns[name], path)):
        found = {key: value for key, value in match.groupdict().items() if value}
        if name == 'jenkins':
            found['job'] = found['job'].replace('/job/', '/')
    if name == 'circleci' and not found and (match := re.search(
            r'/workflow/(?P<workflow>[0-9a-f-]{36})(?:/job/(?P<jobId>[0-9a-f-]{36}))?', path)):
        found = {key: value for key, value in match.groupdict().items() if value}
    if name == 'azure-pipelines' and (build := re.search(r'buildId=(\d+)', url or '')):
        found['buildId'] = build.group(1)
    if name == 'buildkite' and (job := re.search(r'#([0-9a-f-]{36})', url or '')):
        found['job'] = job.group(1)
    return found


def state_of(status, conclusion):
    value = (conclusion or status or '').lower()
    if value in FAILED:
        return 'failing'
    if value in PASSED:
        return 'passing'
    return 'pending' if value in PENDING or not conclusion else 'unknown'


def excerpt(log, lines):
    rows = [ANSI.sub('', STAMP.sub('', row)) for row in log.splitlines()]
    # Runner cleanup after the failed step only repeats git configuration.
    rows = rows[:next((i for i, row in enumerate(rows) if row.startswith('Post job cleanup.')), len(rows))]
    # GitHub ends a failed step with ##[error]; later steps such as artifact uploads can run anyway.
    failed = next((i for i, row in enumerate(rows) if row.startswith('##[error]')), None)
    if failed is not None:
        step = max((i for i in range(failed) if rows[i].startswith('##[group]Run ')), default=0)
        end = failed + 1
        while end < len(rows) and rows[end].startswith('##[error]'):
            end += 1
        body = rows[step:end]
        if len(body) <= lines:
            return '\n'.join(body)
        # The step's command, then the output that led to the error.
        head = body[:min(8, lines // 4)]
        return '\n'.join(head + ['…'] + body[-(lines - len(head)):])
    hits = [i for i, row in enumerate(rows) if MARKERS.search(row)]
    if not hits:
        return '\n'.join(rows[-lines:])
    # The first error is usually the cause; later ones are often its consequences.
    start = max(0, hits[0] - lines // 4)
    window = rows[start:start + lines // 2]
    tail = rows[-lines // 2:] if len(rows) > start + lines // 2 else []
    return '\n'.join(window + (['…'] if tail else []) + tail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, help='OWNER/REPO')
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument('--pr', type=int)
    target.add_argument('--ref')
    parser.add_argument('--logs', action='store_true', help='Excerpt failed GitHub Actions job logs')
    parser.add_argument('--lines', type=int, default=120)
    args = parser.parse_args()
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', args.repo):
        sys.exit('Use --repo OWNER/REPO')
    lines = min(max(args.lines, 20), 400)
    repo = args.repo
    report = {'repo': repo}
    try:
        if args.pr:
            pr = json.loads(gh('pr', 'view', str(args.pr), '-R', repo, '--json',
                               'number,url,state,isDraft,headRefOid,headRefName,baseRefName,isCrossRepository'))
            report['pr'] = pr
            sha = pr['headRefOid']
        else:
            if not re.fullmatch(r'[\w./-]+', args.ref):
                sys.exit('Invalid --ref')
            sha = gh('api', f'repos/{repo}/commits/{args.ref}', '--jq', '.sha').strip()
        report['sha'] = sha
        checks = []
        for run in pages(f'repos/{repo}/commits/{sha}/check-runs?per_page=100&filter=latest', 'check_runs'):
            app = (run.get('app') or {}).get('slug', '')
            url = run.get('details_url') or run.get('html_url') or ''
            name = provider(app, url)
            checks.append({
                'name': run['name'], 'kind': 'check_run', 'id': run['id'], 'provider': name, 'app': app,
                'state': state_of(run.get('status'), run.get('conclusion')), 'conclusion': run.get('conclusion'),
                'url': url, 'ids': ids(name, url), 'startedAt': run.get('started_at'),
                'completedAt': run.get('completed_at'),
                'summary': redact(((run.get('output') or {}).get('summary') or '')[:600]) or None,
                'annotations': (run.get('output') or {}).get('annotations_count', 0),
            })
        combined = json.loads(gh('api', f'repos/{repo}/commits/{sha}/status?per_page=100'))
        for status in combined.get('statuses', []):
            url = status.get('target_url') or ''
            name = provider('', url)
            checks.append({
                'name': status['context'], 'kind': 'status', 'id': status['id'], 'provider': name, 'app': None,
                'state': state_of(status.get('state'), status.get('state') if status.get('state') != 'pending' else None),
                'conclusion': status.get('state'), 'url': url, 'ids': ids(name, url),
                'startedAt': status.get('created_at'), 'completedAt': status.get('updated_at'),
                'summary': redact(status.get('description') or '') or None, 'annotations': 0,
            })
        for check in checks:
            if check['state'] == 'failing' and check['kind'] == 'check_run' and check['annotations']:
                notes = gh('api', f'repos/{repo}/check-runs/{check["id"]}/annotations?per_page=30')
                check['annotations'] = [
                    {key: note.get(key) for key in ('path', 'start_line', 'end_line', 'annotation_level', 'title')}
                    | {'message': redact((note.get('message') or '')[:400])}
                    for note in json.loads(notes)[:30]
                ]
            if args.logs and check['state'] == 'failing' and check['provider'] == 'github-actions' and check['ids'].get('job'):
                try:
                    log = gh('api', f'repos/{repo}/actions/jobs/{check["ids"]["job"]}/logs', text=False)
                    check['log'] = redact(excerpt(log.decode('utf-8', errors='replace'), lines))
                except RuntimeError as error:
                    check['log'] = None
                    check['logError'] = str(error)
        counts = {}
        for check in checks:
            counts[check['state']] = counts.get(check['state'], 0) + 1
        report['counts'] = counts
        report['providers'] = sorted({check['provider'] for check in checks})
        order = {'failing': 0, 'pending': 1, 'unknown': 2, 'passing': 3}
        report['checks'] = sorted(checks, key=lambda check: (order[check['state']], check['name']))
    except RuntimeError as error:
        sys.exit(f'GitHub read failed: {error}. Check the repository, installation access and the ref.')
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
