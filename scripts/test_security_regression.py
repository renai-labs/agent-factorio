"""Exercise the packaged regression helper against a throwaway, offline Git fixture."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1] / 'templates/security-factory/space/apps/security-factory'
RUNNER = ROOT / 'skills/security-regression/scripts/regression.py'
PATCH = '--- a/value.txt\n+++ b/value.txt\n@@ -1 +1 @@\n-old\n+new\n'


class Regression(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        self.git('init', '-q')
        (self.repo / 'value.txt').write_text('old\n')
        (self.repo / 'test.py').write_text(
            'from pathlib import Path\nimport os\n'
            'assert "SAMPLE_SECRET" not in os.environ\n'
            'assert not Path("test-artifact").exists()\n'
            'Path("test-artifact").touch()\n'
            'print("private log")\n'
            'assert Path("value.txt").read_text() == "new\\n"\n'
        )
        self.git('add', '.')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'Fixture')
        self.sha = self.git('rev-parse', 'HEAD')
        (self.repo / 'value.txt').write_text('uncommitted\n')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True).strip()

    def check(self, patch, *options, code=1):
        proc = subprocess.run([sys.executable, '-I', RUNNER, '--repo', self.repo, '--commit', self.sha,
                               '--test', json.dumps([sys.executable, 'test.py']), '--patch', *options],
                              input=patch, text=True, capture_output=True,
                              env={**os.environ, 'SAMPLE_SECRET': 'private log'})
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertNotIn('private log', proc.stdout + proc.stderr)
        self.assertEqual((self.repo / 'value.txt').read_text(), 'uncommitted\n')
        self.assertEqual(self.git('status', '--porcelain'), 'M value.txt')
        return json.loads(proc.stdout)

    def test_pinned_snapshots_and_patch_outcomes(self):
        report = self.check(PATCH, code=0)
        self.assertEqual(report['baseline']['test']['status'], 'failed')
        self.assertEqual(report['status'], 'candidate_passed')
        self.assertEqual(self.check(PATCH.replace('+new', '+other'))['status'], 'candidate_failed')

    def test_missing_setup_or_invalid_patch_cannot_pass(self):
        self.assertEqual(self.check('bad diff')['status'], 'not_checked')
        setup = self.check(PATCH, '--setup', '["missing-example-tool"]')
        self.assertEqual(setup['baseline']['setup']['status'], 'unavailable')
        self.assertNotIn('candidate', setup)

    def test_timeout_is_inconclusive(self):
        result = self.check(PATCH, '--timeout', '1', '--setup', json.dumps([sys.executable, '-c', 'import time; time.sleep(10)']))
        self.assertEqual(result['status'], 'not_checked')
        self.assertEqual(result['baseline']['setup']['status'], 'timeout')


if __name__ == '__main__':
    unittest.main()
