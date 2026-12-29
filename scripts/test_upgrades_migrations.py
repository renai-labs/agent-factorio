"""Exercise the upgrade helpers against a local fake deps.dev and a fake `gh`, without network access."""

from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import threading
import unittest
from urllib.parse import unquote

SKILLS = Path(__file__).resolve().parents[1] / 'templates/upgrades-and-migrations/space/apps/upgrade-intelligence/skills'
VERSIONS = SKILLS / 'upgrade-planning/scripts/versions.py'
CHECKS = SKILLS / 'upgrade-delivery/scripts/checks.py'
NOW = datetime.now(timezone.utc)


def released(days):
    return (NOW - timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')


def entry(version, days, default=False, deprecated=False):
    return {'versionKey': {'version': version}, 'publishedAt': released(days) if days is not None else None,
            'isDefault': default, 'isDeprecated': deprecated}


PACKAGES = {
    ('npm', 'next'): [entry('15.5.2', 300), entry('15.5.9', 40), entry('16.0.0-canary.3', 90), entry('16.0.0', 60),
                      entry('16.1.0', 20), entry('16.2.0', 2, default=True), entry('9.5.6', 2000)],
    ('pypi', 'django'): [entry('4.2.11', 900), entry('4.2.30', 30), entry('5.0rc1', 700), entry('5.0', 690),
                         entry('5.2.20', 25), entry('6.0a1', 200), entry('6.0.dev20260101', 300), entry('6.1.4', 10, True),
                         entry('6.1.4.post1', None)],
    ('maven', 'org.springframework.boot:spring-boot'): [entry('2.7.18', 1000), entry('3.0.0-M1', 1200),
                                                         entry('3.0.0.RELEASE', 1100), entry('3.5.16', 50, True)],
    ('go', 'github.com/acme/lib'): [entry('v0.4.0', 400), entry('v0.4.2', 300), entry('v0.5.0', 200),
                                    entry('v0.0.0-20240101000000-abcdef123456', 100), entry('v0.6.1', 100, True)],
    ('npm', 'left-pad'): [entry('0.0.3', 3000), entry('1.3.0', 2000, True, deprecated=True)],
}
DETAILS = {
    ('npm', 'next', '15.5.2'): {'advisoryKeys': [{'id': 'GHSA-aaaa'}, {'id': 'GHSA-bbbb'}],
                                'links': [{'label': 'SOURCE_REPO', 'url': 'https://github.com/vercel/next.js'}]},
    ('npm', 'next', '16.1.0'): {'advisoryKeys': []},
}


class FakeDepsDev(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = [unquote(part) for part in self.path.split('/')]
        # /v3/systems/{system}/packages/{name}[/versions/{version}]
        system, name = parts[3], parts[5]
        if len(parts) == 6 and (system, name) in PACKAGES:
            return self.reply({'versions': PACKAGES[(system, name)]})
        if len(parts) == 8 and (system, name) in PACKAGES:
            found = DETAILS.get((system, name, parts[7]))
            known = any(item['versionKey']['version'] == parts[7] for item in PACKAGES[(system, name)])
            if found is not None or known:
                return self.reply(found or {})
        self.send_response(404)
        self.end_headers()

    def reply(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Versions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), FakeDepsDev)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}/v3'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def run_versions(self, *args):
        result = subprocess.run([sys.executable, '-I', VERSIONS, *args], capture_output=True, text=True,
                                env={'DEPS_DEV_URL': self.url, 'PATH': os.defpath})
        return result, json.loads(result.stdout) if result.returncode == 0 else None

    def test_chain_respects_cooldown_and_skips_prereleases_and_older_versions(self):
        _, report = self.run_versions('--system', 'npm', '--name', 'next', '--current', '15.5.2', '--cooldown', '7')
        self.assertEqual([item['version'] for item in report['newer']], ['15.5.9', '16.0.0', '16.1.0', '16.2.0'])
        self.assertEqual(report['latestEligible'], '16.1.0')
        self.assertEqual(report['majorChain'], ['15.5.9', '16.1.0'])
        self.assertEqual(report['breakingSteps'], 1)
        self.assertEqual(report['registryDefault'], '16.2.0')
        self.assertFalse(next(item for item in report['newer'] if item['version'] == '16.2.0')['eligible'])
        self.assertEqual([item['kind'] for item in report['newer']], ['patch', 'major', 'major', 'major'])
        self.assertEqual(report['currentAdvisories'], ['GHSA-aaaa', 'GHSA-bbbb'])
        self.assertEqual(report['targetAdvisories'], [])
        self.assertEqual(report['links']['SOURCE_REPO'], 'https://github.com/vercel/next.js')
        _, longer = self.run_versions('--system', 'npm', '--name', 'next', '--current', '15.5.2', '--cooldown', '30')
        self.assertEqual(longer['latestEligible'], '16.0.0')
        _, pre = self.run_versions('--system', 'npm', '--name', 'next', '--current', '15.5.2', '--pre')
        self.assertIn('16.0.0-canary.3', [item['version'] for item in pre['newer']])

    def test_python_maven_and_go_version_formats(self):
        _, django = self.run_versions('--system', 'pypi', '--name', 'django', '--current', '4.2.11')
        self.assertEqual([item['version'] for item in django['newer']], ['4.2.30', '5.0', '5.2.20', '6.1.4', '6.1.4.post1'])
        self.assertEqual(django['majorChain'], ['4.2.30', '5.2.20', '6.1.4'])
        self.assertEqual(django['breakingSteps'], 2)
        # A release without a publish date has unknown age and is never treated as past the cooldown.
        undated = next(item for item in django['newer'] if item['version'] == '6.1.4.post1')
        self.assertEqual((undated['ageDays'], undated['eligible']), (None, False))
        _, boot = self.run_versions('--system', 'maven', '--name', 'org.springframework.boot:spring-boot', '--current', '2.7.18')
        self.assertEqual([item['version'] for item in boot['newer']], ['3.0.0.RELEASE', '3.5.16'])
        self.assertEqual(boot['majorChain'], ['3.5.16'])
        _, lib = self.run_versions('--system', 'go', '--name', 'github.com/acme/lib', '--current', 'v0.4.0')
        self.assertEqual([item['version'] for item in lib['newer']], ['v0.4.2', 'v0.5.0', 'v0.6.1'])
        # Before 1.0 each minor is breaking and counted, but all 0.x releases are one candidate stop: the migration
        # guide decides which intermediate stops are required.
        self.assertEqual([item['kind'] for item in lib['newer']], ['patch', 'major', 'major'])
        self.assertEqual(lib['majorChain'], ['v0.6.1'])
        self.assertEqual(lib['breakingSteps'], 2)

    def test_deprecated_targets_and_unknown_current_versions(self):
        _, pad = self.run_versions('--system', 'npm', '--name', 'left-pad', '--current', '0.0.3')
        self.assertIsNone(pad['latestEligible'])
        self.assertTrue(pad['newer'][0]['deprecated'])
        _, unknown = self.run_versions('--system', 'npm', '--name', 'next', '--current', '15.5.3')
        self.assertFalse(unknown['currentKnown'])
        self.assertEqual(unknown['latestEligible'], '16.1.0')

    def test_rejects_bad_input_and_reports_registry_errors(self):
        missing, _ = self.run_versions('--system', 'npm', '--name', 'no-such-package', '--current', '1.0.0')
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn('HTTP 404', missing.stderr)
        for args in (['--system', 'apt', '--name', 'x', '--current', '1'], ['--system', 'npm', '--name', 'x;rm', '--current', '1'],
                     ['--system', 'npm', '--name', 'x', '--current', '1 2']):
            self.assertNotEqual(self.run_versions(*args)[0].returncode, 0, args)


