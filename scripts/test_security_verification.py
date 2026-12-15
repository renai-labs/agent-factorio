"""Offline tests for verification helpers: environment inference, exploit execution, evidence."""

import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

SKILL = Path(__file__).resolve().parents[1] / 'templates/security-factory/space/apps/security-factory/skills/security-verification'
ENVIRONMENT = SKILL / 'scripts/environment.py'
EXPLOIT = SKILL / 'scripts/exploit.py'
EVIDENCE = SKILL / 'scripts/evidence.py'

SERVER = '''import os
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            body = b'ok'
        elif self.path == '/admin/orders':
            body = b'{"order-total":42}' if 'VULNERABLE' in os.environ.get('MODE', 'VULNERABLE') else None
        elif self.path == '/whoami':
            body = self.headers.get('Authorization', '').encode()
        elif self.path == '/redirect':
            self.send_response(302)
            self.send_header('Location', '/next?session=SYNTHETIC-SESSION-TOKEN-0123456789')
            self.end_headers()
            return
        else:
            body = None
        if body is None:
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'denied')
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *args):
        pass

HTTPServer(('127.0.0.1', int(os.environ.get('PORT', '8093'))), Handler).serve_forever()
'''

FIX_PATCH = '''--- a/serve.py
+++ b/serve.py
@@ -6,6 +6,6 @@
         if self.path == '/health':
             body = b'ok'
         elif self.path == '/admin/orders':
-            body = b'{"order-total":42}' if 'VULNERABLE' in os.environ.get('MODE', 'VULNERABLE') else None
+            body = None
         elif self.path == '/whoami':
             body = self.headers.get('Authorization', '').encode()
'''

APPROVERS = 'usr_11111111111111111111111111,usr_22222222222222222222222222'


def plan_file(directory, **plan):
    plan.setdefault('schema', 'ren-security-exploit/1')
    plan.setdefault('finding', 'fp-access-control')
    plan.setdefault('name', 'unauthorized-order-read')
    plan.setdefault('impact', 'Reading /admin/orders without authentication demonstrates broken access control.')
    plan.setdefault('approval', {'approver': 'usr_11111111111111111111111111', 'taskId': 'task_review-1',
                                 'decidedAt': '2026-12-13T00:00:00Z'})
    plan.setdefault('steps', [
        {'name': 'health', 'request': {'method': 'GET', 'path': '/health'}},
        {'name': 'read-orders', 'request': {'method': 'GET', 'path': '/admin/orders'},
         'expect': {'status': 200, 'bodyContains': 'order-total'}, 'impact': True},
    ])
    path = Path(directory) / 'plan.json'
    path.write_text(json.dumps(plan))
    return path


def free_port():
    probe = socket.socket()
    probe.bind(('127.0.0.1', 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


class Fixture(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.scratch = self.root / 'tmp'
        self.scratch.mkdir()
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        (self.repo / 'serve.py').write_text(SERVER)
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.email=t@ren.test', '-c', 'user.name=t',
                        'add', '.'], check=True, capture_output=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.email=t@ren.test', '-c', 'user.name=t',
                        'commit', '-qm', 'fixture'], check=True, capture_output=True)
        self.commit = subprocess.run(['git', '-C', str(self.repo), 'rev-parse', 'HEAD'],
                                     check=True, capture_output=True, text=True).stdout.strip()
        self.journal = self.root / 'journal'
        self.env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(self.root),
                    'TMPDIR': str(self.scratch)}

    def run_helper(self, script, *args, **kwargs):
        proc = subprocess.run(['python3', '-I', str(script), *args], capture_output=True, text=True,
                              timeout=300, env={**self.env, **kwargs.pop('env', {})}, **kwargs)
        return proc, json.loads(proc.stdout)

    def serve(self):
        holder = {}

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/admin/orders':
                    body = b'{"order-total":42}'
                elif self.path == '/whoami':
                    body = self.headers.get('Authorization', '').encode()
                else:
                    body = b'ok'
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass
        holder['server'] = HTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=holder['server'].serve_forever, daemon=True).start()
        self.addCleanup(holder['server'].shutdown)
        self.addCleanup(holder['server'].server_close)
        return holder['server'].server_address[1]


