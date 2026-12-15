"""Compute a stable delivery identity and an independent digest of the proposed copy."""

import argparse
import hashlib
import json
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('product', 'edition', 'format', 'target'):
        parser.add_argument('--' + field, required=True)
    route = vars(parser.parse_args())
    if any(not value.strip() or value != value.strip() for value in route.values()):
        parser.error('Use nonempty IDs without surrounding whitespace.')
    copy = sys.stdin.buffer.read()
    if not copy.strip():
        parser.error('An empty update cannot be sent.')
    identity = json.dumps(route, sort_keys=True, separators=(',', ':')).encode()
    print(json.dumps({'key': hashlib.sha256(identity).hexdigest(), 'digest': hashlib.sha256(copy).hexdigest()}))


if __name__ == '__main__':
    main()
