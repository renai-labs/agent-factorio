"""Exercise the bundled impact scan against real Git histories, without a provider account."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/documentation-sync/space/apps/documentation-intelligence/skills'
SCRIPT = SKILLS / 'documentation-analysis/scripts/impact.py'


class Impact(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / 'source'
        self.repo.mkdir()
        self.git('init', '-q')
        self.write('src/auth/cli.py', 'TIMEOUT = 30')
        self.write('docs/login.md', 'See `src/auth/cli.py`. Default: 30 seconds.')
        self.write('README.md', 'See [login](docs/login.md).')
        self.base = self.commit('base')

    def git(self, *args):
        return subprocess.check_output(['git', '-C', self.repo, '-c', 'user.name=Fixture',
                                        '-c', 'user.email=fixture@example.org', '-c', 'commit.gpgsign=false',
                                        *args], text=True).strip()

    def write(self, path, text):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding='utf-8')

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def scan(self, head, mapping=None, *, base=None, invalid=False):
        cmd = [sys.executable, '-I', SCRIPT, '--repo', self.repo, '--source', 'app',
               '--base', base or self.base, '--head=' + head]
        if mapping is not None:
            path = self.root / 'documentation-map.csv'
            with path.open('w', encoding='utf-8-sig', newline='') as out:
                writer = csv.writer(out)
                writer.writerow(['source', 'path', 'target', 'document'])
                writer.writerows(mapping)
            cmd += ['--map', path]
        result = subprocess.run(cmd, text=True, capture_output=True)
        if invalid:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)['status'], 'incomplete')
            return
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_scan_without_map_uses_committed_evidence_not_working_files(self):
        self.write('src/auth/cli.py', 'TIMEOUT = 60')
        self.write('docs/login.md', 'See `src/auth/cli.py`. Default: 60 seconds.')
        head = self.commit('new timeout and guide')
        self.write('docs/login.md', 'uncommitted edit')
        self.write('draft.md', 'src/auth/cli.py')
        before = self.git('status', '--porcelain')
        result = self.scan(head)
        self.assertEqual(result['candidates'], [
            dict(target='app', document='README.md', reasons=['reference:docs/login.md']),
            dict(target='app', document='docs/login.md', reasons=['changed', 'reference:src/auth/cli.py']),
        ])
        self.assertEqual(self.git('status', '--porcelain'), before)
        self.assertFalse((self.root / 'documentation-map.csv').exists())

    def test_map_matches_exact_path_or_directory_on_both_sides_of_rename(self):
        self.git('mv', 'src/auth/cli.py', 'src/login tools.py')
        head = self.commit('move')
        result = self.scan(head, [('app', 'src/auth/', 'site', 'docs/api, v2.mdx'),
                                  ('app', 'src/login tools.py', 'wiki', 'page-12'),
                                  ('other', 'src/auth/', 'site', 'wrong.md'),
                                  ('app', 'src/auth', 'site', 'also-wrong.md')])
        self.assertEqual({row['document'] for row in result['candidates']},
                         {'docs/login.md', 'docs/api, v2.mdx', 'page-12'})
        self.assertEqual(result['changes'][0]['from'], 'src/auth/cli.py')
        self.assertEqual(result['changes'][0]['path'], 'src/login tools.py')

    def test_deleted_page_surfaces_inbound_links(self):
        self.git('rm', 'docs/login.md')
        result = self.scan(self.commit('remove login guide'))
        self.assertIn('README.md', [item['document'] for item in result['candidates']])
        self.assertEqual(result['changes'][0]['status'], 'D')

    def test_unmapped_change_is_visible_and_reverts_cancel(self):
        self.write('api/limits.json', '{"limit": 120}')
        changed = self.commit('new API')
        result = self.scan(changed)
        self.assertEqual(result['changes'][0]['path'], 'api/limits.json')
        self.assertEqual(result['candidates'], [])
        self.git('revert', '--no-edit', changed)
        self.assertEqual(self.scan(self.git('rev-parse', 'HEAD'))['changes'], [])

    def test_unknown_or_diverged_history_and_unsafe_mappings_are_incomplete(self):
        self.write('docs/guide.md', 'New')
        head = self.commit('first line')
        self.git('checkout', '-q', '--detach', self.base)
        self.write('docs/v2.md', 'Other line')
        other = self.commit('second line')
        self.scan(other, base=head, invalid=True)
        for value in ['HEAD', '0' * 40, '--help']:
            self.scan(value, invalid=True)
        for path in ['../other', '/absolute', 'docs/../../secret', 'https://example.org']:
            self.scan(head, [('app', 'docs/', 'site', path)], invalid=True)


if __name__ == '__main__':
    unittest.main()
