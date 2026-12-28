"""Grade complete conversations, merge latest results and compare paired runs."""
import argparse
import hashlib
import json
import math
import os
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ValueError(message)


def string(value):
    check(isinstance(value, str) and value.strip(), 'Expected non-empty text')
    return value


def instant(value):
    date = datetime.fromisoformat(string(value).replace('Z', '+00:00'))
    check(date.tzinfo is not None, 'Timestamps need an offset')
    return date.astimezone(timezone.utc).isoformat()


def sqlite_rows(path):
    rows = {}
    db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        db.execute('pragma query_only = on')
        db.execute('pragma trusted_schema = off')
        for key, pos, at, role, text, name, ok in db.execute(
            'select conversation_id, position, updated, role, text, tool, ok '
            'from quality_events order by conversation_id, position'
        ):
            check(key is not None and isinstance(pos, int), 'Need a conversation and integer position')
            row = rows.setdefault(str(key), dict(id=str(key), events=[], updated=instant(at)))
            check(row.get('position') != pos, 'Ambiguous event order')
            row['position'] = pos
            row['updated'] = max(row['updated'], instant(at))
            if role == 'tool':
                check(ok in (0, 1, None), 'Expected tool result 1, 0 or null')
                row['events'].append(dict(role=role, name=name, ok=None if ok is None else bool(ok)))
            else:
                row['events'].append(dict(role=role, text=text))
    finally:
        db.close()
    return list(rows.values())


def grade(rule, events, grades):
    kind = rule['kind']
    if kind == 'judge':
        result = grades.get(rule['id'], 'unknown')
        check(result in ('pass', 'fail', 'skip', 'unknown'), 'Invalid judge result')
        return result
    user = ''
    tool = None
    count = 0
    results = []
    for event in events:
        if event['role'] == 'user':
            user = event['text'].casefold()
            tool = None
        elif event['role'] == 'tool' and event['name'] == rule.get('tool'):
            count += 1
            tool = event.get('ok')
        elif event['role'] == 'assistant' and kind != 'max_calls':
            match = rule['phrase'].casefold() in event['text'].casefold()
            if kind == 'confirmation' and match:
                results.append('unknown' if tool is None else 'pass' if tool else 'fail')
            elif kind == 'confirmation' and tool is False and rule.get('failure_phrase'):
                if rule['failure_phrase'].casefold() in event['text'].casefold():
                    results.append('pass')
            if kind == 'required' and rule['when'].casefold() in user:
                results.append('pass' if match else 'fail')
    if kind == 'max_calls':
        if count > rule['limit']:
            return 'fail'
        return 'pass' if count else 'skip'
    return next((v for v in ('fail', 'unknown', 'pass') if v in results), 'skip')


def evaluate(data):
    string(data['scope'])
    rules = data['rules']
    fields = dict(confirmation=['tool', 'phrase'], required=['when', 'phrase'],
                  max_calls=['tool'], judge=['rubric'])
    check(isinstance(rules, list) and rules, 'Supply at least one approved rule')
    for rule in rules:
        string(rule['id'])
        if 'failure_phrase' in rule:
            string(rule['failure_phrase'])
        for field in fields[rule['kind']]:
            string(rule[field])
        if rule['kind'] == 'max_calls':
            check(type(rule['limit']) is int and rule['limit'] >= 0, 'Bad call limit')
    check(len({r['id'] for r in rules}) == len(rules), 'Duplicate rule')
    results = {}
    check(isinstance(data['rows'], list) and data['rows'], 'No conversations to evaluate')
    for row in data['rows']:
        key = string(row['id'])
        check(key not in results, 'Combine all turns of each conversation first')
        events = row['events']
        check(isinstance(events, list) and events, 'Missing events')
        for e in events:
            if e['role'] == 'tool':
                string(e['name'])
                check(type(e.get('ok')) is bool or e.get('ok') is None, 'Bad tool status')
            else:
                check(e['role'] in ('assistant', 'user'), 'Unknown role')
                string(e['text'])
        check(any(e['role'] == 'user' for e in events), 'Missing user input')
        check(any(e['role'] == 'assistant' for e in events), 'Missing agent output')
        prompts = [e['text'] for e in events if e['role'] == 'user']
        check(events[0]['role'] == 'user', 'The first turn must start with user input')
        check(next(e['role'] for e in reversed(events) if e['role'] != 'tool') == 'assistant',
              'Conversation is waiting for an answer')
        scores = {r['id']: grade(r, events, row.get('grades', {})) for r in rules}
        cost = row.get('cost_usd')
        if cost is not None:
            check(type(cost) in (float, int) and math.isfinite(cost) and cost >= 0, 'Bad cost')
        results[key] = dict(updated=instant(row['updated']), scores=scores, cost=cost,
                            turns=[hashlib.sha256(p.encode()).hexdigest() for p in prompts])
    return results


