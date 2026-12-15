"""Run the same isolated Python entry points that ship inside the template."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/team-status/space/apps/team-status/skills'
WINDOW = SKILLS / 'activity-collection/scripts/window.py'
BLOCKERS = SKILLS / 'progress-reconciliation/scripts/blockers.py'
RECEIPT = SKILLS / 'digest-delivery/scripts/receipt.py'


class TeamStatus(unittest.TestCase):
    def invoke(self, script, *args, text='', valid=True):
        result = subprocess.run([sys.executable, '-I', script, *args], input=text, text=True, capture_output=True)
        if not valid:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_monday_preview_spans_weekend_and_clock_change(self):
        args = ['--zone', 'America/New_York', '--end', '2026-03-09T09:00:00-04:00']
        daily = self.invoke(WINDOW, '--cadence', 'daily', *args)
        weekly = self.invoke(WINDOW, '--cadence', 'weekly', *args)
        self.assertEqual(daily['start'], '2026-03-06T14:00:00Z')
        self.assertEqual(daily['end'], '2026-03-09T13:00:00Z')
        self.assertEqual(weekly['start'], '2026-03-02T14:00:00Z')

    def test_recovery_uses_last_complete_checkpoint_and_rejects_replay(self):
        args = ['--zone', 'Asia/Kolkata', '--cadence', 'daily', '--end', '2026-12-15T03:30:00Z']
        window = self.invoke(WINDOW, *args, '--since', '2026-12-10T09:00:00+05:30')
        self.assertEqual(window['start'], '2026-12-10T03:30:00Z')
        for invalid in (window['end'], '2026-12-16T09:00:00Z', '2026-12-14T09:00:00'):
            self.invoke(WINDOW, *args, '--since', invalid, valid=False)

    def test_blockers_reopen_and_cleared_items_expire(self):
        def event(key, day, state):
            return dict(id=key, at=f'2026-12-{day}T09:00:00Z', state=state, source=f'board:{key}:{day}')

        events = [event('legal', 13, 'blocked'), event('legal', 11, 'cleared'), event('legal', 10, 'blocked'),
                  event('design', 11, 'cleared'), event('design', 10, 'blocked'), event('ops', 10, 'blocked'),
                  event('ops', 13, 'blocked'), event('ops', 14, 'cleared'), event('old', 10, 'cleared'),
                  event('unknown', 10, 'blocked')]
        data = dict(start='2026-12-11T09:00:00Z', end='2026-12-14T09:00:00Z',
                    checked=['legal', 'design', 'ops', 'old'], events=events + [events[0]])
        items = self.invoke(BLOCKERS, text=json.dumps(data))
        self.assertEqual({k: v['status'] for k, v in items.items()},
                         {'legal': 'new', 'design': 'cleared', 'ops': 'ongoing', 'unknown': 'unknown'})
        self.assertEqual(items['legal']['hours'], 24)
        self.assertEqual(items['ops']['hours'], 96)
        self.assertEqual(items['design']['source'], 'board:design:11')
        self.assertNotIn('hours', items['unknown'])

    def test_conflicting_blocker_evidence_needs_review(self):
        data = dict(start='2026-12-11T00:00Z', end='2026-12-12T00:00Z', checked=['ops'], events=[
            dict(id='ops', at='2026-12-11T03:00Z', state='blocked', source='board:1'),
            dict(id='ops', at='2026-12-11T04:00+01:00', state='cleared', source='chat:2')])
        self.assertEqual(self.invoke(BLOCKERS, text=json.dumps(data))['ops']['status'], 'unknown')

    def test_retries_do_not_resend_or_reuse_approval(self):
        def key(kind='daily', target='chat:1:2', text='Draft', *options):
            return self.invoke(RECEIPT, '--plan', 'launch', '--kind', kind, '--edition', '2026-12-11T09:00:00Z',
                               '--target', target, *options, text=text)

        first = key()
        self.assertEqual(first['action'], 'reserve')
        for kind in ('weekly', 'check-in', 'one-off'):
            self.assertNotEqual(first['key'], key(kind)['key'])
        self.assertNotEqual(first['key'], key(target='chat:1:3')['key'])
        for state, action in [('sent', 'skip'), ('sending', 'reconcile'), ('queued', 'reconcile'),
                              ('unknown', 'reconcile'), ('failed-no-effect', 'reclaim')]:
            retry = key('daily', 'chat:1:2', 'Draft', '--prior', state, '--digest', first['digest'])
            self.assertEqual(retry['action'], action)
        revised = key('daily', 'chat:1:2', 'Edited', '--prior', 'sent', '--digest', first['digest'])
        self.assertEqual(revised['key'], first['key'])
        self.assertNotEqual(revised['digest'], first['digest'])
        self.assertEqual(revised['action'], 'review')


if __name__ == '__main__':
    unittest.main()
