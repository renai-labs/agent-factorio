"""Exercise the installed skill's CLI against disposable, synthetic Space Drive data."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / 'templates/competitor-and-market-monitoring/space/apps'
          / 'competitive-intelligence/skills/website-monitoring/scripts/watch.py')
URL = 'https://example.org/pricing'


def price(amount='49', **options):
    return dict(kind='price', key='pro', topic='pricing', url=URL, value=amount,
                basis=dict(dict(currency='USD', months=1, market='US', unit='seat', seats=10, billing='monthly'), **options))


def feature(value='beta'):
    return dict(kind='feature', key='exports', topic='reporting', url='https://example.org/docs', value=value)


def capture(day, *facts, company='acme', stream='plans', **extras):
    return dict(company=company, stream=stream, at=f'2026-11-{day:02}T10:00:00Z',
                status='verified', facts=list(facts), **extras)


class Watch(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def run_watch(self, data, apply=True, invalid=False):
        cmd = [sys.executable, '-I', SCRIPT, self.root] + (['--apply'] if apply else [])
        result = subprocess.run(cmd, input=json.dumps(data), text=True, capture_output=True)
        if invalid:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)
            self.assertEqual(result.stdout, '')
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def rows(self, file):
        with (self.root / file).open(encoding='utf-8', newline='') as source:
            return list(csv.DictReader(source))

    def test_preview_and_first_read_are_silent_then_retries_are_idempotent(self):
        first = capture(1, price(), feature())
        self.assertFalse(self.run_watch(first, apply=False)['changes'])
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertFalse(self.run_watch(first)['changes'])
        self.assertFalse(self.run_watch(capture(2, feature('  beta\n'), price('49.00')))['changes'])
        next_read = capture(3, price('29'), feature())
        change, = self.run_watch(next_read)['changes']
        self.assertEqual((change['before'], change['after'], change['percent']), ('49', '29', '-40.82'))
        self.assertEqual(change['previous_at'], '2026-11-02T10:00:00Z')
        self.assertFalse(self.run_watch(next_read)['changes'])
        self.assertEqual(len(self.rows('changes.csv')), 1)
        self.assertEqual(self.rows('pricing.csv')[0]['value'], '29')

    def test_never_compare_different_billing_currency_market_or_unit(self):
        self.run_watch(capture(1, price()))
        variants = [price('480', months=12), price('39', market='CA'), price('43', currency='CAD'),
                    price('125', unit='team'), price('8.48', seats=300), price('49', billing='upfront')]
        self.assertFalse(self.run_watch(capture(2, *variants))['changes'])
        self.assertEqual(len(self.rows('pricing.csv')), 7)
        annual, = self.run_watch(capture(3, price('360', months=12)))['changes']
        self.assertEqual((annual['before'], annual['after'], annual['percent']), ('480', '360', '-25.00'))
        self.assertEqual(next(r for r in self.rows('pricing.csv') if r['value'] == '360')['monthly'], '30')

    def test_gaps_and_missing_fields_do_not_erase_baselines(self):
        self.run_watch(capture(1, price('0'), feature()))
        for day, status in enumerate(['blocked', 'partial', 'unconfirmed'], 2):
            self.assertFalse(self.run_watch(dict(capture(day), status=status))['changes'])
        change, = self.run_watch(capture(5, price('9')))['changes']
        self.assertEqual((change['before'], change['percent']), ('0', ''))
        self.assertEqual(self.rows('features.csv')[0]['value'], 'beta')
        removed, = self.run_watch(capture(6, feature('withdrawn')))['changes']
        self.assertEqual(removed['before'], 'beta')
        self.assertEqual(len(self.rows('coverage.csv')), 6)

    def test_syndication_and_repeated_news_keep_one_event_and_combined_sources(self):
        event = dict(kind='event', key='release-2', value='Export launched', topic='reporting',
                     url='https://example.org/releases/2', date='2026-11-02')
        self.run_watch(capture(1, stream='news'))
        self.assertEqual(len(self.run_watch(capture(2, event, stream='news'))['changes']), 1)
        mirror = dict(event, url='https://news.example.org/story', value='New export tool')
        self.assertFalse(self.run_watch(capture(3, mirror, stream='press'))['changes'])
        row, = self.rows('market-events.csv')
        self.assertEqual(set(json.loads(row['sources'])), {event['url'], mirror['url']})
        self.assertEqual(row['value'], 'Export launched')
        self.assertEqual(len(self.rows('changes.csv')), 1)

    def test_trends_count_companies_once_and_use_half_open_windows(self):
        for company in ['acme', 'bravo']:
            self.run_watch(capture(1, price(), company=company))
            self.run_watch(capture(2, price('29'), company=company))
        self.run_watch(capture(3, price('39')))
        window = dict(start='2026-11-02T11:00:00+01:00', end='2026-11-03T10:00:00Z')
        summary = self.run_watch(dict(window=window), apply=False)
        self.assertEqual(summary['topics']['pricing'], dict(changes=2, companies=2))
        window['end'] = '2026-11-04T00:00:00Z'
        self.assertEqual(self.run_watch(dict(window=window), apply=False)['topics']['pricing'],
                         dict(changes=3, companies=2))

    def test_rebaseline_and_recovery_after_missing_index(self):
        self.run_watch(capture(1, price()))
        self.assertFalse(self.run_watch(capture(3, price('19'), baseline=True))['changes'])
        batch = capture(4, price('25'))
        self.run_watch(batch)
        (self.root / 'changes.csv').unlink()
        self.assertFalse(self.run_watch(batch)['changes'])
        self.assertEqual(self.rows('changes.csv')[0]['before'], '19')

    def test_conflicts_invalid_evidence_and_stale_reads_fail_before_writing(self):
        self.run_watch(capture(2, price()))
        before = {p: p.read_bytes() for p in self.root.rglob('*.csv')}
        for batch in [capture(3, price(seats=0)), capture(3, price(billing='unknown')),
                      capture(2, price('39')), capture(1, price()), capture(3, price('NaN')),
                      capture(3, price('-1')), capture(3, price(), price('29')), capture(3, price(), company='../wrong'),
                      capture(3, dict(feature(), url=URL+'?token=private')), dict(capture(3, price()), status='blocked'),
                      dict(capture(3, price()), at='2026-11-03T10:00:00')]:
            with self.subTest(batch=batch):
                self.run_watch(batch, invalid=True)
                self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*.csv')})

    def test_spreadsheet_escaping_and_quoted_values_round_trip(self):
        self.run_watch(capture(1, feature('=unsafe, "quoted"')))
        self.assertEqual(self.rows('features.csv')[0]['value'], "'=unsafe, \"quoted\"")
        self.assertFalse(self.run_watch(capture(2, feature('=unsafe, "quoted"')))['changes'])

    def test_incomplete_mount_cannot_replace_history_with_a_fresh_baseline(self):
        self.run_watch(capture(1, price()))
        self.run_watch(capture(2, price('39')))
        (self.root / 'snapshots/acme/2026-11.csv').unlink()
        self.run_watch(capture(3, price('29')), invalid=True)
        self.assertEqual(self.rows('pricing.csv')[0]['value'], '39')
        self.assertEqual(len(self.rows('changes.csv')), 1)

    def test_two_streams_corroborating_one_move_return_it_once(self):
        self.run_watch(capture(1, feature()))
        self.run_watch(capture(1, stream='sites'))
        first = self.run_watch(capture(2, feature('available')))
        second = self.run_watch(capture(2, feature('available'), stream='sites'))
        third = self.run_watch(capture(2, feature('available'), stream='docs'))
        self.assertEqual(len(first['changes']), 1)
        self.assertFalse(second['changes'])
        self.assertFalse(third['changes'])
        self.assertEqual(len(self.rows('changes.csv')), 1)


if __name__ == '__main__':
    unittest.main()