def compare(data):
    before, after = data['before'], data['after']
    a, b = evaluate(before), evaluate(after)
    check(a.keys() == b.keys() and before['rules'] == after['rules'] and before['scope'] == after['scope'],
          'Use identical cases, scope and rules')
    check(all(a[k]['turns'] == b[k]['turns'] for k in a), 'Changed test inputs')
    fixed, regressed, unresolved, remaining = [], [], [], []
    for key, row in a.items():
        for rule, old in row['scores'].items():
            new = b[key]['scores'][rule]
            item = [key, rule]
            if new == 'unknown' or old == 'unknown' or (old in ('fail', 'pass') and new == 'skip'):
                unresolved.append(item)
            elif new == 'fail' and old != 'fail':
                regressed.append(item)
            elif old == new == 'fail':
                remaining.append(item)
            elif old == 'fail' and new == 'pass':
                fixed.append(item)
    return dict(fixed=len(fixed), regressed=len(regressed), unresolved=len(unresolved), remaining=len(remaining),
                verified=bool(fixed) and not (regressed or unresolved or remaining),
                cases=dict(remaining=remaining, fixed=fixed, regressed=regressed, unresolved=unresolved))


def stats(rows):
    counts = Counter()
    for row in rows:
        scores = row['scores'].values()
        verdict = next(v for v in ('fail', 'unknown', 'pass', 'skip') if v in scores)
        counts[verdict] += 1
    costs = [r['cost'] for r in rows if r['cost'] is not None]
    return dict(total=len(rows), passed=counts['pass'], failed=counts['fail'], unknown=counts['unknown'],
                skipped=counts['skip'], cost_usd=round(sum(costs), 6) if costs else None, priced=len(costs))


def monitor(data, path):
    incoming = evaluate(data)
    saved = {}
    if path and path.exists():
        state = json.loads(path.read_text())
        check(state['scope'] == data['scope'] and state['rules'] == data['rules'],
              'Start a new state file for a new scope or rule version')
        saved = state['records']
    changed = {}
    for key, row in incoming.items():
        prior = saved.get(key)
        if prior and prior['updated'] == row['updated']:
            check(prior == row, 'Conflicting grades at the same revision')
        if not prior or prior['updated'] < row['updated']:
            if prior:
                check(row['turns'][:len(prior['turns'])] == prior['turns'], 'Load the full session before updating')
            saved[key] = changed[key] = row
    by_day = {}
    checks = {rule['id']: Counter() for rule in data['rules']}
    for row in saved.values():
        by_day.setdefault(row['updated'][:10], []).append(row)
        for rule, verdict in row['scores'].items():
            checks[rule][verdict] += 1
    issues = {k: v['fail'] for k, v in checks.items() if v['fail']}
    days = [dict(date=d, **stats(by_day[d])) for d in sorted(by_day)]
    dashboard = dict(days=days, through=max(r['updated'] for r in saved.values()))
    result = dict(summary=stats(list(saved.values())), checks=checks, issues=issues, dashboard=dashboard, changed=changed)
    if path:
        temp = path.with_suffix(path.suffix + '.partial')
        with temp.open('x') as f:
            json.dump(dict(scope=data['scope'], rules=data['rules'], records=saved), f)
        os.replace(temp, path)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--state', type=Path)
    parser.add_argument('--sqlite', type=Path)
    parser.add_argument('--compare', action='store_true')
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
        if args.sqlite:
            check(not data['rows'], 'Use either database or rows')
            data['rows'] = sqlite_rows(args.sqlite)
        if args.compare:
            check(not args.state and not args.sqlite, 'Run comparisons separately')
            result = compare(data)
        else:
            result = monitor(data, args.state)
        print(json.dumps(result, allow_nan=False))
    except (KeyError, TypeError, ValueError, AttributeError, OSError, sqlite3.Error, OverflowError) as error:
        sys.exit(f'Cannot grade this batch: {error}')
