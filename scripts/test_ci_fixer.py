"""Exercise the CI Fixer helpers against a fake `gh` and real child processes, without network access."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

SKILLS = Path(__file__).resolve().parents[1] / 'templates/ci-fixer/space/apps/ci-intelligence/skills'
CHECKS = SKILLS / 'ci-diagnosis/scripts/failing_checks.py'
REPEAT = SKILLS / 'flaky-test-investigation/scripts/repeat.py'
SHA = 'a' * 40

LOG = '\n'.join([
    '2026-12-18T09:59:00.0000000Z npm ERR! retrying an earlier setup step',
    '2026-12-18T10:00:00.0000000Z ##[group]Run npm test',
    '2026-12-18T10:00:01.0000000Z \x1b[31mFAIL\x1b[0m tests/checkout.test.ts',
    '2026-12-18T10:00:01.1000000Z   expected "paid" but received "pending"',
    '2026-12-18T10:00:01.2000000Z   using token ghp_abcdefghijklmnopqrstuvwxyz0123456789',
    '2026-12-18T10:00:02.0000000Z ##[error]Process completed with exit code 1.',
    '2026-12-18T10:00:02.1000000Z ##[group]Run actions/upload-artifact@v4',
    '2026-12-18T10:00:02.2000000Z Artifact upload failed to find any files',
    '2026-12-18T10:00:03.0000000Z Post job cleanup.',
    '2026-12-18T10:00:03.1000000Z git config --local --unset-all http.extraheader',
])

RESPONSES = {
    'pr view': {'number': 482, 'url': 'https://github.com/acme/shop/pull/482', 'state': 'OPEN', 'isDraft': False,
                'headRefOid': SHA, 'headRefName': 'fix', 'baseRefName': 'main', 'isCrossRepository': False},
    'check-runs': [
        {'id': 11, 'name': 'test (ubuntu)', 'status': 'completed', 'conclusion': 'failure',
         'app': {'slug': 'github-actions'}, 'details_url': 'https://github.com/acme/shop/actions/runs/900/job/901',
         'output': {'summary': 'password=hunter2secret', 'annotations_count': 1}},
        {'id': 12, 'name': 'e2e', 'status': 'completed', 'conclusion': 'success', 'app': {'slug': 'buildkite'},
         'details_url': 'https://buildkite.com/acme/shop-e2e/builds/77#0190a1b2-c3d4-4e5f-8a9b-0c1d2e3f4a5b',
         'output': {}},
        {'id': 13, 'name': 'lint', 'status': 'in_progress', 'conclusion': None, 'app': {'slug': 'github-actions'},
         'details_url': 'https://github.com/acme/shop/actions/runs/902/job/903', 'output': {}},
    ],
    'status': {'statuses': [
        {'id': 21, 'context': 'ci/circleci: unit', 'state': 'failure', 'description': 'Your tests failed',
         'target_url': 'https://app.circleci.com/workflow/0a3781aa-b1f7-4bae-82c7-dceada003143/job/'
                       'e0fea647-ce0a-4a80-8ebb-2d6f47d6c052'},
        {'id': 22, 'context': 'jenkins', 'state': 'pending', 'description': None,
         'target_url': 'https://jenkins.acme.dev/job/shop/job/PR-482/9/'},
        {'id': 23, 'context': 'deploy-preview', 'state': 'success', 'target_url': 'https://example.org/preview'},
    ]},
    'annotations': [{'path': 'tests/checkout.test.ts', 'start_line': 14, 'end_line': 14,
                     'annotation_level': 'failure', 'title': 'Assertion', 'message': 'expected paid'}],
}

FAKE_GH = textwrap.dedent('''\
    #!/usr/bin/env python3
    import json, os, sys
    args = sys.argv[1:]
    with open(os.environ['GH_CALLS'], 'a') as calls:
        calls.write(json.dumps(args) + '\\n')
    data = json.load(open(os.environ['GH_DATA']))
    if os.environ.get('GH_FAIL'):
        sys.stderr.write('HTTP 404: Not Found')
        sys.exit(1)
    joined = ' '.join(args)
    if args[:2] == ['pr', 'view']:
        print(json.dumps(data['pr view']))
    elif '/check-runs?' in joined:
        for run in data['check-runs']:
            print(json.dumps(run))
    elif joined.endswith('/annotations?per_page=30'):
        print(json.dumps(data['annotations']))
    elif '/status?' in joined:
        print(json.dumps(data['status']))
    elif '/actions/jobs/901/logs' in joined:
        sys.stdout.write(data['log'])
    else:
        sys.stderr.write('unexpected ' + joined)
        sys.exit(1)
''')


class FailingChecks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        gh = self.root / 'gh'
        gh.write_text(FAKE_GH)
        gh.chmod(0o700)
        (self.root / 'data.json').write_text(json.dumps(RESPONSES | {'log': LOG}))
        self.env = dict(PATH=f'{self.root}:{os.defpath}', GH_DATA=str(self.root / 'data.json'),
                        GH_CALLS=str(self.root / 'calls.jsonl'), HOME=str(self.root))

    def run_checks(self, *args, **env):
        return subprocess.run([sys.executable, '-I', CHECKS, *args], capture_output=True, text=True,
                              env=self.env | env, cwd=self.root)

    def test_reports_every_provider_with_ids_and_failures_first(self):
        result = self.run_checks('--repo', 'acme/shop', '--pr', '482', '--logs')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['sha'], SHA)
        self.assertEqual(report['counts'], {'failing': 2, 'passing': 2, 'pending': 2})
        self.assertEqual(report['providers'], ['buildkite', 'circleci', 'github-actions', 'jenkins', 'other'])
        checks = {check['name']: check for check in report['checks']}
        self.assertEqual([check['state'] for check in report['checks']][:2], ['failing', 'failing'])
        self.assertEqual(checks['test (ubuntu)']['ids'], {'run': '900', 'job': '901'})
        self.assertEqual(checks['ci/circleci: unit']['ids'], {'workflow': '0a3781aa-b1f7-4bae-82c7-dceada003143',
                                                              'jobId': 'e0fea647-ce0a-4a80-8ebb-2d6f47d6c052'})
        self.assertEqual(checks['e2e']['ids'], {'org': 'acme', 'pipeline': 'shop-e2e', 'build': '77',
                                                'job': '0190a1b2-c3d4-4e5f-8a9b-0c1d2e3f4a5b'})
        self.assertEqual(checks['jenkins']['ids'], {'job': 'shop/PR-482', 'build': '9'})
        self.assertEqual(checks['jenkins']['state'], 'pending')
        self.assertEqual(checks['lint']['state'], 'pending')
        self.assertEqual(checks['deploy-preview']['provider'], 'other')
        self.assertEqual(checks['test (ubuntu)']['annotations'][0]['path'], 'tests/checkout.test.ts')

    def test_log_excerpt_drops_cleanup_colors_stamps_and_credentials(self):
        report = json.loads(self.run_checks('--repo', 'acme/shop', '--pr', '482', '--logs').stdout)
        check = next(check for check in report['checks'] if check['name'] == 'test (ubuntu)')
        log = check['log']
        self.assertIn('FAIL tests/checkout.test.ts', log)
        self.assertIn('expected "paid" but received "pending"', log)
        self.assertNotIn('ghp_', log)
        self.assertIn('[redacted]', log)
        self.assertNotIn('Post job cleanup', log)
        self.assertTrue(log.startswith('##[group]Run npm test'), log)
        self.assertNotIn('npm ERR!', log)
        self.assertNotIn('upload-artifact', log)
        self.assertNotIn('\x1b[', log)
        self.assertNotIn('2026-12-18T', log)
        self.assertEqual(check['summary'], 'password=[redacted]')

    def test_reads_logs_only_when_asked_and_only_for_github_actions(self):
        self.run_checks('--repo', 'acme/shop', '--pr', '482')
        calls = (self.root / 'calls.jsonl').read_text()
        self.assertNotIn('/logs', calls)
        self.run_checks('--repo', 'acme/shop', '--pr', '482', '--logs')
        logs = [line for line in (self.root / 'calls.jsonl').read_text().splitlines() if '/logs' in line]
        self.assertEqual(len(logs), 1)

    def test_rejects_bad_targets_and_reports_access_failures(self):
        self.assertNotEqual(self.run_checks('--repo', 'acme/shop;rm', '--pr', '1').returncode, 0)
        self.assertNotEqual(self.run_checks('--repo', 'acme/shop', '--ref', 'main;id').returncode, 0)
        failed = self.run_checks('--repo', 'acme/shop', '--pr', '482', GH_FAIL='1')
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('GitHub read failed', failed.stderr)


class Repeat(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def repeat(self, *args):
        result = subprocess.run([sys.executable, '-I', REPEAT, *args], capture_output=True, text=True, cwd=self.root)
        return result, (json.loads(result.stdout) if result.stdout.strip() else None)

    def test_counts_intermittent_failures_under_one_signature(self):
        script = self.root / 'flaky.py'
        script.write_text(textwrap.dedent('''\
            import pathlib, sys, time
            counter = pathlib.Path('count')
            n = int(counter.read_text()) + 1 if counter.exists() else 1
            counter.write_text(str(n))
            if n in (2, 4):
                print(f'AssertionError: expected paid at {time.time()} after {n * 13}ms')
                sys.exit(1)
        '''))
        result, report = self.repeat('--runs', '6', '--out', 'logs', '--', sys.executable, str(script))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((report['runsCompleted'], report['failures'], report['timeouts']), (6, 2, 0))
        self.assertEqual(report['failureRate'], round(2 / 6, 4))
        self.assertEqual(len(report['signatures']), 1)
        self.assertEqual(next(iter(report['signatures'].values()))['firstRun'], 2)
        self.assertEqual(sorted(path.name for path in (self.root / 'logs').iterdir()), ['run-002.log', 'run-004.log'])

    def test_timeout_stops_the_whole_process_group(self):
        script = self.root / 'hang.py'
        script.write_text(textwrap.dedent('''\
            import pathlib, subprocess, sys, time
            child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
            pathlib.Path('child').write_text(str(child.pid))
            time.sleep(30)
        '''))
        started = time.monotonic()
        _, report = self.repeat('--runs', '1', '--timeout', '1', '--', sys.executable, str(script))
        self.assertLess(time.monotonic() - started, 10)
        self.assertEqual((report['timeouts'], report['failures']), (1, 1))
        self.assertIn('timeout', report['signatures'])
        pid = int((self.root / 'child').read_text())
        time.sleep(0.2)
        state = Path(f'/proc/{pid}/stat')
        self.assertTrue(not state.exists() or state.read_text().split()[2] == 'Z', 'child process leaked')

    def test_baseline_gives_the_chance_an_unchanged_test_would_pass(self):
        _, report = self.repeat('--runs', '30', '--baseline', '7/20', '--', sys.executable, '-c', 'pass')
        self.assertEqual(report['failures'], 0)
        self.assertAlmostEqual(report['baseline']['chanceUnchanged'], round(0.65 ** 30, 6))
        self.assertEqual(report['baseline']['runsFor95'], 7)

    def test_passes_environment_without_a_shell_and_rejects_bad_input(self):
        _, report = self.repeat('--runs', '1', '--env', 'TZ=Pacific/Kiritimati', '--', sys.executable, '-c',
                                'import os, sys; sys.exit(os.environ["TZ"] != "Pacific/Kiritimati")')
        self.assertEqual(report['failures'], 0)
        _, report = self.repeat('--runs', '1', '--', 'echo', '$(touch pwned)')
        self.assertFalse((self.root / 'pwned').exists())
        for args in (['--runs', '0', '--', 'true'], ['--env', 'bad key=1', '--', 'true'],
                     ['--baseline', '9/4', '--', 'true'], ['--runs', '2']):
            self.assertNotEqual(self.repeat(*args)[0].returncode, 0, args)


if __name__ == '__main__':
    unittest.main()