class EnvironmentInference(Fixture):
    def test_infers_setup_without_executing_anything(self):
        (self.repo / 'package.json').write_text(json.dumps({
            'name': 'app', 'packageManager': 'npm@10.0.0',
            'scripts': {'start': 'node server.js', 'test': 'node test.js'}}))
        (self.repo / 'package-lock.json').write_text('{}')
        (self.repo / 'Dockerfile').write_text('FROM node\nEXPOSE 8080\nENV MAX_CONNECTIONS=10\n')
        (self.repo / 'docker-compose.yml').write_text('services:\n  app:\n    ports:\n      - "8080:8080"\n')
        (self.repo / '.env.example').write_text('DATABASE_URL=\nLISTEN_PORT=\n')
        proc, plan = self.run_helper(ENVIRONMENT, '--repo', str(self.repo), '--commit', self.commit)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual((plan['status'], plan['revision'], plan['confidence']), ('complete', self.commit, 'medium'))
        self.assertEqual(plan['start']['run'], ['node', 'server.js'])
        self.assertTrue(any(entry['run'] == ['npm', 'ci'] for entry in plan['setup']))
        self.assertIn(8080, plan['ports'])
        self.assertIn('DATABASE_URL', plan['envVarNames'])
        self.assertFalse((self.repo / 'server.js').exists())

    def test_reports_unavailable_for_a_repository_without_signals(self):
        proc, plan = self.run_helper(ENVIRONMENT, '--repo', str(self.repo))
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(plan['status'], 'unavailable')
        self.assertTrue(plan['gaps'])

    def test_rejects_a_revision_mismatch(self):
        proc = subprocess.run(['python3', '-I', str(ENVIRONMENT), '--repo', str(self.repo),
                               '--commit', '0' * 40], capture_output=True, text=True, env=self.env)
        self.assertEqual(proc.returncode, 2)


