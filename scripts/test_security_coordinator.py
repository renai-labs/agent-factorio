"""Exercise review coordination against local Git histories and offline reader fixtures."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Barrier
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / 'templates/security-factory/space/apps/security-factory'
SPEC = importlib.util.spec_from_file_location('coordinate', ROOT / 'skills/security-sources/scripts/coordinate.py')
review = importlib.util.module_from_spec(SPEC)
with patch.object(sys, 'dont_write_bytecode', True):
    SPEC.loader.exec_module(review)


class Coordinator(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = {'alias': 'api', 'repository': 'https://example.invalid/team/api', 'branch': 'main',
                     'checkout': str(self.root), 'watch': ['deploy/*']}
        self.git('init', '-q', '-b', 'main')
        (self.root / 'deploy').mkdir()
        (self.root / 'deploy/old').write_text('first')
        (self.root / 'package-lock.json').write_text('pinned')
        self.first = self.commit()
        self.repo.update(previous=self.first, model_sha=self.first, sha=self.first)
        self.readers = SimpleNamespace(workers=3, osv=None)

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def commit(self):
        self.git('add', '.')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'Fixture')
        return self.git('rev-parse', 'HEAD')

    def test_model_and_review_checkpoints_are_independent(self):
        (self.root / 'deploy/old').rename(self.root / 'new')
        self.repo['sha'] = self.commit()
        change = review.changes(self.repo)
        self.assertEqual(change['changed'], ['deploy/old', 'new'])
        self.repo['previous'] = self.repo['sha']
        pending = review.changes(self.repo)
        self.assertEqual(pending['changed'], [])
        self.assertEqual(pending['model_changes'], ['deploy/old'])
        self.repo['model_sha'] = self.repo['sha']
        self.assertFalse(review.changes(self.repo)['model_review'])
        self.repo['previous'] = '0' * 40
        self.assertEqual(review.changes(self.repo)['mode'], 'full')

    def test_parallel_collection_uses_git_blob_and_keeps_other_repo_results(self):
        (self.root / 'package-lock.json').write_text('dirty working tree')
        self.repo['manifests'] = ['package-lock.json', 'package-lock.json', 'missing.lock']
        other = dict(self.repo, alias='web', repository='https://example.invalid/team/web',
                     manifests=['package-lock.json'])
        barrier = Barrier(2, timeout=5)

        def reader(command, source):
            barrier.wait()
            manifest = command[-1]
            self.assertEqual((Path(command[-2]) / manifest).read_text(), 'pinned')
            return {'status': 'complete', 'source': source, 'checked': {manifest: 1}, 'not_checked': [],
                    'findings': [{'advisories': ['CVE-example', 'other']}]}

        feed = {'status': 'complete', 'as_of': 'fixture', 'ids': {'CVE-example'}}
        with patch.object(review, 'kev', return_value=feed), patch.object(review, 'read_report', reader):
            result = review.coordinate({'kev': True, 'repositories': [self.repo, other]}, self.readers)
        repos = result['repositories']
        self.assertEqual(repos['api']['status'], 'partial')
        self.assertEqual(repos['web']['status'], 'complete')
        self.assertEqual(repos['web']['sources']['osv:package-lock.json']['findings'][0]['kev_matches'], ['CVE-example'])
        self.assertNotIn('ids', result['kev'])

    def test_missing_report_and_invalid_sha_are_not_clean(self):
        self.repo.update(sha='HEAD', deepsec=[{'type': 'json', 'path': 'missing', 'project': 'demo'}])
        result = review.coordinate({'repositories': [self.repo]}, SimpleNamespace(workers=2, deepsec=None))
        self.assertEqual(result['repositories']['api']['status'], 'not_checked')

    def test_duplicate_scope_refused(self):
        with self.assertRaises(ValueError):
            review.coordinate({'repositories': [self.repo, dict(self.repo, alias='second')]}, self.readers)

    def test_diff_alone_is_not_a_security_check(self):
        report = review.coordinate({'repositories': [self.repo]}, self.readers)
        self.assertEqual(report['repositories']['api']['status'], 'not_checked')


if __name__ == '__main__':
    unittest.main()
