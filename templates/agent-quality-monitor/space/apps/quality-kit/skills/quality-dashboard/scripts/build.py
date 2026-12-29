"""Publish only the allowed aggregate fields into a new, isolated folder."""
import argparse
from datetime import date, datetime, timezone
import json
import math
from pathlib import Path
import sys


def snapshot(result, include_cost):
    public = []
    for day in result['dashboard']['days']:
        item = dict(date=date.fromisoformat(day['date']).isoformat())
        for field in ('passed', 'failed', 'unknown', 'skipped', 'total'):
            value = day[field]
            if type(value) is not int or value < 0:
                raise ValueError('Invalid aggregate')
            item[field] = value
        if sum(item[k] for k in ('passed', 'failed', 'unknown', 'skipped')) != item['total']:
            raise ValueError('Counts do not reconcile')
        if include_cost and day.get('cost_usd') is not None:
            cost, priced = day['cost_usd'], day['priced']
            if type(cost) not in (float, int) or not math.isfinite(cost) or cost < 0:
                raise ValueError('Invalid cost')
            if type(priced) is not int or not 0 < priced <= item['total']:
                raise ValueError('Invalid cost coverage')
            item.update(cost=cost, priced=priced)
        public.append(item)
    through = datetime.fromisoformat(result['dashboard']['through'])
    if not public or through.tzinfo is None or sorted({d['date'] for d in public}) != [d['date'] for d in public]:
        raise ValueError('Expected distinct daily summaries in order')
    return dict(days=public, through=through.astimezone(timezone.utc).strftime('%d %b %Y, %H:%M UTC'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--cost', action='store_true')
    parser.add_argument('--comparison', type=Path)
    args = parser.parse_args()
    try:
        safe = snapshot(json.load(sys.stdin), args.cost)
        if args.comparison:
            comparison = json.loads(args.comparison.read_text())
            counts = {k: comparison[k] for k in ('fixed', 'regressed', 'unresolved', 'remaining')}
            if any(type(value) is not int or value < 0 for value in counts.values()):
                raise ValueError('Bad comparison counts')
            safe['comparison'] = counts
        html = Path(__file__).with_name('dashboard.html').read_text()
        args.directory.mkdir()
        (args.directory / 'index.html').write_text(html.replace('__SUMMARY__', json.dumps(safe, separators=(',', ':'))))
    except (ValueError, KeyError, OSError, TypeError, OverflowError) as error:
        sys.exit(f'Cannot publish dashboard: {error}')