class ExploitExecution(Fixture):
    def run_exploit(self, plan, *extra, **kwargs):
        plan_path = plan_file(self.root, **plan)
        return self.run_helper(
            EXPLOIT, '--repo', str(self.repo), '--commit', self.commit, '--plan', str(plan_path),
            '--journal', str(self.journal), '--allowed-approvers', APPROVERS, *extra, **kwargs)

    def start_flags(self, patch=False):
        flags = ['--start', '["python3", "serve.py"]', '--port', str(free_port()),
                 '--ready-path', '/health', '--ready-timeout', '30']
        return ['--patch'] + flags if patch else flags

    def test_impact_confirmed_in_a_network_namespace(self):
        proc, record = self.run_exploit({}, *self.start_flags(), env={'MODE': 'VULNERABLE'})
        self.assertEqual((proc.returncode, record['outcome'], record['status']), (0, 'impact-confirmed', 'complete'))
        self.assertEqual(record['environment']['isolation'], 'network-namespace')
        self.assertEqual(record['environment']['instance'], 'started')
        self.assertEqual(record['approval']['approver'], 'usr_11111111111111111111111111')
        self.assertTrue((self.journal / f"{record['runId']}.json").is_file())

    def test_the_disposable_workspace_is_removed_after_the_run(self):
        before = set(self.scratch.iterdir())
        self.run_exploit({}, *self.start_flags(), env={'MODE': 'VULNERABLE'})
        leftovers = [path for path in self.scratch.iterdir() if path.name.startswith('ren-exploit-')]
        self.assertEqual(leftovers, [])
        self.assertEqual(set(self.scratch.iterdir()) - before, set())

    def test_impact_not_demonstrated_is_not_an_error(self):
        plan = {'steps': [{'name': 'read-orders', 'request': {'method': 'GET', 'path': '/admin/orders'},
                           'expect': {'status': 401}, 'impact': True}]}
        proc, record = self.run_exploit(plan, *self.start_flags(), env={'MODE': 'VULNERABLE'})
        self.assertEqual((proc.returncode, record['outcome']), (0, 'impact-not-demonstrated'))
        self.assertEqual([step['met'] for step in record['steps']], [False])

    def test_attached_instances_cannot_confirm_impact(self):
        port = self.serve()
        proc, record = self.run_exploit({}, '--attach', f'http://127.0.0.1:{port}', '--ready-timeout', '10')
        self.assertEqual((proc.returncode, record['outcome']), (1, 'insufficient-evidence'))
        self.assertIn('start the instance with the helper to confirm', record['reason'])
        self.assertEqual(record['environment']['isolation'], 'inherited')

    def test_skipped_run_records_its_reason_and_leaves_nothing_behind(self):
        before = set(self.scratch.iterdir())
        proc, record = self.run_exploit({})
        self.assertEqual((proc.returncode, record['outcome'], record['status']), (1, 'skipped', 'incomplete'))
        self.assertEqual([path for path in self.scratch.iterdir() if path.name.startswith('ren-exploit-')], [])
        self.assertEqual(set(self.scratch.iterdir()) - before, set())

    def test_isolation_is_refused_when_namespaces_are_unavailable(self):
        restricted = self.root / 'bin'
        restricted.mkdir()
        for name in ('sh', 'git', 'python3', 'sleep'):
            binary = shutil.which(name)
            if binary:
                (restricted / name).symlink_to(binary)
        proc, record = self.run_exploit({}, *self.start_flags(),
                                        env={'PATH': str(restricted), 'MODE': 'VULNERABLE'})
        self.assertEqual((proc.returncode, record['outcome']), (1, 'insufficient-evidence'))
        self.assertEqual(record['environment']['isolation'], 'unavailable')
        self.assertIn('isolation', record['reason'])

    def test_insufficient_evidence_when_the_instance_never_becomes_ready(self):
        closed = socket.socket()
        closed.bind(('127.0.0.1', 0))
        port = closed.getsockname()[1]
        closed.close()
        proc, record = self.run_exploit({}, '--attach', f'http://127.0.0.1:{port}', '--ready-timeout', '2')
        self.assertEqual((proc.returncode, record['outcome']), (1, 'insufficient-evidence'))

    def test_plan_validation_rejects_unsafe_unapproved_or_incomplete_plans(self):
        cases = [
            {'impact': None},
            {'approval': None},
            {'approval': {'approver': 'usr_99999999999999999999999999', 'taskId': 't', 'decidedAt': '2026-12-13T00:00:00Z'}},
            {'approval': {'approver': 'not-a-user-id', 'taskId': 't', 'decidedAt': '2026-12-13T00:00:00Z'}},
            {'steps': [{'name': 'x', 'request': {'method': 'GET', 'path': '/a'}}]},
            {'steps': [{'name': 'x', 'request': {'method': 'GET', 'path': '/a'}, 'impact': True}],
             'env': [{'name': 'TOKEN', 'value': 'short', 'synthetic': True}]},
            {'steps': [{'name': 'x', 'request': {'method': 'GET', 'path': '/a', 'headers': {
                'Authorization': 'Bearer sk-live-0123456789-abcdefghijklm'}}, 'impact': True}]},
            {'steps': [{'name': 'x', 'request': {'method': 'GET', 'path': '/a', 'headers': {
                'Authorization': 'Bearer short1'}}, 'impact': True}]},
            {'steps': [{'name': 'x', 'request': {'method': 'GET', 'path': '/a${UNDECLARED}'}, 'impact': True}]},
        ]
        port = self.serve()
        for plan in cases:
            proc, record = self.run_exploit(plan, '--attach', f'http://127.0.0.1:{port}')
            self.assertEqual((proc.returncode, record['outcome']), (1, 'error'), plan)

    def test_credentials_are_redacted_from_the_record(self):
        token = 'synthetic-session-token-0123456789'
        plan = {'env': [{'name': 'TEST_TOKEN', 'value': token, 'synthetic': True}],
                'steps': [{'name': 'whoami', 'request': {'method': 'GET', 'path': '/whoami',
                           'headers': {'Authorization': 'Bearer ${TEST_TOKEN}'}},
                           'expect': {'bodyContains': 'Bearer'}, 'impact': True}]}
        proc, record = self.run_exploit(plan, *self.start_flags(), env={'MODE': 'VULNERABLE'})
        self.assertEqual((proc.returncode, record['outcome']), (0, 'impact-confirmed'))
        rendered = json.dumps(record)
        self.assertNotIn(token, rendered)
        self.assertIn('<redacted:TEST_TOKEN>', rendered)

    def test_credential_shaped_response_material_is_scrubbed(self):
        plan = {'steps': [{'name': 'redirect', 'request': {'method': 'GET', 'path': '/redirect'},
                           'expect': {'status': 302, 'headerExists': 'Location'}, 'impact': True}]}
        proc, record = self.run_exploit(plan, *self.start_flags(), env={'MODE': 'VULNERABLE'})
        self.assertEqual(record['outcome'], 'impact-confirmed')
        rendered = json.dumps(record)
        self.assertNotIn('SYNTHETIC-SESSION-TOKEN-0123456789', rendered)
        self.assertIn('<redacted-pattern>', rendered)

    def test_fix_validation_records_the_baseline_candidate_transition(self):
        plan_path = plan_file(self.root)
        proc, record = self.run_helper(
            EXPLOIT, '--repo', str(self.repo), '--commit', self.commit, '--plan', str(plan_path),
            '--journal', str(self.journal), '--actor', 'fixer', '--allowed-approvers', APPROVERS,
            *self.start_flags(patch=True), input=FIX_PATCH, env={'MODE': 'VULNERABLE'})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([record['transition'][side]['outcome'] for side in ('baseline', 'candidate')],
                         ['impact-confirmed', 'impact-not-demonstrated'])
        self.assertTrue(record['fixValidated'])
        self.assertIn('patch', record)
        self.assertEqual(record['approval']['approver'], 'usr_11111111111111111111111111')
        # The helper's own record must satisfy the strict evidence validator.
        record_path = self.root / 'combined.json'
        record_path.write_text(json.dumps(record))
        proc, verdict = self.run_helper(EVIDENCE, 'validate', str(record_path), '--commit', self.commit,
                                        '--finding', 'fp-access-control')
        self.assertEqual((proc.returncode, verdict['status']), (0, 'valid'), verdict['issues'])

    def test_a_baseline_without_impact_cannot_validate_a_fix(self):
        plan = {'steps': [{'name': 'read-orders', 'request': {'method': 'GET', 'path': '/admin/orders'},
                           'expect': {'status': 401}, 'impact': True}]}
        plan_path = plan_file(self.root, **plan)
        proc, record = self.run_helper(
            EXPLOIT, '--repo', str(self.repo), '--commit', self.commit, '--plan', str(plan_path),
            '--journal', str(self.journal), '--allowed-approvers', APPROVERS,
            *self.start_flags(patch=True), input=FIX_PATCH, env={'MODE': 'VULNERABLE'})
        self.assertEqual([record['transition'][side]['outcome'] for side in ('baseline', 'candidate')],
                         ['impact-not-demonstrated', 'impact-confirmed'])
        self.assertFalse(record['fixValidated'])
        self.assertIn('cannot validate a fix', record['reason'])

    def test_interrupted_run_is_journalled_and_superseded(self):
        plan_path = plan_file(self.root)
        base = ['python3', '-I', str(EXPLOIT), '--repo', str(self.repo), '--commit', self.commit,
                '--plan', str(plan_path), '--journal', str(self.journal), '--allowed-approvers', APPROVERS,
                '--start', '["sleep", "30"]', '--port', str(free_port()), '--ready-timeout', '60']
        interrupted = subprocess.Popen(base, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       text=True, env=self.env)
        time.sleep(3)
        interrupted.terminate()
        interrupted.wait(timeout=30)
        partial = list(self.journal.glob('.partial-*.json')) if self.journal.is_dir() else []
        self.assertTrue(partial, 'the interrupted run must leave a partial journal entry')
        port = self.serve()
        proc, record = self.run_exploit({}, '--attach', f'http://127.0.0.1:{port}', '--ready-timeout', '10')
        self.assertIn(partial[0].name.removeprefix('.partial-').removesuffix('.json'), record['superseded'])


