"""Resolve unambiguous dates relative to the evidence, never the processing clock."""

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Offset required')
    return stamp.astimezone(timezone.utc)


def resolve(args):
    phrase = args.phrase.strip()
    if not phrase:
        return {}
    anchor = instant(args.at)
    local = anchor.astimezone(ZoneInfo(args.zone)).date()
    relative = {'today': 0, 'tomorrow': 1, 'day after tomorrow': 2}
    if phrase.lower() in relative:
        day = local + timedelta(days=relative[phrase.lower()])
    elif re.fullmatch(r'\d{4}-\d{2}-\d{2}', phrase):
        day = date.fromisoformat(phrase)
    elif re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2})', phrase):
        due = instant(phrase)
        if due <= anchor:
            return {'review': 'Deadline is not after the commitment.'}
        return {'dueAt': due.isoformat().replace('+00:00', 'Z')}
    else:
        return {'review': 'Confirm the exact date and any intended time and zone.'}
    if day < local:
        return {'review': 'Deadline predates the commitment.'}
    return {'date': day.isoformat()}


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--at', required=True)
parser.add_argument('--zone', required=True)
parser.add_argument('--phrase', required=True)
try:
    result = resolve(parser.parse_args())
except (ValueError, OverflowError, ZoneInfoNotFoundError):
    result = {'review': 'Check meeting time, timezone and calendar date.'}
print(json.dumps(result))
