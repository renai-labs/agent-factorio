"""Exercise the citation helper against a local read-only reference layout."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/ask-the-codebase/space/apps/codebase-intelligence/skills'
CITE = SKILLS / 'codebase-qa/scripts/cite.py'
SHA = '0123456789abcdef' * 2 + '01234567'


class Citations(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'references/github.com/acme/web' / SHA[:12]
        self.root.mkdir(parents=True)
        self.path = 'src/price #1%.ts'
        self.source = self.root / self.path
        self.source.parent.mkdir()
        self.source.write_bytes(b'// private marker\r\nexport function price() {\r\n  return 42\r\n}')

    def cite(self, path=None, start=2, end=3, commit=SHA, valid=True):
        args = [sys.executable, '-I', CITE, '--root', self.root, '--path', path or self.path,
                '--start', str(start), '--end', str(end), '--anchor', 'price(']
        if commit:
            args.extend(['--commit', commit])
        proc = subprocess.run(args, text=True, capture_output=True)
        self.assertNotIn('private marker', proc.stdout + proc.stderr)
        self.assertNotIn(str(self.root), proc.stdout + proc.stderr)
        if not valid:
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertEqual(proc.stdout, '')
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_pins_the_observed_range_and_escapes_the_path(self):
        link = f'https://github.com/acme/web/blob/{SHA}/src/price%20%231%25.ts'
        self.assertEqual(self.cite()['url'], link + '#L2-L3')
        self.assertEqual(self.cite(end=2)['url'], link + '#L2')

    def test_links_the_snapshot_prefix_and_refuses_a_different_commit(self):
        observed = self.cite(commit=None)
        self.assertEqual(observed['revision'], SHA[:12])
        self.assertEqual(observed['url'], f'https://github.com/acme/web/blob/{SHA[:12]}/src/price%20%231%25.ts#L2-L3')
        for revision in ('main', SHA[:12], 'a' * 40):
            self.cite(commit=revision, valid=False)

    def test_rejects_stale_lines_and_nonexistent_ranges(self):
        for start, end in [(0, 3), (3, 2), (3, 4), (2, 5)]:
            self.cite(start=start, end=end, valid=False)
        self.source.write_text('// new header\n// more context\n// moved\nexport function price() {}')
        self.cite(valid=False)

    def test_cannot_cite_files_outside_the_snapshot_or_secret_files(self):
        outside = self.root.parent / 'other.ts'
        outside.write_bytes(self.source.read_bytes())
        (self.root / 'linked.ts').symlink_to(outside)
        (self.root / 'folder').symlink_to(self.root.parent, target_is_directory=True)
        (self.root / '.env.local').write_bytes(self.source.read_bytes())
        for path in ('../other.ts', str(outside), 'linked.ts', 'folder/other.ts', '.env.local'):
            self.cite(path=path, valid=False)


if __name__ == '__main__':
    unittest.main()
