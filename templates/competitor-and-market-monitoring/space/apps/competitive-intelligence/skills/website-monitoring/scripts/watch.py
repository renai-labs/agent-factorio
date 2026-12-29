"""Compare verified public observations. No network calls. Read one JSON check or window from stdin."""

import argparse
from collections import defaultdict
import csv
from datetime import date, datetime, timezone
from decimal import Decimal, DecimalException
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit


TABLES = {'profile': 'competitors.csv', 'feature': 'features.csv', 'price': 'pricing.csv',
          'event': 'market-events.csv'}
CHECK = 'company stream at status baseline facts'.split()
CURRENT = 'company kind key topic value basis monthly date at url sources'.split()
CHANGE = 'id company stream kind key topic basis previous_at previous_url before at url after percent'.split()
STATUSES = {'verified', 'partial', 'blocked', 'unconfirmed'}
MAX_FIELD = 2_000_000


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def timestamp(value):
    at = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if at.tzinfo is None:
        raise ValueError('Include a UTC offset or Z.')
    return at.astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def slug(value):
    if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,95}', value):
        raise ValueError('Use a stable lowercase ID with letters, numbers, underscores or hyphens.')
    return value


def number(amount):
    return format(amount.normalize(), 'f')


def normalize(fact, stored=False):
    kind = fact['kind']
    if kind not in TABLES or fact.keys() - {'kind', 'key', 'topic', 'value', 'url', 'date', 'basis'}:
        raise ValueError('Unknown fact type or fields.')
    value = ' '.join(fact['value'].split())
    link = urlsplit(fact['url'])
    if (not value or len(value) > 1000 or link.scheme != 'https' or not link.hostname or
            link.username is not None or link.query or link.fragment or re.search(r'\s', fact['url'])):
        raise ValueError('Use a short value and a public canonical HTTPS source without credentials or parameters.')
    row = dict(kind=kind, key=slug(fact['key']), topic=slug(fact['topic']), value=value, url=fact['url'])
    if kind == 'price':
        basis = fact['basis']
        fields = {'currency', 'months', 'market', 'unit'}
        # Historical snapshots without calculator inputs remain a separate baseline.
        if not (stored and set(basis) == fields):
            fields.add('billing')
            if basis.get('billing') not in ('monthly', 'quarterly', 'yearly', 'upfront'):
                raise ValueError('Verify the payment schedule before recording a price.')
            if basis['unit'] == 'seat' or 'seats' in basis:
                fields.add('seats')
                if type(basis.get('seats')) is not int or basis['seats'] < 1:
                    raise ValueError('Verify a positive seat count before recording a seat price.')
        if (set(basis) != fields or not re.fullmatch('[A-Z]{3}', basis['currency'])
                or type(basis['months']) is not int or basis['months'] not in (1, 3, 6, 12, 24, 36)):
            raise ValueError('Specify currency, term in months, market and unit.')
        for key in ('unit', 'market'):
            slug(basis[key].lower())
        row['basis'] = basis
        if value not in ('quote', 'withdrawn'):
            if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,10})?', value):
                raise ValueError('Use a nonnegative decimal term total, quote or withdrawn.')
            row['value'] = number(Decimal(value))
    elif 'basis' in fact:
        raise ValueError('Only prices take a billing basis.')
    if kind == 'event':
        row['date'] = date.fromisoformat(fact['date']).isoformat()
    elif 'date' in fact:
        raise ValueError('Only an event takes an event date.')
    return row


def identity(fact):
    return fact['kind'], fact['key'], encode(fact.get('basis', {}))


def check(data, stored=False):
    if data.keys() - set(CHECK) or data['status'] not in STATUSES or type(data.get('baseline', False)) is not bool:
        raise ValueError('Invalid check metadata.')
    if not isinstance(data['facts'], list):
        raise ValueError('Supply a list of facts.')
    facts = sorted((normalize(f, stored) for f in data['facts']), key=identity)
    if len(encode(facts)) > MAX_FIELD:
        raise ValueError('Split large checks into smaller streams.')
    if data['status'] != 'verified' and facts:
        raise ValueError('Record a gap without replacing verified evidence.')
    if len(set(map(identity, facts))) != len(facts):
        raise ValueError('Conflicting observations. Resolve them first.')
    return dict(company=slug(data['company']), stream=slug(data['stream']), at=timestamp(data['at']),
                status=data['status'], baseline=data.get('baseline', False), facts=facts)


def snapshot_path(record):
    return Path('snapshots') / record['company'] / (record['at'][:7] + '.csv')


def load(root):
    checks = {}
    for path in sorted((root / 'snapshots').glob('*/*.csv')):
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Snapshot outside the product folder.')
        with path.open(encoding='utf-8', newline='') as file:
            reader = csv.DictReader(file, strict=True)
            if reader.fieldnames != CHECK:
                raise ValueError('Unexpected snapshot header.')
            for row in reader:
                row['facts'] = json.loads(row['facts'])
                row['baseline'] = json.loads(row['baseline'])
                entry = check(row, stored=True)
                key = entry['at'], entry['company'], entry['stream']
                if key in checks or root / snapshot_path(entry) != path:
                    raise ValueError('Duplicate or misplaced snapshot.')
                checks[key] = entry
    coverage = root / 'coverage.csv'
    if coverage.exists():
        with coverage.open(encoding='utf-8', newline='') as file:
            reader = csv.DictReader(file, strict=True)
            if reader.fieldnames != CHECK[:-1]:
                raise ValueError('Unexpected coverage header.')
            for row in reader:
                if (row['at'], row['company'], row['stream']) not in checks:
                    raise ValueError('Missing historical snapshots. Restore visibility before continuing.')
    return checks


