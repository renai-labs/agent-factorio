"""Plan one delivery from its stable identity, exact copy and prior reservation. No network or storage."""

import argparse
from hashlib import sha256
import json
import sys


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--plan', required=True)
parser.add_argument('--kind', required=True, choices=['daily', 'weekly', 'check-in', 'one-off'])
parser.add_argument('--edition', required=True)
parser.add_argument('--target', required=True)
parser.add_argument('--prior', choices=['sending', 'queued', 'unknown', 'sent', 'failed-no-effect'])
parser.add_argument('--digest', help='Digest in the prior reservation')
args = parser.parse_args()
parts = [args.plan, args.kind, args.edition, args.target]
body = sys.stdin.buffer.read()
if not body.strip() or any(not part.strip() or part != part.strip() for part in parts):
    parser.error('Provide exact identifiers and nonempty copy.')
if bool(args.prior) != bool(args.digest):
    parser.error('A prior reservation requires both --prior and --digest.')
key = sha256(json.dumps(parts, separators=(',', ':')).encode()).hexdigest()
digest = sha256(body).hexdigest()
if not args.prior:
    action = 'reserve'
elif args.prior in ('sending', 'queued', 'unknown'):
    action = 'reconcile'
elif digest != args.digest:
    action = 'review'
elif args.prior == 'sent':
    action = 'skip'
else:
    action = 'reclaim'
print(json.dumps({'key': key, 'digest': digest, 'action': action}))
