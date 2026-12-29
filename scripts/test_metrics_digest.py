"""Exercise the metrics digest's comparison script with synthetic daily data."""

from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'templates/metrics-digest/space/apps/metrics-digest/skills/metrics-analysis/scripts/compare.py'
START = date(2026, 10, 19)  # a Monday


def days(count, value, jump_from=None, jump=0, denominator=None):
    points = []
    for i in range(count):
        day = START + timedelta(days=i)
        # A small weekday pattern keeps the baseline spread realistic.
        point = {'date': day.isoformat(), 'value': value(i) + (jump if jump_from and day >= jump_from else 0)}
        if denominator is not None:
            point['denominator'] = denominator
        points.append(point)
    return points


def run(request):
    result = subprocess.run([sys.executable, '-I', SCRIPT], input=json.dumps(request), capture_output=True, text=True)
    return result, (json.loads(result.stdout) if result.returncode == 0 else None)


class Compare(unittest.TestCase):
    def test_uses_the_last_closed_week_and_flags_a_real_jump(self):
        wobble = lambda i: 200 + (i % 7) * 3 + (i // 7) % 2
        request = {'asOf': '2026-12-18', 'metrics': [
            {'name': 'Signups', 'kind': 'count', 'points': days(60, wobble, date(2026, 12, 7), 80)},
            {'name': 'Steady', 'kind': 'count', 'points': days(60, wobble)}]}
        _, report = run(request)
        signups, steady = report['metrics']
        # 2026-12-18 is a Friday, so the running week (14-20) is excluded and 7-13 is the closed week.
        self.assertEqual(signups['week'], {'start': '2026-12-07', 'end': '2026-12-13'})
        self.assertTrue(signups['signal'])
        self.assertEqual(signups['direction'], 'up')
        week = lambda first: sum(wobble((first - START).days + n) for n in range(7))
        self.assertEqual(signups['current'], week(date(2026, 12, 7)) + 7 * 80)
        self.assertEqual(signups['previous'], week(date(2026, 11, 30)))
        self.assertFalse(steady['signal'])
        self.assertEqual(steady['flags'], [])

    def test_rates_weight_days_by_volume(self):
        points = [{'date': (START + timedelta(days=i)).isoformat(), 'value': 1 if i % 7 else 90,
                   'denominator': 10 if i % 7 else 300} for i in range(56)]
        _, report = run({'asOf': '2026-12-14', 'minVolume': 50, 'metrics': [{'name': 'Rate', 'kind': 'rate', 'points': points}]})
        rate = report['metrics'][0]
        # (6 * 1 + 90) / (6 * 10 + 300), not the mean of daily rates.
        self.assertAlmostEqual(rate['current'], round(96 / 360, 4))
        self.assertEqual(rate['volume'], 360)

    def test_never_calls_a_change_without_enough_data(self):
        tiny = {'name': 'Tiny', 'kind': 'count', 'points': days(60, lambda i: 3, date(2026, 12, 7), 9)}
        short = {'name': 'New', 'kind': 'count', 'points': days(60, lambda i: 200)[-17:]}
        gap = {'name': 'Gap', 'kind': 'count', 'points': [p for p in days(60, lambda i: 200, date(2026, 12, 7), 90)
                                                          if p['date'] != '2026-12-09']}
        _, report = run({'asOf': '2026-12-18', 'metrics': [tiny, short, gap]})
        flags = {metric['name']: metric['flags'] for metric in report['metrics']}
        self.assertIn('low-volume', flags['Tiny'])
        self.assertIn('short-baseline', flags['New'])
        self.assertIn('incomplete-current-week', flags['Gap'])
        self.assertFalse(any(metric['signal'] for metric in report['metrics']))

    def test_rejects_bad_input(self):
        good = days(60, lambda i: 10)
        for request in ({'asOf': '2026-12-18', 'metrics': [{'name': 'X', 'kind': 'mean', 'points': good}]},
                        {'asOf': '2026-12-18', 'metrics': [{'name': 'X', 'kind': 'count', 'points': good + good[:1]}]},
                        {'asOf': '2026-12-18', 'metrics': [{'name': 'X', 'kind': 'count', 'points': [{'date': '2026-12-01', 'value': -1}]}]},
                        {'asOf': '2026-12-18', 'metrics': [{'name': 'X', 'kind': 'rate', 'points': [{'date': '2026-12-01', 'value': 1}]}]},
                        {'asOf': '2026-12-18', 'baselineWeeks': 2, 'metrics': []}):
            self.assertNotEqual(run(request)[0].returncode, 0, request)


if __name__ == '__main__':
    unittest.main()
