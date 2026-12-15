"""Reduce confirmed obstacle history to one status per dependency as of the report cutoff."""

from collections import defaultdict
from datetime import datetime, timezone
import json
import sys


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Expected an offset-aware timestamp.')
    return stamp.astimezone(timezone.utc)


def summarize(data):
    start, end = instant(data['start']), instant(data['end'])
    if start >= end:
        raise ValueError('Empty or reversed interval.')
    checked = set(data['checked'])
    history = defaultdict(list)
    for event in data['events']:
        stamp = instant(event['at'])
        if stamp >= end:
            continue
        if not event['id'] or not event['source'] or event['state'] not in ('blocked', 'cleared'):
            raise ValueError('Each observation needs a blocker ID, source and explicit state.')
        history[event['id']].append((stamp, event['state'], event['source']))

    result = {}
    for key, observations in history.items():
        previous = since = None
        conflict = False
        for stamp, state, source in sorted(observations):
            if previous and previous[1] != state:
                conflict |= previous[0] == stamp
            if not previous or previous[1] != state:
                since = stamp
            previous = stamp, state, source
        if conflict or key not in checked:
            result[key] = {'status': 'unknown'}
        elif state == 'blocked':
            result[key] = {'status': 'new' if since >= start else 'ongoing', 'source': source,
                           'since': since.isoformat(), 'hours': int((end - since).total_seconds() // 3600)}
        elif since >= start:
            result[key] = {'status': 'cleared', 'source': source, 'at': since.isoformat()}
    return result


print(json.dumps(summarize(json.load(sys.stdin)), sort_keys=True))
