"""Exercise the template's read-only Git comparison and per-destination receipts."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/release-notes/space/apps/release-notes/skills'
CHANGES = SKILLS / 'release-tracking/scripts/changes.py'
RECEIPT = SKILLS / 'release-publishing/scripts/receipt.py'


class History(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.invalid')
        self.base = self.commit('Initial release')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True).strip()

    def commit(self, title):
        (self.repo / 'feature').write_text(title)
        self.git('add', 'feature')
        self.git('commit', '-qm', title)
        return self.git('rev-parse', 'HEAD')

    def compare(self, head, base=None, code=0):
        start = ['--first'] if base is None else ['--base', base]
        proc = subprocess.run([sys.executable, '-I', CHANGES, '--repo', self.repo, '--head', head, *start],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout)

    def test_shipped_range_excludes_later_merges_and_local_edits(self):
        self.git('switch', '-qc', 'feature')
        change = self.commit('Add search')
        self.git('switch', '-q', 'main')
        self.git('merge', '--no-ff', '-qm', 'Merge search', 'feature')
        shipped = self.git('rev-parse', 'HEAD')
        self.commit('Still in preview')
        (self.repo / 'feature').write_text('local work')
        self.assertEqual([row['sha'] for row in self.compare(shipped, self.base)['commits']], [change, shipped])
        self.assertEqual(self.compare(shipped, shipped)['commits'], [])
        self.assertEqual((self.repo / 'feature').read_text(), 'local work')

    def test_reverted_cherry_pick_has_history_but_no_net_change(self):
        self.git('switch', '-qc', 'feature')
        change = self.commit('Add search')
        self.git('switch', '-q', 'main')
        self.git('cherry-pick', '-x', change)
        self.git('revert', '--no-edit', 'HEAD')
        report = self.compare(self.git('rev-parse', 'HEAD'), self.base)
        self.assertFalse(report['tree_changed'])
        landed, undo = report['commits']
        self.assertEqual(landed['cherry_pick_of'], change)
        self.assertEqual(undo['reverts'], landed['sha'])

    def test_unknown_or_divergent_history_is_not_a_clean_release(self):
        self.git('switch', '-qc', 'other')
        other = self.commit('Other line')
        self.git('switch', '-q', 'main')
        head = self.commit('Main line')
        for base in [other, '0' * 40, 'HEAD']:
            self.assertEqual(self.compare(head, base, 1)['status'], 'incomplete')
        self.assertEqual(len(self.compare(head)['commits']), 2)


class Delivery(unittest.TestCase):
    def test_edit_invalidates_approval_without_creating_a_new_delivery(self):
        def receipt(copy, target='docs:team:updates', edition='release:main:2.8'):
            return json.loads(subprocess.check_output([
                sys.executable, '-I', RECEIPT, '--product', 'web', '--edition', edition,
                '--format', 'customer:en', '--target', target], input=copy, text=True))

        original, edited = receipt('First draft'), receipt('Revised draft')
        self.assertEqual(original['key'], edited['key'])
        self.assertNotEqual(original['digest'], edited['digest'])
        self.assertNotEqual(original['key'], receipt('First draft', 'chat:team:updates')['key'])
        self.assertNotEqual(original['key'], receipt('First draft', edition='weekly:main:2026-W50')['key'])


if __name__ == '__main__':
    unittest.main()
