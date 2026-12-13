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

    def test_learn_cases_from_subproject_baseline(self):
        app = self.repo / 'apps' / 'web'
        app.mkdir(parents=True)
        (app / 'suite.py').write_text('''
from pathlib import Path
assert Path('ready').is_file()
assert not Path('result.xml').exists()
Path('result.xml').write_text("""<testsuite>
  <testcase classname="Web" name="greeting"><system-out>private log</system-out></testcase>
  <testcase classname="Web" name="optional"><skipped/></testcase>
  <testcase classname="Web" name="ambiguous"/><testcase classname="Web" name="ambiguous"/>
</testsuite>""")
''')
        self.git('add', 'apps')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'Add subproject')
        self.sha = self.git('rev-parse', 'HEAD')
        setup = 'from pathlib import Path; Path("ready").touch(); Path("result.xml").touch()'
        recipe = ['--workdir', 'apps/web', '--setup', json.dumps([sys.executable, '-c', setup]),
                  '--test', json.dumps([sys.executable, 'suite.py'])]
        baseline = subprocess.check_output([sys.executable, '-I', RUNNER, '--repo', self.repo,
                                            '--commit', self.sha, *recipe, '--list-cases', 'result.xml'], text=True)
        self.assertNotIn('private log', baseline)
        cases = json.loads(baseline)['baseline']['cases']
        self.assertEqual(cases, {'Web::greeting': 'passed', 'Web::optional': 'skipped', 'Web::ambiguous': 'not_checked'})
        selected = next(name for name, status in cases.items() if status == 'passed')
        report = self.check(PATCH, *recipe, '--runtime-case', selected, '--runtime-report', 'result.xml', code=0)
        self.assertEqual(report['runtime_transition'], ['passed', 'passed'])

    def test_named_runtime_result_must_be_fresh_unique_and_executed(self):
        options = ['--runtime-case', 'App::behavior', '--runtime-report', 'test.xml']
        write = '''
from pathlib import Path
body = '<failure/>' if Path('value.txt').read_text().strip() == 'old' else ''
Path('test.xml').write_text(f'<testsuite><testcase classname="App" name="behavior">{body}</testcase></testsuite>')
'''
        result = self.check(PATCH, *options, '--test', json.dumps([sys.executable, '-c', write]), code=0)
        self.assertEqual(result['runtime_transition'], ['failed', 'passed'])
        case = '<testcase classname="App" name="behavior"/>'
        stale = json.dumps([sys.executable, '-c', f'open("test.xml", "w").write({case!r})'])
        for xml in ('', '<testcase classname="App" name="behavior"><skipped/></testcase>', case * 2):
            command = f'open("test.xml", "w").write("<testsuite>" + {xml!r} + "</testsuite>")' if xml else 'pass'
            result = self.check(PATCH, *options, '--setup', stale, '--test', json.dumps([sys.executable, '-c', command]))
            self.assertEqual(result['status'], 'not_checked')
            self.assertNotIn('candidate', result)


if __name__ == '__main__':
    unittest.main()