class EvidenceValidation(Fixture):
    def record(self, **overrides):
        record = {
            'schema': 'ren-security-evidence/1', 'kind': 'exploit-run', 'finding': 'fp-access-control',
            'actor': 'verify', 'observedBy': 'runtime-execution', 'status': 'complete',
            'outcome': 'impact-confirmed', 'revision': self.commit, 'runId': '20260101T000000-abc123',
            'environment': {'type': 'disposable-sandbox', 'instance': 'started',
                            'isolation': 'network-namespace', 'baseUrl': 'http://127.0.0.1:8080',
                            'syntheticData': True},
            'approval': {'approver': 'usr_11111111111111111111111111', 'taskId': 'task_review-1',
                         'decidedAt': '2026-12-13T00:00:00Z'},
            'steps': [], 'startedAt': '2026-01-01T00:00:00+00:00', 'finishedAt': '2026-01-01T00:01:00+00:00',
            'sanitized': True,
        }
        record.update(overrides)
        return record

    def validate(self, record, commit=None, finding=None):
        path = self.root / 'record.json'
        path.write_text(record if isinstance(record, str) else json.dumps(record))
        args = ['validate', str(path), '--commit', commit or self.commit]
        if finding:
            args += ['--finding', finding]
        proc, result = self.run_helper(EVIDENCE, *args)
        return proc.returncode, result

    def test_accepts_a_complete_runtime_record(self):
        code, result = self.validate(self.record())
        self.assertEqual((code, result['status']), (0, 'valid'))

    def test_rejects_missing_run_id_or_completion_timestamp(self):
        incomplete = self.record()
        del incomplete['runId']
        self.assertEqual(self.validate(incomplete)[1]['status'], 'invalid')
        unfinished = self.record()
        del unfinished['finishedAt']
        self.assertEqual(self.validate(unfinished)[1]['status'], 'invalid')

    def test_rejects_unsupported_fix_validated_claims(self):
        self.assertEqual(self.validate(self.record(fixValidated=True))[1]['status'], 'invalid')
        supported = self.record(
            fixValidated=True,
            patch={'sha256': 'a' * 64},
            transition={'baseline': {'outcome': 'impact-confirmed', 'status': 'complete'},
                        'candidate': {'outcome': 'impact-not-demonstrated', 'status': 'complete'}})
        self.assertEqual(self.validate(supported)[1]['status'], 'valid')
        mismatched = self.record(
            fixValidated=True,
            patch={'sha256': 'a' * 64},
            transition={'baseline': {'outcome': 'impact-not-demonstrated', 'status': 'complete'},
                        'candidate': {'outcome': 'impact-confirmed', 'status': 'complete'}})
        self.assertEqual(self.validate(mismatched)[1]['status'], 'invalid')
        unfinished = self.record(
            fixValidated=True,
            patch={'sha256': 'a' * 64},
            transition={'baseline': {'outcome': 'impact-confirmed', 'status': 'complete'},
                        'candidate': {'outcome': 'impact-not-demonstrated', 'status': 'incomplete'}})
        self.assertEqual(self.validate(unfinished)[1]['status'], 'invalid')

    def test_rejects_external_observations_without_provenance(self):
        external = self.record(observedBy='external-report', kind='test-run', outcome='passed',
                               environment={'type': 'owner-ci'})
        self.assertEqual(self.validate(external)[1]['status'], 'invalid')
        proven = self.record(observedBy='external-report', kind='test-run', outcome='passed',
                             environment={'type': 'owner-ci'},
                             provenance={'reference': 'ci-run-123', 'receivedAt': '2026-12-13T00:00:00Z'})
        self.assertEqual(self.validate(proven)[1]['status'], 'valid')

    def test_rejects_invalid_artifact_checksums(self):
        artifact = self.root / 'shot.png'
        artifact.write_bytes(b'pixels')
        good = self.validate(self.record(artifacts=[{'name': 'shot.png', 'sha256': hashlib_of(artifact)}]))
        self.assertEqual(good[1]['status'], 'valid')
        bad = self.validate(self.record(artifacts=[{'name': 'shot.png', 'sha256': 'b' * 64,
                                                    'path': str(artifact)}]))
        self.assertEqual(bad[1]['status'], 'invalid')
        malformed = self.validate(self.record(artifacts=[{'name': 'shot.png', 'sha256': 'zz'}]))
        self.assertEqual(malformed[1]['status'], 'invalid')
        absent = self.validate(self.record(artifacts=[{'name': 'gone.png', 'sha256': 'c' * 64,
                                                       'path': str(self.root / 'gone.png')}]))
        self.assertEqual(absent[1]['status'], 'valid')
        self.assertTrue(any('not present' in warning for warning in absent[1]['warnings']))

    def test_rejects_unknown_outcomes_and_malformed_fields_without_crashing(self):
        self.assertEqual(self.validate(self.record(outcome='maybe'))[1]['status'], 'invalid')
        self.assertEqual(self.validate(self.record(outcome=None))[1]['status'], 'invalid')
        malformed = json.dumps(self.record()).replace('"runtime-execution"', '["runtime-execution"]')
        code, result = self.validate(malformed)
        self.assertEqual((code, result['status']), (1, 'invalid'))
        code, result = self.validate('[1, 2, 3]')
        self.assertEqual((code, result['status']), (1, 'invalid'))

    def test_runtime_confirmation_requires_isolation_and_approval(self):
        self.assertEqual(self.validate(self.record(
            environment={'type': 'disposable-sandbox', 'instance': 'started', 'isolation': 'none'}))[1]['status'],
            'invalid')
        self.assertEqual(self.validate(self.record(
            environment={'type': 'disposable-sandbox', 'instance': 'attached',
                         'isolation': 'inherited'}))[1]['status'], 'invalid')
        self.assertEqual(self.validate(self.record(approval=None))[1]['status'], 'invalid')
        self.assertEqual(self.validate(self.record(
            approval={'approver': 'not-a-user', 'taskId': 't', 'decidedAt': '2026-12-13T00:00:00Z'}))[1]['status'],
            'invalid')

    def test_rejects_missing_and_unsanitized_records(self):
        self.assertEqual(self.validate({})[1]['status'], 'invalid')
        self.assertEqual(self.validate(self.record(sanitized=False))[1]['status'], 'invalid')
        leaky = self.record(environment={'type': 'disposable-sandbox', 'instance': 'started',
                                         'isolation': 'network-namespace', 'note': 'AKIA' + 'A' * 16})
        self.assertEqual(self.validate(leaky)[1]['status'], 'invalid')
        # AI reasoning alone can never claim observed impact.
        reasoned = self.validate(self.record(observedBy='ai-reasoning', kind='test-run'))
        self.assertEqual(reasoned[1]['status'], 'invalid')
        self.assertTrue(any('never reasoning' in issue for issue in reasoned[1]['issues']))

    def test_rejects_a_success_claim_on_an_incomplete_run(self):
        incomplete = self.record(status='incomplete')
        self.assertEqual(self.validate(incomplete)[1]['status'], 'invalid')
        self.assertTrue(any('incomplete' in issue for issue in self.validate(incomplete)[1]['issues']))

    def test_rejects_fix_validation_claims_on_regular_test_records(self):
        claim = self.record(kind='test-run', observedBy='external-report', outcome='passed',
                            provenance={'reference': 'ci-1', 'receivedAt': '2026-12-13T00:00:00Z'},
                            fixValidated=True, patch={'sha256': 'a' * 64},
                            transition={'baseline': {'outcome': 'impact-confirmed', 'status': 'complete'},
                                        'candidate': {'outcome': 'impact-not-demonstrated', 'status': 'complete'}})
        self.assertEqual(self.validate(claim)[1]['status'], 'invalid')

    def test_rejects_dummy_bearer_credentials_in_evidence(self):
        leaky = self.record(steps=[{'name': 'step', 'request': {'method': 'GET', 'path': '/a',
                                                                'headers': {'Authorization': 'Bearer dummy-cred-1'}},
                                   'response': {'status': 200}, 'met': True}])
        result = self.validate(leaky)[1]
        self.assertEqual(result['status'], 'invalid')
        redacted = self.record(steps=[{'name': 'step', 'request': {'method': 'GET', 'path': '/a',
                                                                  'headers': {'Authorization': '<redacted-reference>'}},
                                       'response': {'status': 200}, 'met': True}])
        self.assertEqual(self.validate(redacted)[1]['status'], 'valid')

    def test_hashes_the_whole_artifact_not_its_first_64mb(self):
        big = self.root / 'big.bin'
        with big.open('wb') as handle:
            for _ in range(66):
                handle.write(os.urandom(1024 * 1024))
        import hashlib
        full = hashlib.sha256()
        truncated = hashlib.sha256()
        with big.open('rb') as handle:
            data = handle.read()
        full.update(data)
        truncated.update(data[:64 * 1024 * 1024])
        self.assertNotEqual(full.hexdigest(), truncated.hexdigest())
        accepted = self.validate(self.record(artifacts=[{'name': 'big.bin', 'sha256': full.hexdigest(),
                                                         'path': str(big)}]))
        self.assertEqual(accepted[1]['status'], 'valid')
        rejected = self.validate(self.record(artifacts=[{'name': 'big.bin', 'sha256': truncated.hexdigest(),
                                                         'path': str(big)}]))
        self.assertEqual(rejected[1]['status'], 'invalid')

    def test_flags_stale_evidence_and_foreign_findings(self):
        other = 'b' * 40
        code, result = self.validate(self.record(revision=other))
        self.assertEqual((code, result['status']), (1, 'stale'))
        code, result = self.validate(self.record(), finding='fp-other')
        self.assertEqual((code, result['status']), (1, 'stale'))
        self.assertTrue(any(item.startswith('the record belongs') for item in result['issues']))


def hashlib_of(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == '__main__':
    if not shutil.which('git') or not shutil.which('unshare'):
        raise SystemExit('git and unshare are required')
    unittest.main()
