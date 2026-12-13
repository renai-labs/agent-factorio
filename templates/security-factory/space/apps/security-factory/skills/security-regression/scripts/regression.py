"""Compare ordinary tests on clean copies of one trusted Git revision. No repository writes."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile


def recipe(value):
    argv = json.loads(value)
    if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) and arg for arg in argv):
        raise argparse.ArgumentTypeError('Expected a nonempty JSON command array')
    return argv


def snapshot(repo, sha, root, env):
    git = ['git', '-C', str(repo)]
    actual = subprocess.check_output(git + ['rev-parse', '--verify', sha + '^{commit}'],
                                     env=env, stderr=subprocess.DEVNULL, timeout=30)
    if actual.decode().strip() != sha:
        raise ValueError('Revision mismatch')
    with tempfile.TemporaryFile() as archive:
        subprocess.run(git + ['archive', '--format=tar', sha], stdout=archive, env=env,
                       timeout=90, stderr=subprocess.DEVNULL, check=True)
        archive.seek(0)
        with tarfile.open(fileobj=archive) as tree:
            for member in tree:
                path = root / member.name
                if not path.resolve().is_relative_to(root) or '.git' in Path(member.name).parts:
                    raise ValueError('Invalid snapshot path')
                if member.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                elif member.isfile():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with tree.extractfile(member) as source, path.open('xb') as target:
                        shutil.copyfileobj(source, target)
                    path.chmod(0o755 if member.mode & 0o111 else 0o644)
                else:
                    raise ValueError('Unsupported snapshot entry')


def run(argv, cwd, env, seconds):
    # Stop child processes as well as the test runner on timeout or completion.
    try:
        with subprocess.Popen(argv, cwd=cwd, env=env, start_new_session=True,
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as child:
            try:
                code = child.wait(timeout=seconds)
                return {'status': 'passed' if code == 0 else 'failed', 'exit': code}
            except subprocess.TimeoutExpired:
                return {'status': 'timeout'}
            finally:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
    except OSError:
        return {'status': 'unavailable'}


def check(args, directory, env, patch):
    home = directory / 'home'
    home.mkdir(parents=True)
    root = directory / 'source'
    root.mkdir()
    env = {**env, 'HOME': str(home), 'TMPDIR': str(home)}
    snapshot(args.repo, args.commit, root, env)
    if patch is not None:
        subprocess.run(['git', 'apply', '--whitespace=error-all', '-'], input=patch, cwd=root,
                       env=env, check=True, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if any(path.is_symlink() for path in root.rglob('*')):
            raise ValueError('Unexpected link in candidate')
    result = {}
    if args.lockfile:
        proc = subprocess.run([sys.executable, '-I', args.osv_reader, '--inventory', root, *args.lockfile],
                              capture_output=True, timeout=args.timeout, cwd=directory,
                              env={**env, 'HOME': str(Path.home())})
        report = json.loads(proc.stdout)
        if proc.returncode or report.get('status') != 'complete' or set(report.get('inventory', {})) != set(args.lockfile):
            result['advisories'] = {'status': 'incomplete'}
        else:
            result['advisories'] = report
    if args.setup:
        result['setup'] = run(args.setup, root, env, args.timeout)
        if result['setup']['status'] != 'passed':
            return result
    result['test'] = run(args.test, root, env, args.timeout)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--test', type=recipe, required=True)
    parser.add_argument('--setup', type=recipe)
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--patch', action='store_true')
    parser.add_argument('--osv-reader', type=Path)
    parser.add_argument('--lockfile', action='append')
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', args.commit) or not 1 <= args.timeout <= 900:
        parser.error('Use a full Git revision and a timeout of 1–900 seconds')
    if bool(args.lockfile) != bool(args.osv_reader) or (args.osv_reader and not args.osv_reader.is_absolute()):
        parser.error('Supply the absolute OSV reader path and at least one lockfile together')
    result = {'commit': args.commit, 'status': 'not_checked'}
    env = {'PATH': os.environ.get('PATH', os.defpath), 'CI': 'true', 'GIT_TERMINAL_PROMPT': '0',
           'GIT_CONFIG_NOSYSTEM': '1', 'LANG': 'C.UTF-8'}
    try:
        patch = sys.stdin.buffer.read() if args.patch else None
        if patch is not None:
            if not patch.strip():
                raise ValueError('Empty patch')
            result['patch_sha256'] = hashlib.sha256(patch).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            env['GIT_CEILING_DIRECTORIES'] = str(base)
            for side in (['baseline', 'candidate'] if args.patch else ['baseline']):
                result['stage'] = side
                checks = check(args, base / side, env, patch if side == 'candidate' else None)
                inventory = checks.get('advisories', {}).pop('inventory', {})
                identities = {(manifest, p['ecosystem'], p['name'], p['version'])
                              for manifest, packages in inventory.items() for p in packages}
                if side == 'baseline':
                    original = identities
                elif args.lockfile and identities:
                    result['inventory_delta'] = {'removed': sorted(original - identities), 'added': sorted(identities - original)}
                result[side] = checks
                status = checks.get('test', {}).get('status')
                if status not in ('passed', 'failed') or checks.get('advisories', {}).get('status') == 'incomplete':
                    break
            else:
                result['status'] = f'{side}_{status}'
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, tarfile.TarError):
        result['error'] = 'Could not prepare the revision, apply the patch or collect checks.'
    print(json.dumps(result))
    return 0 if result['status'].endswith('_passed') else 1


if __name__ == '__main__':
    raise SystemExit(main())
