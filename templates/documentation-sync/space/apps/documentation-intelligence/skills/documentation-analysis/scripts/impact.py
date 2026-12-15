"""Find candidate docs in a pinned Git comparison. No checkout, network access or writes."""

import argparse
from collections import defaultdict
import csv
import json
import os
from pathlib import Path
import re
import subprocess


EXTENSIONS = ('.md', '.mdx', '.markdown', '.rst', '.adoc')


def alias(value):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', value):
        raise ValueError('Use a short lowercase repository or destination alias.')
    return value


def mappings(path, source):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != ['source', 'path', 'target', 'document']:
            raise ValueError('Expected source,path,target,document in the map.')
        for row in reader:
            if None in row or None in row.values():
                raise ValueError('Malformed map row.')
            if alias(row['source']) != source:
                continue
            for field in ('path', 'document'):
                name = row[field]
                if field == 'path':
                    name = name.removesuffix('/')
                if (any(part in ('', '.', '..') for part in name.split('/')) or
                        re.search(r'[:\\\x00-\x1f]', name) or name.startswith(('-', '=', '+', '@'))):
                    raise ValueError('Use repository-relative paths or opaque document IDs.')
            yield row['path'], alias(row['target']), row['document']


def scan(args):
    def git(*command, patterns=None):
        result = subprocess.run(
            ['git', '--no-replace-objects', '-C', args.repo, *command], input=patterns,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60,
            env={'PATH': os.environ.get('PATH', os.defpath), 'GIT_CONFIG_NOSYSTEM': '1',
                 'GIT_NO_LAZY_FETCH': '1', 'GIT_TERMINAL_PROMPT': '0', 'GIT_ALLOW_PROTOCOL': ''},
        )
        if patterns is not None and result.returncode == 1:  # git grep found no matches
            return b''
        result.check_returncode()
        return result.stdout

    source = alias(args.source)
    for sha in (args.base, args.head):
        if not re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', sha) or git('cat-file', '-t', sha).strip() != b'commit':
            raise ValueError('Use complete, available Git commit IDs.')
    if git('rev-parse', '--is-shallow-repository').strip() != b'false':
        raise ValueError('Use a complete checkout or provider comparison.')
    git('merge-base', '--is-ancestor', args.base, args.head)
    raw = git('diff', '--no-ext-diff', '--no-textconv', '--find-renames', '--name-status', '-z',
              args.base, args.head, '--').decode('utf-8')
    fields = iter(raw.split('\0')[:-1])
    changes = []
    paths = set()
    candidates = defaultdict(set)
    for status in fields:
        old = next(fields) if status.startswith('R') else None
        path = next(fields)
        change = {'status': status[0], 'path': path}
        if old:
            change['from'] = old
            paths.add(old)
        changes.append(change)
        paths.add(path)
        if path.lower().endswith(EXTENSIONS):
            candidates[source, path].add('changed')

    if args.map:
        for prefix, target, document in mappings(args.map, source):
            matched = any(p.startswith(prefix) for p in paths) if prefix.endswith('/') else prefix in paths
            if matched:
                candidates[target, document].add('map:' + prefix)

    # Paths are literal patterns, never command options. Read committed docs, not the working tree.
    needles = {p.encode(): p for p in paths if '\n' not in p and '\r' not in p}
    if needles:
        hits = git('grep', '--no-textconv', '--no-color', '-I', '-z', '-F', '-f', '-', args.head, '--',
                   *(':(icase)*' + ext for ext in EXTENSIONS), patterns=b'\n'.join(sorted(needles)) + b'\n')
        offset = 0
        while offset < len(hits):
            split = hits.index(b'\0', offset)
            end = hits.index(b'\n', split)
            filename = hits[offset:split]
            line = hits[split + 1:end]
            offset = end + 1
            if not filename.startswith(args.head.encode() + b':'):
                raise ValueError('Unexpected reference output.')
            doc = filename[len(args.head) + 1:].decode('utf-8')
            for needle, path in needles.items():
                if needle in line:
                    candidates[source, doc].add('reference:' + path)
    return dict(status='complete', base=args.base, head=args.head, changes=changes,
                candidates=[dict(target=target, document=doc, reasons=sorted(reasons))
                            for (target, doc), reasons in sorted(candidates.items())])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--source', required=True)
    parser.add_argument('--base', required=True)
    parser.add_argument('--head', required=True)
    parser.add_argument('--map', type=Path)
    try:
        print(json.dumps(scan(parser.parse_args())))
    except (OSError, subprocess.SubprocessError, ValueError, csv.Error, StopIteration) as error:
        reason = str(error) if isinstance(error, ValueError) else 'Unable to compare the complete related history and map.'
        print(json.dumps(dict(status='incomplete', reason=reason)))
        raise SystemExit(1)
