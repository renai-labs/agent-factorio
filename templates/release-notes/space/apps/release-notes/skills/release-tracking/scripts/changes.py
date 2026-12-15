"""Read a pinned Git range for release notes. Never run repository code or update refs."""

import argparse
import json
import os
import re
import subprocess
from pathlib import Path


def compare(repo, base, head):
    def git(*args):
        return subprocess.check_output(
            ['git', '--no-replace-objects', '-C', repo, *args], stderr=subprocess.DEVNULL,
            env={'PATH': os.environ.get('PATH', os.defpath), 'GIT_TERMINAL_PROMPT': '0',
                 'GIT_NO_LAZY_FETCH': '1', 'GIT_ALLOW_PROTOCOL': '', 'GIT_CONFIG_NOSYSTEM': '1'},
            timeout=60,
        ).decode('utf-8', 'replace')

    for sha in ([base, head] if base is not None else [head]):
        if not re.fullmatch('[0-9a-f]{40}(?:[0-9a-f]{24})?', sha) or git('rev-parse', '--verify', sha + '^{commit}').strip() != sha:
            raise ValueError('Use a full, available commit ID for each endpoint.')
    if git('rev-parse', '--is-shallow-repository').strip() != 'false':
        raise ValueError('Shallow history; compare the complete range at the provider.')
    if base and git('merge-base', base, head).strip() != base:
        raise ValueError('The baseline is not an ancestor of the release.')

    span = f'{base}..{head}' if base else head
    raw = git('log', '--reverse', '--topo-order', '--no-notes', '--no-show-signature',
              '-z', '--format=%H%x00%P%x00%s%x00%b', span, '--')
    fields = raw.split('\0')[:-1]
    if len(fields) % 4:
        raise ValueError('Incomplete Git output.')
    commits = []
    for i in range(0, len(fields), 4):
        sha, parents, subject, body = fields[i:i+4]
        row = {'sha': sha, 'parents': parents.split(), 'subject': subject}
        # These are clues to inspect, not proof that a change is identical or cancelled.
        for key, pattern in [('reverts', r'^This reverts commit ([0-9a-f]{40,64})[.,]'),
                             ('cherry_pick_of', r'^\(cherry picked from commit ([0-9a-f]{40,64})\)')]:
            match = re.search(pattern, body, re.MULTILINE)
            if match:
                row[key] = match[1]
        commits.append(row)
    changed = git('rev-parse', base + '^{tree}') != git('rev-parse', head + '^{tree}') if base else True
    return {'status': 'complete', 'base': base, 'head': head, 'tree_changed': changed, 'commits': commits}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    start = parser.add_mutually_exclusive_group(required=True)
    start.add_argument('--base')
    start.add_argument('--first', action='store_true')
    parser.add_argument('--head', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.repo, args.base, args.head)))
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        reason = str(error) if isinstance(error, ValueError) else 'Could not read a complete, related Git history.'
        print(json.dumps({'status': 'incomplete', 'reason': reason}))
        raise SystemExit(1)
