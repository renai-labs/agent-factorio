"""Compare the last fully closed week of each metric with the week before and with a baseline of earlier weeks.

Usage: python3 -I compare.py < metrics.json

Input JSON:
  {"asOf": "2026-12-18", "weekStart": "monday", "baselineWeeks": 8, "minVolume": 100,
   "metrics": [{"name": "Signups", "kind": "count", "points": [{"date": "2026-12-07", "value": 120}, ...]},
               {"name": "Activation rate", "kind": "rate",
                "points": [{"date": "2026-12-07", "value": 30, "denominator": 120}, ...]}]}

Dates are calendar days in the analytics project's time zone. A count sums values; a rate divides the summed
values by the summed denominators, so days are weighted by volume. Prints JSON with each metric's current week,
previous week, baseline mean and spread, changes, z-score and flags. Never call a change from flagged rows.
"""

from datetime import date, timedelta
import json
import math
import sys

DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def week_of(day, start):
    return day - timedelta(days=(day.weekday() - start) % 7)


def number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f'{field} must be a non-negative number')
    return float(value)


def weekly(metric, start):
    """Week start -> {days, value, denominator} from daily points."""
    weeks = {}
    seen = set()
    for point in metric.get('points', []):
        day = date.fromisoformat(point['date'])
        if day in seen:
            raise ValueError(f"{metric['name']}: duplicate day {day}")
        seen.add(day)
        bucket = weeks.setdefault(week_of(day, start), {'days': 0, 'value': 0.0, 'denominator': 0.0})
        bucket['days'] += 1
        bucket['value'] += number(point['value'], 'value')
        if metric['kind'] == 'rate':
            bucket['denominator'] += number(point.get('denominator'), 'denominator')
    return weeks


def level(bucket, kind):
    if kind == 'count':
        return bucket['value']
    return bucket['value'] / bucket['denominator'] if bucket['denominator'] else None


def change(new, old):
    if new is None or old is None:
        return None
    if old == 0:
        return None if new == 0 else 'from-zero'
    return round((new - old) / old * 100, 1)


def analyse(metric, as_of, start, baseline_weeks, min_volume):
    if metric.get('kind') not in ('count', 'rate'):
        raise ValueError(f"{metric.get('name')}: kind must be count or rate")
    weeks = weekly(metric, start)
    # The last week whose seven days all ended before as_of; the running week is never compared.
    current_start = week_of(as_of, start) - timedelta(days=7)
    flags = []
    current = weeks.get(current_start)
    previous = weeks.get(current_start - timedelta(days=7))
    if not current or current['days'] < 7:
        flags.append('incomplete-current-week')
    if not previous or previous['days'] < 7:
        flags.append('incomplete-previous-week')
    history = [weeks[current_start - timedelta(days=7 * n)] for n in range(1, baseline_weeks + 1)
               if weeks.get(current_start - timedelta(days=7 * n), {}).get('days') == 7]
    values = [value for value in (level(bucket, metric['kind']) for bucket in history) if value is not None]
    if len(values) < 4:
        flags.append('short-baseline')
    volume = (current or {}).get('denominator' if metric['kind'] == 'rate' else 'value', 0)
    if volume < min_volume:
        flags.append('low-volume')
    now = level(current, metric['kind']) if current else None
    before = level(previous, metric['kind']) if previous else None
    mean = sum(values) / len(values) if values else None
    spread = math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1)) if len(values) > 1 else None
    z = round((now - mean) / spread, 2) if now is not None and mean is not None and spread else None
    signal = z is not None and abs(z) >= 2 and not flags
    precision = 4 if metric['kind'] == 'rate' else 2
    rounded = lambda value: None if value is None else round(value, precision)
    return {
        'name': metric['name'], 'kind': metric['kind'],
        'week': {'start': current_start.isoformat(), 'end': (current_start + timedelta(days=6)).isoformat()},
        'current': rounded(now), 'previous': rounded(before), 'changeVsPrevious': change(now, before),
        'baselineMean': rounded(mean), 'baselineSpread': rounded(spread), 'baselineWeeks': len(values),
        'changeVsBaseline': change(now, mean), 'z': z, 'volume': round(volume, 2), 'flags': flags,
        'signal': signal, 'direction': None if not signal else ('up' if z > 0 else 'down'),
    }


def main():
    try:
        request = json.load(sys.stdin)
        start = DAYS.index(request.get('weekStart', 'monday').lower())
        as_of = date.fromisoformat(request['asOf'])
        baseline_weeks = int(request.get('baselineWeeks', 8))
        min_volume = number(request.get('minVolume', 100), 'minVolume')
        if not 4 <= baseline_weeks <= 52:
            raise ValueError('baselineWeeks must be 4 to 52')
        results = [analyse(metric, as_of, start, baseline_weeks, min_volume) for metric in request['metrics']]
    except (KeyError, ValueError, TypeError, json.JSONDecodeError) as error:
        sys.exit(f'Invalid input: {error}')
    print(json.dumps({'asOf': as_of.isoformat(), 'metrics': results}, indent=1))


if __name__ == '__main__':
    main()
