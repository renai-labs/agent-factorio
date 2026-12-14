"""Exercise the offline planning helpers using the same JSON interface as the agent."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/specs-and-ticket-planning/space/apps/planning-intelligence/skills'
GRAPH = SKILLS / 'dependency-mapping/scripts/plan.py'
GATE = SKILLS / 'plan-publishing/scripts/publication.py'


def ticket(key, requirement, *needs, action='create', **extra):
    return dict(id=key, action=action, covers=[requirement], verifies=[requirement],
                dependsOn=list(needs), **extra)


def operation(**changes):
    return dict(dict(plan='saved', version='v1', kind='ticket', item='T1', target='ren:space-a',
                     action='create', payload={'title': 'Save templates', 'description': 'Only for signed-in people.'}),
                **changes)


class Planning(unittest.TestCase):
    def run_helper(self, script, data, valid=True):
        result = subprocess.run([sys.executable, '-I', script], input=json.dumps(data), text=True, capture_output=True)
        if not valid:
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('Traceback', result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_reuse_partial_approval_and_transitive_blockers(self):
        data = dict(requirements=['R1', 'R2', 'R3'], tickets=[
            ticket('T3', 'R3', 'T2'), ticket('T2', 'R2', 'T1'),
            ticket('T1', 'R1', action='reuse', remoteId='ENG-10'), ticket('T4', 'R3', 'T3'),
            ticket('T5', 'R2', 'T1', action='update', remoteId='ENG-20')])
        preview = self.run_helper(GRAPH, data)
        self.assertEqual(preview['waves'], [['T2', 'T5'], ['T3'], ['T4']])
        self.assertEqual(preview['selected'], [])
        partial = self.run_helper(GRAPH, dict(data, approved=['T3', 'T4', 'T5']))
        self.assertEqual(partial['selected'], ['T5'])
        self.assertEqual(partial['held'], {'T3': ['T2'], 'T4': ['T3']})
        self.assertEqual(partial['remaining'], ['R2', 'R3'])

    def test_partial_approval_does_not_complete_a_shared_requirement(self):
        data = dict(requirements=['R1'], tickets=[ticket('web', 'R1'), ticket('mobile', 'R1')])
        self.assertEqual(self.run_helper(GRAPH, dict(data, approved=['web']))['remaining'], ['R1'])
        self.assertEqual(self.run_helper(GRAPH, dict(data, approved=['web', 'mobile']))['remaining'], [])

    def test_reports_missing_checks_and_excludes_deferred_work(self):
        data = dict(requirements=['R1', 'R2', 'R3'], tickets=[
            dict(ticket('T1', 'R1'), verifies=[]), ticket('T2', 'R2', action='defer'),
            ticket('T3', 'R3', 'T2')], approved=['T1', 'T3'])
        plan = self.run_helper(GRAPH, data)
        self.assertEqual(plan['gaps'], {'R1': ['verification'], 'R2': ['implementation', 'verification']})
        self.assertEqual(plan['held'], {'T3': ['T2']})
        self.assertEqual(plan['selected'], ['T1'])

    def test_invalid_graphs_never_produce_an_order(self):
        first = ticket('T1', 'R1')
        for rows in [[first, first], [ticket('T1', 'R1', 'missing')], [ticket('T1', 'R1', 'T1')],
                     [ticket('T1', 'R1', 'T2'), ticket('T2', 'R1', 'T1')], [ticket('T1', 'unknown')],
                     [ticket('T1', 'R1', action='reuse')], [dict(first, covers='R1')],
                     [ticket('T1', 'R1', action='update', remoteId='X'), ticket('T2', 'R1', action='reuse', remoteId='X')]]:
            with self.subTest(rows=rows):
                self.run_helper(GRAPH, dict(requirements=['R1'], tickets=rows), valid=False)
        self.run_helper(GRAPH, dict(requirements=['R1'], tickets=[first], approved=['T9']), valid=False)

    def test_approval_is_bound_to_the_exact_operation(self):
        review = self.run_helper(GATE, {'operation': operation()})
        self.assertEqual(review['next'], 'review')
        approve = review['digest']
        for changes in [dict(payload={'title': 'New text'}), dict(target='ren:space-b'), dict(version='v2'),
                        dict(item='T2'), dict(kind='spec'), dict(plan='other')]:
            revised = self.run_helper(GATE, dict(operation=operation(**changes), approved=approve))
            self.assertEqual(revised['next'], 'review')
        same = self.run_helper(GATE, dict(operation=operation(), approved=approve))
        self.assertEqual(same['next'], 'reserve')

    def test_partial_failure_cannot_recreate_an_existing_ticket(self):
        old = self.run_helper(GATE, {'operation': operation()})
        for state, expected in [('writing', 'reconcile'), ('unknown', 'reconcile'),
                                ('confirmed', 'skip'), ('failed-no-effect', 'reclaim')]:
            prior = dict(key=old['key'], state=state, digest=old['digest'], remoteId='ENG-20' if state == 'confirmed' else None)
            result = self.run_helper(GATE, dict(operation=operation(), approved=old['digest'], prior=prior))
            self.assertEqual(result['next'], expected)
        changed = operation(version='v2', payload={'title': 'Shared favorites'})
        fresh = self.run_helper(GATE, dict(operation=changed))
        self.assertEqual(old['key'], fresh['key'])
        for state, expected in [('confirmed', 'use-update'), ('unknown', 'reconcile')]:
            prior = dict(key=old['key'], state=state, digest=old['digest'], remoteId='ENG-20')
            self.assertEqual(self.run_helper(GATE, dict(operation=changed, approved=fresh['digest'], prior=prior))['next'], expected)

    def test_human_edits_or_wrong_remote_hold_updates(self):
        change = operation(action='update', remoteId='ENG-20', base='rev7', payload={'description': 'New criteria'})
        review = self.run_helper(GATE, dict(operation=change, current='rev7'))
        args = dict(operation=change, approved=review['digest'], current='rev7')
        self.assertEqual(self.run_helper(GATE, args)['next'], 'reserve')
        self.assertEqual(self.run_helper(GATE, dict(args, current='rev8'))['next'], 'conflict')
        prior = dict(key=review['key'], state='confirmed', remoteId='ENG-19', digest='a' * 64)
        self.assertEqual(self.run_helper(GATE, dict(args, prior=prior))['next'], 'conflict')
        prior['remoteId'] = 'ENG-20'
        self.assertEqual(self.run_helper(GATE, dict(args, prior=prior))['next'], 'reclaim')
        prior['key'] = 'b' * 64
        self.assertEqual(self.run_helper(GATE, dict(args, prior=prior))['next'], 'reconcile')
        self.run_helper(GATE, dict(operation=operation(action='update')), valid=False)


if __name__ == '__main__':
    unittest.main()
