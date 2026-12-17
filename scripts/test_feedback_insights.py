"""Exercise the bundled helpers using synthetic feedback and a disposable Drive folder."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'templates/feedback-to-insights/space/apps/feedback-intelligence/skills'
STORE = SKILLS / 'feedback-management/scripts/feedback.py'
GATE = SKILLS / 'insight-reporting/scripts/delivery.py'
WINDOW = dict(prior='2026-10-01', start='2026-11-01', end='2026-12-01', zone='UTC', cadence='monthly')


def record(key, customer='c1', theme='export', at='2026-11-10T09:00:00Z', **extra):
    return dict(dict(id=key, source='help', record_id=key, observed_at=at, updated_at=at, customer_id=customer,
                     theme_id=theme, area='reports', kind='friction', sentiment='negative', severity=1,
                     summary='Export takes too long', taxonomy='v1'), **extra)


class Feedback(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.themes = [dict(theme_id='export', name='Slow exports', updated_at='2026-11-11T09:00:00Z'),
                       dict(theme_id='login', name='Login failure', updated_at='2026-11-11T09:00:00Z')]

    def run_helper(self, data, *args, script=STORE, valid=True):
        result = subprocess.run([sys.executable, '-I', script, *args], input=json.dumps(data), text=True, capture_output=True)
        if not valid:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)
            self.assertEqual(result.stdout, '')
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def ingest(self, rows, **data):
        return self.run_helper(dict(themes=self.themes, records=rows, **data), self.root, '--apply')

    def rows(self, file):
        with (self.root / file).open(encoding='utf-8', newline='') as source:
            return list(csv.DictReader(source))

    def test_preview_does_not_write_and_replay_does_not_inflate_reach(self):
        items = [record('a'), record('b'), record('c', 'c2'), record('d', ''),
                 record('echo', source='chat', duplicate_of='a'), record('a')]
        preview = self.run_helper(dict(themes=self.themes, records=items, window=WINDOW), self.root)
        self.assertEqual(list(self.root.iterdir()), [])
        self.ingest(items)
        again = self.ingest(items, window=WINDOW)
        self.assertEqual(preview['ranking'], again['ranking'])
        self.assertEqual(len(self.rows('records/2026-11.csv')), 5)
        top = again['ranking'][0]
        self.assertEqual((top['mentions'], top['customers'], top['unmatched']), (4, 2, 1))
        self.assertEqual((top['raw_mentions'], top['paying_customers'], top['unknown_plan_customers']), (5, 0, 2))
        self.assertEqual(top['trend'], 'new')

    def test_two_issues_per_message_revisions_and_quoted_csv(self):
        issue = record('m1:p1', record_id='m1', summary='Slow, even with "small" files\nRetry works')
        second = record('m1:p2', theme='login', record_id='m1', summary='=SUM(1,2)')
        self.ingest([issue, second])
        rows = {r['id']: r for r in self.rows('records/2026-11.csv')}
        self.assertEqual(rows['m1:p1']['summary'], issue['summary'])
        self.assertTrue(rows['m1:p2']['summary'].startswith("'="))
        self.ingest([dict(issue, summary='Confirmed', updated_at='2026-12-01T00:00:00Z')])
        self.ingest([issue])
        self.assertEqual(self.rows('records/2026-11.csv')[0]['summary'], 'Confirmed')
        self.assertFalse((self.root / 'records/2026-12.csv').exists())

    def test_validate_before_replacing_any_partition(self):
        self.ingest([record('a')])
        before = {p: p.read_bytes() for p in self.root.rglob('*.csv')}
        for bad in [record('a', summary='conflicting same revision'), record('b', severity=7),
                    record('b', theme='missing'), record('b', duplicate_of='unknown'),
                    record('a', at='2026-12-01T09:00:00Z'), record('b', at='2026-11-02T12:00'),
                    record('b', url='https://example.com/ticket?token=example'), record('b', duplicate_of='b')]:
            with self.subTest(bad=bad['id']):
                self.run_helper(dict(records=[record('c', at='2026-09-10T09:00Z'), bad]), self.root, '--apply', valid=False)
                self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*.csv')})

    def test_customer_segments_and_personalized_order(self):
        customers = [dict(customer_id='c2', segment='agency', plan='paid', revenue_band='high',
                          updated_at='2026-11-10T10:00Z')]
        items = [record('a'), record('b', 'c3'), record('c', 'c2', theme='login', severity=3, churn=True)]
        reach = self.ingest(items, customers=customers, window=WINDOW, weights={'reach': 1})
        self.assertEqual(reach['ranking'][0]['theme_id'], 'export')
        targeted = self.run_helper(dict(window=WINDOW, weights={'segment': 1, 'revenue': 1},
                                        segments=['agency'], revenue_bands=['high']), self.root)
        self.assertEqual(targeted['ranking'][0]['theme_id'], 'login')
        self.assertEqual(targeted['ranking'][0]['churn_customers'], 1)
        self.assertEqual(targeted['ranking'][0]['paying_customers'], 1)
        self.assertEqual(targeted['ranking'][0]['blockers'], 1)
        self.assertTrue((self.root / 'customers.csv').is_file())

    def test_windows_use_local_boundaries_and_surface_reports_after_release(self):
        items = [record('old', at='2026-10-31T22:59Z'), record('start', at='2026-10-31T23:00Z'),
                 record('after', 'c2', at='2026-11-30T22:59Z'), record('next', 'c3', at='2026-11-30T23:00Z')]
        ticket = dict(theme_id='export', target='ren:space', ticket_id='ENG-12', status='done',
                      released_at='2026-11-25T11:00Z', updated_at='2026-11-26T10:00Z')
        result = self.ingest(items, tickets=[ticket], window=dict(WINDOW, zone='Europe/Berlin'))
        theme = result['ranking'][0]
        self.assertEqual((theme['customers'], theme['previous_customers'], theme['trend']), (2, 1, '+100%'))
        self.assertEqual(theme['after_release'], 1)
        self.assertEqual(self.rows('linked-tickets.csv')[0]['ticket_id'], 'ENG-12')
        self.assertEqual(self.rows('reports/monthly/2026-11-01.csv')[0]['mentions'], '2')

    def test_volume_and_bounded_output(self):
        items = [record(f'item:{i}', f'customer:{i % 500}') for i in range(10000)]
        result = self.ingest(items, window=WINDOW)
        self.assertEqual(result['ranking'][0]['mentions'], 10000)
        self.assertEqual(result['ranking'][0]['customers'], 500)
        self.assertLess(len(json.dumps(result)), 3000)

    def test_anonymous_feedback_and_incomplete_coverage_do_not_claim_a_drop(self):
        items = [record('old', at='2026-10-20T12:00Z'), record('new', '', churn=True)]
        row = self.ingest(items, window=WINDOW)['ranking'][0]
        self.assertEqual((row['trend'], row['unmatched'], row['churn_mentions']), ('unknown', 1, 1))
        partial = self.ingest([record('third', 'c2')], window=dict(WINDOW, comparable=False))
        self.assertEqual(partial['ranking'][0]['trend'], 'unknown')
        self.assertIsNone(partial['ranking'][0]['previous_customers'])

    def test_bom_csv_import_and_revised_classification(self):
        self.ingest([])
        item = record('quoted', summary='Cannot export, even\nwith "save as"')
        original = self.root / 'original.csv'
        with original.open('w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(item))
            writer.writeheader()
            writer.writerow(item)
        content = original.read_bytes()
        proc = subprocess.run([sys.executable, '-I', STORE, self.root, '--csv', 'records', '--apply'],
                              input=content, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.rows('records/2026-11.csv')[0]['summary'], item['summary'])
        self.assertEqual(original.read_bytes(), content)
        revised = dict(item, state='withdrawn', updated_at='2026-11-15T10:00Z')
        self.assertEqual(self.ingest([revised], window=WINDOW)['ranking'], [])

    def test_unexpected_schema_never_replaces_a_drive_file(self):
        file = self.root / 'themes.csv'
        file.write_text('my,own,columns\n')
        self.run_helper(dict(themes=self.themes), self.root, '--apply', valid=False)
        self.assertEqual(file.read_text(), 'my,own,columns\n')

    def test_approved_ticket_cannot_be_created_twice_or_overwrite_human_edits(self):
        def gate(op, **options):
            return self.run_helper(dict(operation=op, **options), script=GATE)
        op = dict(kind='ticket', item='export', target='ren:space', product='web', action='create',
                  payload={'title': 'Investigate export delays'})
        first = gate(op)
        self.assertEqual(first['next'], 'review')
        approved = first['digest']
        self.assertEqual(gate(op, approved=approved)['next'], 'reserve')
        self.assertEqual(gate(dict(op, target='ren:other'), approved=approved)['next'], 'review')
        prior = dict(key=first['key'], digest=approved, state='confirmed', remote_id='ENG-12')
        self.assertEqual(gate(op, prior=prior, approved=approved)['next'], 'skip')
        self.assertEqual(gate(op, prior=dict(prior, state='writing'), approved=approved)['next'], 'reconcile')
        self.assertEqual(gate(dict(op, payload={'title': 'Changed'}), prior=prior)['next'], 'conflict')
        edit = dict(op, action='update', remote_id='ENG-12', base='rev1')
        self.assertEqual(gate(edit, current='rev2', prior=prior)['next'], 'conflict')
        self.assertNotEqual(gate(dict(op, kind='alert'))['key'], first['key'])


if __name__ == '__main__':
    unittest.main()