def compare(checks):
    latest, changes, covered = {}, [], set()
    # Preserve insertion order for simultaneous reads so a later confirmation cannot replace the first source.
    for at, company, stream in sorted(checks, key=lambda key: key[:2]):
        record = checks[at, company, stream]
        if record['status'] != 'verified':
            continue
        baseline = record['baseline'] or (company, stream) not in covered
        covered.add((company, stream))
        for fact in record['facts']:
            key = (company, *identity(fact))
            old = latest.get(key)
            value = fact['value']
            current = dict(fact, company=company, at=at, basis=key[-1], sources=encode([fact['url']]))
            if fact['kind'] == 'event':
                if old:
                    if old['date'] != fact['date']:
                        raise ValueError('Conflicting dates for the same event. Check the event identity.')
                    old['sources'] = encode(sorted(set(json.loads(old['sources'])) | {fact['url']}))
                    continue
            elif old and old['at'] == at and old['value'] != value:
                raise ValueError('Simultaneous sources disagree. Resolve before committing.')
            percent = ''
            if fact['kind'] == 'price' and value not in ('quote', 'withdrawn'):
                current['monthly'] = number(Decimal(value) / fact['basis']['months'])
                if old and old.get('monthly') and Decimal(old['value']):
                    percent = format((Decimal(value) / Decimal(old['value']) - 1) * 100, '.2f')
            latest[key] = current
            if baseline or (not old and fact['kind'] != 'event') or (old and old['value'] == value):
                continue
            previous = old or {}
            change_id = sha256(encode([key, at, value]).encode()).hexdigest()
            changes.append(dict(id=change_id, company=company, stream=stream, kind=fact['kind'], key=fact['key'], topic=fact['topic'],
                                basis=key[-1], previous_at=previous.get('at', ''), previous_url=previous.get('url', ''),
                                before=previous.get('value', ''), at=at, url=fact['url'], after=value, percent=percent))
    return latest, changes


def render(columns, rows):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=columns, extrasaction='ignore')
    writer.writeheader()
    for row in rows:
        # Only the source-derived free text can begin with a spreadsheet formula.
        writer.writerow({k: "'" + v if k in ('value', 'before', 'after') and v.startswith(('=', '+', '-', '@', "'"))
                         else v for k, v in row.items()})
    content = buffer.getvalue().encode('utf-8')
    if len(content) > 90_000_000:
        raise ValueError('File too large. Review retention before retrying.')
    return content


def save(root, checks, incoming, latest, changes):
    path = snapshot_path(incoming)
    records = [checks[key] for key in sorted(checks, key=lambda key: key[:2])]
    outputs = {path: render(CHECK, (dict(r, facts=encode(r['facts']), baseline=encode(r['baseline']))
                                   for r in records if snapshot_path(r) == path))}
    for kind, name in TABLES.items():
        outputs[Path(name)] = render(CURRENT, (r for _, r in sorted(latest.items()) if r['kind'] == kind))
    outputs[Path('coverage.csv')] = render(CHECK[:-1], (dict(r, baseline=encode(r['baseline'])) for r in records))
    outputs[Path('changes.csv')] = render(CHANGE, changes)
    pending = []
    for name, content in outputs.items():
        target = root / name
        if not target.resolve().is_relative_to(root.resolve()):
            raise ValueError('Destination outside the product folder.')
        if target.exists():
            previous = target.read_bytes()
            if previous == content:
                continue
            if previous.partition(b'\n')[0] != content.partition(b'\n')[0]:
                raise ValueError('Unexpected destination schema. Review before replacing.')
        pending.append((target, content))
    # Write the source of truth first. A replay reconstructs any interrupted derived indexes.
    for target, content in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            temp = Path(tmp.name)
            tmp.write(content)
        try:
            os.replace(temp, target)
            if target.read_bytes() != content:
                raise ValueError('Read-back failed. Retry this exact observation.')
        finally:
            temp.unlink(missing_ok=True)


def run(root, data, apply):
    checks = load(root)
    if 'window' in data:
        if apply:
            raise ValueError('Window queries are read-only.')
        window = data['window']
        start, end = timestamp(window['start']), timestamp(window['end'])
        if start >= end:
            raise ValueError('Expected start before end.')
        _, changes = compare(checks)
        topics = defaultdict(list)
        for change in changes:
            if start <= change['at'] < end:
                topics[change['topic']].append(change['company'])
        reads = [r for r in checks.values() if start <= r['at'] < end]
        return dict(checks=len(reads), gaps=sum(r['status'] != 'verified' for r in reads),
                    topics={k: dict(changes=len(v), companies=len(set(v))) for k, v in topics.items()})
    incoming = check(data)
    at, company, stream = incoming['at'], incoming['company'], incoming['stream']
    key = at, company, stream
    replay = key in checks
    if replay and checks[key] != incoming:
        raise ValueError('Conflicting replay. Recheck the source.')
    if not replay and any(c == company and t > at for t, c, _ in checks):
        raise ValueError('Stale check. Fetch the current state again.')
    checks[key] = incoming
    latest, changes = compare(checks)
    if apply:
        save(root, checks, incoming, latest, changes)
    new = [] if replay else [r for r in changes if (r['at'], r['company'], r['stream']) == key]
    return dict(preview=not apply, replay=replay, status=incoming['status'], changes=new)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--apply', action='store_true')
args = parser.parse_args()
try:
    csv.field_size_limit(MAX_FIELD)
    print(encode(run(args.root, json.load(sys.stdin), args.apply)))
except (ValueError, OSError, TypeError, AttributeError, KeyError, OverflowError, csv.Error, DecimalException) as exc:
    raise SystemExit(f'Monitoring stopped: {exc}') from None
