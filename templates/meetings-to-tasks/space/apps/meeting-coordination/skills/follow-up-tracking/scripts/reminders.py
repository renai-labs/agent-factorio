"""Group eligible task IDs for a single occurrence. This does not authorize or send messages."""

from datetime import datetime, timedelta
import json
import sys


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Use offset-aware instants.')
    return stamp


def groups(data):
    lead = data['leadMinutes']
    if type(lead) is not int or lead <= 0:
        raise ValueError('Use a positive whole number of minutes.')
    start, now = instant(data['start']), instant(data['now'])
    if data['canceled'] is not False or not start - timedelta(minutes=lead) <= now < start:
        return {}
    recipients = data['recipients']
    if not isinstance(recipients, list) or not all(isinstance(x, str) and x.strip() for x in recipients):
        raise ValueError('Supply eligible recipient IDs as an array.')
    permitted = set(recipients)
    seen, result = {}, {}
    for task in data['tasks']:
        key, owner = task['id'], task['owner']
        if not isinstance(key, str) or not key.strip():
            raise ValueError('Missing task ID.')
        if key in seen:
            if seen[key] != task:
                raise ValueError('Conflicting task records. Recheck before contacting anyone.')
            continue
        seen[key] = task
        if task['verified'] is True and owner in permitted and task['state'] in ('open', 'blocked'):
            result.setdefault(owner, []).append(key)
    return result


try:
    print(json.dumps(groups(json.load(sys.stdin)), sort_keys=True))
except (KeyError, AttributeError, TypeError, ValueError, OverflowError) as error:
    raise SystemExit(f'Cannot prepare reminders: {error}') from None
