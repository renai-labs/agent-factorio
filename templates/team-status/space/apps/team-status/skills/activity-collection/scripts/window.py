"""Return half-open UTC bounds. Infer the previous local cutoff only for a preview."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise argparse.ArgumentTypeError('Include the UTC offset or Z.')
    return stamp.astimezone(timezone.utc)


def utc(stamp):
    return stamp.isoformat().replace('+00:00', 'Z')


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cadence', choices=['daily', 'weekly'], required=True)
parser.add_argument('--zone', required=True)
parser.add_argument('--end', type=instant, required=True)
parser.add_argument('--since', type=instant)
args = parser.parse_args()
try:
    zone = ZoneInfo(args.zone)
except (ValueError, ZoneInfoNotFoundError):
    parser.error('Choose a valid IANA timezone.')

start = args.since
if start is None:
    local = args.end.astimezone(zone) - timedelta(days=7 if args.cadence == 'weekly' else 1)
    while args.cadence == 'daily' and local.weekday() >= 5:
        local -= timedelta(days=1)
    if local.utcoffset() != local.replace(fold=1).utcoffset():
        parser.error('Local cutoff is ambiguous or missing. Specify --since with an offset.')
    start = local.astimezone(timezone.utc)
if start >= args.end:
    parser.error('The cutoff must follow the last checkpoint.')
print(json.dumps({'start': utc(start), 'end': utc(args.end)}))
