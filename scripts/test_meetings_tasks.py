"""Run the packaged helpers with synthetic meeting data, without contacting a provider."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/meetings-to-tasks/space/apps/meeting-coordination/skills'
DATE = SKILLS / 'action-extraction/scripts/deadline.py'
SEND = SKILLS / 'task-publishing/scripts/delivery.py'
REMIND = SKILLS / 'follow-up-tracking/scripts/reminders.py'


def operation(**changes):
    return dict(dict(kind='task', item='launch:A1', target='ren:space-a', version='meeting-42:v1',
                     action='create', payload={'title': 'Send the revised deck'}), **changes)


class Meetings(unittest.TestCase):
    def run_helper(self, script, *args, data=None, valid=True):
        result = subprocess.run([sys.executable, '-I', script, *args], input=json.dumps(data),
                                text=True, capture_output=True)
        if not valid:
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('Traceback', result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def due(self, phrase, at='2026-12-14T23:30:00Z', zone='Europe/Berlin'):
        return self.run_helper(DATE, '--at', at, '--zone', zone, '--phrase', phrase)

    def test_deadlines_use_the_meeting_local_day_without_making_up_a_time(self):
        self.assertEqual(self.due('tomorrow'), {'date': '2026-12-16'})
        self.assertEqual(self.due('tomorrow', zone='America/New_York'), {'date': '2026-12-15'})
        self.assertEqual(self.due('tomorrow', at='2026-03-28T22:59:00Z'), {'date': '2026-03-29'})
        self.assertEqual(self.due('2026-12-18'), {'date': '2026-12-18'})
        self.assertEqual(self.due('2026-12-16T09:00:00+05:30'), {'dueAt': '2026-12-16T03:30:00Z'})

    def test_missing_ambiguous_and_contradictory_deadlines(self):
        self.assertEqual(self.due(''), {})
        for phrase in ('next Friday', 'before our next sync', '2026-12-16T09:00', '2026-02-30', '2026-12-10'):
            self.assertIn('review', self.due(phrase))
        self.assertIn('review', self.due('tomorrow', at='2026-12-14T23:30'))
        self.assertIn('review', self.due('today', zone='Unknown/Zone'))

    def test_a_changed_task_or_destination_needs_fresh_permission(self):
        preview = self.run_helper(SEND, data={'operation': operation()})
        self.assertEqual(preview['next'], 'review')
        for change in [dict(kind='recap'), dict(target='ren:space-b'), dict(item='launch:A2'),
                       dict(payload={'title': 'Send deck', 'ownerId': 'user-b'}), dict(version='meeting-42:v2')]:
            new = self.run_helper(SEND, data=dict(operation=operation(**change), approved=preview['digest']))
            self.assertEqual(new['next'], 'review')
        confirmed = self.run_helper(SEND, data=dict(operation=operation(), approved=preview['digest']))
        self.assertEqual(confirmed['next'], 'reserve')

    def test_same_commitment_survives_another_meeting_and_interrupted_writes(self):
        first = self.run_helper(SEND, data={'operation': operation()})
        later = operation(version='meeting-43:v1', payload={'title': 'Send the deck to the team'})
        second = self.run_helper(SEND, data={'operation': later})
        self.assertEqual(first['key'], second['key'])
        prior = dict(key=first['key'], state='confirmed', digest=first['digest'], remoteId='T1')
        self.assertEqual(self.run_helper(SEND, data=dict(operation=later, approved=second['digest'], prior=prior))['next'], 'conflict')
        for state, expected in [('confirmed', 'skip'), ('writing', 'reconcile'), ('unknown', 'reconcile'),
                                ('queued', 'reconcile'), ('failed-no-effect', 'reclaim')]:
            receipt = dict(prior, state=state, remoteId='T1' if state == 'confirmed' else None)
            result = self.run_helper(SEND, data=dict(operation=operation(), approved=first['digest'], prior=receipt))
            self.assertEqual(result['next'], expected)

    def test_protects_a_human_edit_and_keeps_recap_retries_independent(self):
        update = operation(action='update', remoteId='T1', base='v1')
        preview = self.run_helper(SEND, data=dict(operation=update, current='v1'))
        changed = self.run_helper(SEND, data=dict(operation=update, current='v2', approved=preview['digest']))
        self.assertEqual(changed['next'], 'conflict')
        self.run_helper(SEND, data={'operation': operation(action='update')}, valid=False)
        def recap(target):
            return self.run_helper(SEND, data={'operation': operation(kind='recap', item='meeting-42', target=target)})
        self.assertNotEqual(recap('slack:team')['key'], recap('mail:team')['key'])

    def test_reminders_group_only_verified_open_work_by_current_owner(self):
        task = dict(id='T1', owner='maya', state='open', verified=True)
        data = dict(now='2026-12-15T07:00Z', start='2026-12-15T11:00Z', leadMinutes=240, canceled=False,
                    recipients=['maya'], tasks=[task, task, dict(task, id='T2', state='blocked'),
                    dict(task, id='T3', state='done'), dict(task, id='T4', verified=False),
                    dict(task, id='T5', owner='other'), dict(task, id='T6', state='dismissed')])
        self.assertEqual(self.run_helper(REMIND, data=data), {'maya': ['T1', 'T2']})
        for changes in [dict(canceled=True), dict(recipients=[]), dict(now='2026-12-15T11:00Z'),
                        dict(now='2026-12-15T06:59Z'), dict(start='2026-12-16T11:00Z')]:
            self.assertEqual(self.run_helper(REMIND, data=dict(data, **changes)), {})
        self.run_helper(REMIND, data=dict(data, tasks=[task, dict(task, owner='other')]), valid=False)
        self.run_helper(REMIND, data=dict(data, start='2026-12-15T11:00'), valid=False)


if __name__ == '__main__':
    unittest.main()