class Checks(unittest.TestCase):
    def test_reads_actions_and_other_providers_on_an_upgrade_pull_request(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            gh = root / 'gh'
            gh.write_text(textwrap.dedent('''\
                #!/usr/bin/env python3
                import json, sys
                args = ' '.join(sys.argv[1:])
                if sys.argv[1:3] == ['pr', 'view']:
                    print(json.dumps({'number': 7, 'headRefOid': 'a' * 40, 'headRefName': 'ren/upgrade-next', 'baseRefName': 'main'}))
                elif '/check-runs?' in args:
                    print(json.dumps({'id': 1, 'name': 'test', 'status': 'completed', 'conclusion': 'success',
                                      'app': {'slug': 'github-actions'}, 'details_url': 'https://github.com/o/r/actions/runs/5/job/6'}))
                elif '/status?' in args:
                    print(json.dumps({'statuses': [{'id': 2, 'context': 'ci/circleci: e2e', 'state': 'failure',
                                      'target_url': 'https://circleci.com/pipelines/gh/o/r/9/workflows/0a3781aa-b1f7-4bae-82c7-dceada003143/jobs/12'}]}))
                else:
                    sys.exit(1)
            '''))
            gh.chmod(0o700)
            result = subprocess.run([sys.executable, '-I', CHECKS, '--repo', 'o/r', '--pr', '7'], capture_output=True, text=True,
                                    env={'PATH': f'{root}:{os.defpath}', 'HOME': str(root)})
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['counts'], {'failing': 1, 'passing': 1})
            self.assertEqual(report['checks'][0]['provider'], 'circleci')
            self.assertEqual(report['checks'][0]['ids']['workflow'], '0a3781aa-b1f7-4bae-82c7-dceada003143')


if __name__ == '__main__':
    unittest.main()
