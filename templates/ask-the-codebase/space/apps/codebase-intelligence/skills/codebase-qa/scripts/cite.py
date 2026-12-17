"""Check a line anchor in a Ren GitHub archive without emitting source or reading Git configuration."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote


def citation(args):
    root = args.root.resolve(strict=True)
    if len(root.parts) < 6 or root.parts[-5:-3] != ('references', 'github.com'):
        raise SystemExit('Use a native GitHub reference or verify the citation directly.')
    owner, repo, prefix = root.parts[-3:]
    if not re.fullmatch(r'[0-9a-f]{12}', prefix):
        raise SystemExit('Cannot determine the snapshot revision.')
    if args.commit is not None and not re.fullmatch(prefix + r'[0-9a-f]{28}', args.commit):
        raise SystemExit('The full commit must match the observed snapshot.')
    if not args.anchor.strip() or not 1 <= args.start <= args.end:
        raise SystemExit('Supply a literal anchor and a positive, ordered line range.')

    path = root
    for part in args.path.split('/'):
        lower = part.lower()
        if (part in ('', '.', '..', '.git') or '\\' in part or not part.isprintable()
                or lower == '.env' or lower.startswith('.env.') or lower.endswith(('.env', '.key', '.pem'))):
            raise SystemExit('Use a non-sensitive repository-relative file.')
        path /= part
        if path.is_symlink():
            raise SystemExit('Cannot cite a symbolic link.')
    if not path.is_file():
        raise SystemExit('Expected a regular source file.')

    found = False
    with path.open(encoding='utf-8', newline='\n') as source:
        for number, line in enumerate(source, 1):
            if '\x00' in line:
                raise SystemExit('Expected a text file.')
            if number >= args.start and args.anchor in line:
                found = True
            if number == args.end:
                break
        else:
            raise SystemExit('The requested range extends beyond the file.')
    if not found:
        raise SystemExit('Anchor not found in the cited range. Recheck the source.')

    project = f'{owner}/{repo}'
    # GitHub resolves the 12-digit snapshot prefix in a blob URL, so the link stays pinned without the full commit.
    revision = args.commit or prefix
    lines = f'L{args.start}' if args.start == args.end else f'L{args.start}-L{args.end}'
    url = f'https://github.com/{quote(project)}/blob/{revision}/{quote(args.path)}#{lines}'
    return dict(repository=project, revision=revision, path=args.path,
                start=args.start, end=args.end, url=url)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--path', required=True)
parser.add_argument('--start', type=int, required=True)
parser.add_argument('--end', type=int, required=True)
parser.add_argument('--anchor', required=True)
parser.add_argument('--commit')
try:
    print(json.dumps(citation(parser.parse_args())))
except (OSError, UnicodeError, RuntimeError):
    raise SystemExit('Cannot read this reference as UTF-8 text.') from None
