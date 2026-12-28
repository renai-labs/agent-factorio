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
import xml.etree.ElementTree as ET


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


def runtime_cases(path, root):
    # Only read fresh, small, local JUnit results. Do not return test output.
    if path.resolve() != path or not path.is_relative_to(root) or not path.is_file():
        return {}
    with path.open('rb') as report:
        raw = report.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024 or b'<!DOCTYPE' in raw.upper() or b'\0' in raw:
        return {}
    try:
        doc = ET.fromstring(raw.decode('utf-8'))
    except (ET.ParseError, UnicodeError):
        return {}
    cases = {}
    for test in doc.iter('testcase'):
        if not test.get('classname') or not test.get('name'):
            continue
        name = f"{test.get('classname')}::{test.get('name')}"
        cases[name] = 'not_checked' if name in cases else case_status(test)
    return cases


def case_status(test):
    if test.find('error') is not None:
        return 'error'
    if test.find('skipped') is not None or test.get('status') in ('skipped', 'notrun', 'disabled'):
        return 'skipped'
    return 'failed' if test.find('failure') is not None else 'passed'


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
    cwd = root / args.workdir
    if cwd.resolve() != cwd or not cwd.is_dir():
        raise ValueError('Working directory unavailable')
    if args.setup:
        result['setup'] = run(args.setup, cwd, env, args.timeout)
        if result['setup']['status'] != 'passed':
            return result
    report_path = args.runtime_report or args.list_cases
    if report_path:
        report = cwd / report_path
        if not report.is_relative_to(cwd) or report.resolve() != report:
            raise ValueError('Runtime report must be inside the snapshot')
        report.unlink(missing_ok=True)
    result['test'] = run(args.test, cwd, env, args.timeout)
    if report_path:
        cases = runtime_cases(report, cwd)
        if args.list_cases:
            result['cases'] = dict(list(cases.items())[:100])
            result['cases_truncated'] = len(cases) > 100
        else:
            result['runtime'] = cases.get(args.runtime_case, 'not_checked')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--test', type=recipe, required=True)
    parser.add_argument('--workdir', type=Path, default=Path('.'), help='Relative CI working directory')
    parser.add_argument('--list-cases', type=Path, help='List observed JUnit cases from a baseline run')
    parser.add_argument('--runtime-case', help='Observed JUnit classname::name')
    parser.add_argument('--runtime-report', type=Path, help='Relative JUnit output path written by the test suite')
    parser.add_argument('--setup', type=recipe)
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--patch', action='store_true')
    parser.add_argument('--osv-reader', type=Path)
    parser.add_argument('--lockfile', action='append')
    args = parser.parse_args()
    if args.workdir.is_absolute() or '..' in args.workdir.parts:
        parser.error('Use a repository-relative working directory')
    if args.list_cases and (args.runtime_report or args.patch):
        parser.error('List cases on the baseline before selecting a runtime case')
    report = args.runtime_report or args.list_cases
    if report and (report.is_absolute() or '..' in report.parts or report.suffix != '.xml'):
        parser.error('Use a working-directory-relative XML path')
    if bool(args.runtime_case) != bool(args.runtime_report) or (args.runtime_case and not re.fullmatch(r'.+::.+', args.runtime_case)):
        parser.error('Supply both a named runtime case and a relative XML report path')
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
                if args.runtime_case:
                    if checks.get('runtime') not in ('passed', 'failed'):
                        break
                    if checks['runtime'] == 'failed' and status == 'passed':
                        status = 'failed'
                if status not in ('passed', 'failed') or checks.get('advisories', {}).get('status') == 'incomplete':
                    break
            else:
                result['status'] = f'{side}_{status}'
                if args.runtime_case and args.patch:
                    result['runtime_transition'] = [result[k]['runtime'] for k in ('baseline', 'candidate')]
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, tarfile.TarError):
        result['error'] = 'Could not prepare the revision, apply the patch or collect checks.'
    print(json.dumps(result))
    return 0 if result['status'].endswith('_passed') else 1


if __name__ == '__main__':
    raise SystemExit(main())
