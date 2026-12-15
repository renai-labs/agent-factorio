"""Validate, merge and summarize normalized feedback. Preview by default; never contact providers."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, time, timezone
import io
import json
import math
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


FIELDS = {
    'themes': 'theme_id name strategic status updated_at',
    'customers': 'customer_id segment plan revenue_band updated_at',
    'tickets': 'theme_id target ticket_id status released_at url updated_at',
    'deliveries': 'key digest state remote_id version url updated_at',
    'records': ('id source record_id observed_at updated_at customer_id theme_id area kind '
                'sentiment severity churn summary url duplicate_of taxonomy state'),
}
FILES = {'themes': 'themes.csv', 'customers': 'customers.csv', 'tickets': 'linked-tickets.csv',
         'deliveries': 'deliveries.csv'}
KEYS = {'themes': ['theme_id'], 'customers': ['customer_id'], 'records': ['id'],
        'tickets': ['theme_id', 'target', 'ticket_id'], 'deliveries': ['key']}
DEFAULTS = {'reach': 1, 'severity': 1}
LIMIT = 95_000_000


def instant(text):
    value = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if value.tzinfo is None:
        raise ValueError('Use an offset or Z on timestamps.')
    return value.astimezone(timezone.utc)


def normalize(table, data):
    fields = FIELDS[table].split()
    if not isinstance(data, dict) or data.keys() - set(fields):
        raise ValueError(f'Unexpected {table} fields. Map input to the documented schema first.')
    row = {}
    for field in fields:
        value = data.get(field, '')
        if not isinstance(value, (str, int)) or '\x00' in str(value):
            raise ValueError(f'Invalid {table}.{field}.')
        row[field] = str(value).strip()
    for field in KEYS[table] + ['updated_at']:
        if not row[field]:
            raise ValueError(f'Missing {table}.{field}.')
    for field in ('updated_at', 'observed_at', 'released_at'):
        if row.get(field):
            row[field] = instant(row[field]).isoformat().replace('+00:00', 'Z')
    if row.get('url'):
        link = urlsplit(row['url'])
        if link.scheme != 'https' or not link.hostname or link.username or link.password or link.query or link.fragment:
            raise ValueError('Use a canonical HTTPS reference without credentials, queries or fragments.')
    if table == 'themes':
        row['strategic'] = row['strategic'] or '0'
        if not row['name'] or row['strategic'] not in ('0', '1', '2', '3'):
            raise ValueError('Provide a theme name and strategic fit from 0 to 3.')
    if table == 'deliveries':
        if not row['digest'] or row['state'] not in ('writing', 'queued', 'confirmed', 'unknown', 'failed-no-effect'):
            raise ValueError('Expected a digest and a supported delivery state.')
        if row['state'] == 'confirmed' and not row['remote_id']:
            raise ValueError('A confirmed receipt requires the remote ID.')
    if table == 'records':
        for field in ('source', 'record_id', 'observed_at', 'theme_id', 'area', 'kind', 'summary', 'taxonomy'):
            if not row[field]:
                raise ValueError(f'Missing records.{field}.')
        if instant(row['observed_at']) > instant(row['updated_at']):
            raise ValueError('A revision cannot predate the observation.')
        row['state'] = row['state'] or 'active'
        row['churn'] = row['churn'].lower() or 'false'
        if row['severity'] not in ('0', '1', '2', '3') or row['churn'] not in ('true', 'false'):
            raise ValueError('Expected severity 0–3 and a boolean churn flag.')
        if row['state'] not in ('active', 'withdrawn'):
            raise ValueError('Invalid observation state.')
    return row


def csv_rows(stream, table, stored=False):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames
    if not fields or not all(fields) or len(set(fields)) != len(fields):
        raise ValueError('Missing or duplicate CSV columns.')
    expected = set(FIELDS[table].split())
    if set(fields) - expected or (stored and set(fields) != expected):
        raise ValueError(f'Unexpected {table} CSV schema. Map the columns before importing.')
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f'Wrong number of CSV fields at line {reader.line_num}.')
        if stored:
            # Reverse only our own spreadsheet escaping. Original apostrophes are doubled on export.
            row = {k: v[1:] if v.startswith("'") else v for k, v in row.items()}
        yield row


def filename(table, row):
    return 'records/' + row['observed_at'][:7] + '.csv' if table == 'records' else FILES[table]


def merge(tables, table, data, stored_path=None):
    row = normalize(table, data)
    path = filename(table, row)
    key = tuple(row[field] for field in KEYS[table])
    prior = tables[table].get(key)
    if stored_path and (stored_path != path or prior):
        raise ValueError(f'Misplaced or duplicate {table} key in Drive.')
    if prior:
        if table == 'records' and any(row[k] != prior[k] for k in ('source', 'record_id', 'observed_at')):
            raise ValueError('An observation ID cannot move to another source, record or date.')
        if prior == row or instant(row['updated_at']) < instant(prior['updated_at']):
            return None
        if row['updated_at'] == prior['updated_at']:
            raise ValueError(f'Conflicting {table} revisions. Reconcile before importing.')
    tables[table][key] = row
    return path


def validate(tables):
    for table in ('records', 'tickets'):
        for row in tables[table].values():
            if (row['theme_id'],) not in tables['themes']:
                raise ValueError(f'Unknown theme in {table}.')
            if row.get('duplicate_of'):
                original = tables['records'].get((row['duplicate_of'],))
                if not original or original['duplicate_of'] or original['theme_id'] != row['theme_id']:
                    raise ValueError('Copies must point directly to an original observation in the same theme.')


def ranking(tables, data):
    window = data['window']
    zone = ZoneInfo(window['zone'])
    def boundary(field):
        return datetime.combine(date.fromisoformat(window[field]), time.min, zone).astimezone(timezone.utc)
    start, end = boundary('start'), boundary('end')
    prior = boundary('prior') if window.get('prior') and window.get('comparable', True) is True else None
    if start >= end or (prior and prior >= start):
        raise ValueError('Expected prior < start < end.')
    weights = data.get('weights', DEFAULTS)
    factors = {'reach', 'severity', 'growth', 'segment', 'revenue', 'strategy'}
    if (not isinstance(weights, dict) or weights.keys() - factors or
            any(type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 100 for v in weights.values())
            or not sum(weights.values())):
        raise ValueError('Use nonnegative weights up to 100 with at least one positive factor.')
    for name in ('segments', 'revenue_bands'):
        if not isinstance(data.get(name, []), list) or not all(isinstance(v, str) and v for v in data.get(name, [])):
            raise ValueError('Supply segment and revenue band lists.')
    grouped = defaultdict(list)
    raw = Counter()
    for row in tables['records'].values():
        if row['state'] != 'active':
            continue
        if window.get('theme_id') and row['theme_id'] != window['theme_id']:
            continue
        at = instant(row['observed_at'])
        if start <= at < end:
            raw[row['theme_id']] += 1
        if not row['duplicate_of'] and (prior or start) <= at < end:
            grouped[row['theme_id']].append((at, row))
    releases = defaultdict(list)
    for ticket in tables['tickets'].values():
        if ticket['released_at'] and instant(ticket['released_at']) < end:
            releases[ticket['theme_id']].append(instant(ticket['released_at']))
    results = []
    for theme_id, entries in grouped.items():
        theme = tables['themes'][(theme_id,)]
        current = [r for at, r in entries if at >= start]
        ids = {r['customer_id'] for r in current if r['customer_id']}
        profiles = [tables['customers'].get((key,), {}) for key in ids]
        plans = Counter(p.get('plan', '').casefold() for p in profiles)
        count = len(ids)
        previous = len({r['customer_id'] for at, r in entries if at < start and r['customer_id']})
        comparable = prior and all(r['customer_id'] for _, r in entries)
        trend = 'unknown'
        if comparable and previous:
            trend = f'{(count - previous) / previous:+.0%}'
        elif prior and count and len(current) == len(entries):
            trend = 'new'
        severity = max((int(r['severity']) for r in current), default=0)
        recent = max(releases[theme_id], default=None)
        matched = sum(p.get('segment') in data.get('segments', []) for p in profiles)
        high_value = sum(p.get('revenue_band') in data.get('revenue_bands', []) for p in profiles)
        scores = dict(reach=min(count / 10, 1), severity=severity / 3,
                      growth=min(max((count - previous) / previous, 0), 1) if comparable and previous >= 3 else 0,
                      segment=matched / max(count, 1), revenue=high_value / max(count, 1),
                      strategy=int(theme['strategic']) / 3 if current else 0)
        score = sum(weight * scores[k] for k, weight in weights.items()) * 100 / sum(weights.values())
        results.append(dict(theme_id=theme_id, name=theme['name'], score=round(score, 1),
                            raw_mentions=raw[theme_id], mentions=len(current), customers=count,
                            paying_customers=plans['paid'], free_customers=plans['free'],
                            unknown_plan_customers=count - plans['paid'] - plans['free'],
                            unmatched=sum(not r['customer_id'] for r in current),
                            previous_customers=previous if prior else None, trend=trend, severity=severity,
                            blockers=sum(r['severity'] == '3' for r in current),
                            churn_mentions=sum(r['churn'] == 'true' for r in current),
                            churn_customers=len({r['customer_id'] for r in current if r['churn'] == 'true' and r['customer_id']}),
                            target_customers=matched, high_value_customers=high_value,
                            after_release=sum(at >= max(start, recent) for at, _ in entries) if recent else None,
                            sources=json.dumps(Counter(r['source'] for r in current), sort_keys=True),
                            sentiment=json.dumps(Counter(r['sentiment'] or 'unknown' for r in current), sort_keys=True),
                            segments=json.dumps(Counter(p.get('segment') or 'unknown' for p in profiles), sort_keys=True)))
    return sorted(results, key=lambda r: (-r['score'], -r['customers'], r['theme_id']))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@', "'")) else v
                         for k, v in row.items()})
    content = output.getvalue().encode('utf-8')
    if len(content) > LIMIT:
        raise ValueError('CSV exceeds the safe file size. Stop and split the scope before retrying.')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(content)
    try:
        os.replace(temp, path)
        if path.read_bytes() != content:
            raise ValueError('Drive read-back differs from the exported data.')
    finally:
        temp.unlink(missing_ok=True)


def run(root, data, apply):
    if not isinstance(data, dict) or data.keys() - (FIELDS.keys() | {'weights', 'segments', 'revenue_bands', 'window'}):
        raise ValueError('Unexpected input fields.')
    tables = {name: {} for name in FIELDS}
    changed = {}
    for table in FIELDS:
        paths = sorted((root / 'records').glob('*.csv')) if table == 'records' else [root / FILES[table]]
        for path in paths:
            if path.exists():
                with path.open(encoding='utf-8-sig', newline='') as stream:
                    for row in csv_rows(stream, table, stored=True):
                        merge(tables, table, row, path.relative_to(root).as_posix())
        for row in data.get(table, []):
            path = merge(tables, table, row)
            if path:
                changed[path] = table
    validate(tables)
    results = ranking(tables, data) if 'window' in data else []
    writes = {}
    for path, table in changed.items():
        writes[path] = [row for _, row in sorted(tables[table].items()) if filename(table, row) == path]
    if 'window' in data and data['window'].get('cadence') in ('weekly', 'monthly'):
        window = data['window']
        if not window.get('theme_id') and window.get('comparable', True) is True:
            report = f"reports/{window['cadence']}/{date.fromisoformat(window['start'])}.csv"
            if results:
                writes[report] = results
            elif apply and (root / report).exists():
                raise ValueError('An existing report would become empty. Review the changed input first.')
    if apply:
        for path, rows in writes.items():
            write_csv(root / path, rows)
    return dict(preview=not apply, changed=list(changed), totals={k: len(v) for k, v in tables.items()},
                ranked=len(results), ranking=results[:20])


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--apply', action='store_true')
parser.add_argument('--csv', choices=FIELDS, help='Read a normalized table from CSV on stdin instead of JSON.')
args = parser.parse_args()
try:
    if args.csv:
        sys.stdin.reconfigure(encoding='utf-8-sig', newline='')
        batch = {args.csv: csv_rows(sys.stdin, args.csv)}
    else:
        batch = json.load(sys.stdin)
    print(json.dumps(run(args.root, batch, args.apply), allow_nan=False))
except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error, OverflowError, ZoneInfoNotFoundError) as error:
    raise SystemExit(f'Feedback processing stopped: {error}') from None
