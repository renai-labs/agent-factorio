"""Exercise the sandbox launch boundary without opening a browser or requiring an account."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/bug-triage-and-reproduction/space/apps/bug-intelligence/skills'
DRIVER = SKILLS / 'bug-reproduction/scripts/browser.sh'


class LocalSession(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        # Inspect what a child process actually receives, including inherited settings.
        probe = self.root / 'agent-browser'
        probe.write_text('''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(args[args.index('--config') + 1]) as f:
    print(json.dumps([args, json.load(f), list(os.environ)]))
''')
        probe.chmod(0o700)

    def invoke(self, *args, session='triage-f82c13'):
        return subprocess.run(['bash', DRIVER, session, *args], cwd=self.root, text=True, capture_output=True,
                              env=dict(HOME=str(self.root), PATH=str(self.root) + ':' + os.defpath,
                                       AGENT_BROWSER_PROVIDER='remote', AGENT_BROWSER_AUTO_CONNECT='1',
                                       AGENT_BROWSER_RESTORE='shared', AGENT_BROWSER_CONFIG='supplied.json',
                                       AGENT_BROWSER_SESSION='other', HTTPS_PROXY='http://proxy.example.org'))

    def test_local_app_and_diagnostics_share_only_the_requested_session(self):
        for action in [('open', 'http://127.0.0.1:4173/import'), ('open', 'http://localhost:8080'),
                       ('snapshot', '-i'), ('click', '@e3'), ('fill', '@e2', 'sample; $(echo test)'),
                       ('network', 'requests', '--type', 'xhr,fetch'), ('record', 'start', 'demo.webm'),
                       ('record', 'stop'), ('screenshot', 'after.png'), ('close',)]:
            with self.subTest(action=action):
                result = self.invoke(*action)
                self.assertEqual(result.returncode, 0, result.stderr)
                args, config, env = json.loads(result.stdout)
                self.assertEqual(args[args.index('--session') + 1], 'triage-f82c13')
                self.assertEqual(set(args[args.index('--allowed-domains') + 1].split(',')), {'localhost', '127.0.0.1'})
                self.assertEqual(args[-len(action):], list(action))
                self.assertEqual(config, {})
                self.assertFalse(any(k.startswith('AGENT_BROWSER_') or k.endswith('_PROXY') for k in env))
                self.assertFalse(Path(args[args.index('--config') + 1]).exists())

    def test_remote_origins_and_cli_overrides_never_reach_driver(self):
        for args in [('open', 'https://example.org'), ('open', 'http://localhost.example.org:8080'),
                     ('open', 'http://localhost:8080@example.org/'), ('open', 'file:///etc/passwd'),
                     ('open', 'http://127.0.0.1:3000/', '--provider', 'remote'), ('close', '--all'),
                     ('snapshot', '--session=someone-else'), ('record', 'start', 'a.webm', 'https://example.org'),
                     ('network', 'route', '*', '--abort'), ('connect', '9222'), ('fill', '@e1', '-p')]:
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
        self.assertEqual(self.invoke('close', session='default').returncode, 2)


if __name__ == '__main__':
    unittest.main()
