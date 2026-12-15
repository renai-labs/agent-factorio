"""Compute stable delivery keys and check approval, retries and remote revisions. No external writes."""

from hashlib import sha256
import json
import sys


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def required(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f'Expected a stable {field}.')
    return value


def next_step(data, op, key, fingerprint):
    prior = data.get('prior')
    if prior is not None:
        state = prior.get('state')
        if prior.get('key') != key or state not in ('confirmed', 'failed-no-effect'):
            return 'reconcile'
        if state == 'confirmed' and not prior.get('remote_id'):
            return 'reconcile'
        if op['action'] == 'update' and prior.get('remote_id') != op['remote_id']:
            return 'conflict'
        if state == 'confirmed' and prior.get('digest') == fingerprint:
            return 'skip'
        if op['action'] == 'create' and prior.get('remote_id'):
            return 'conflict'
    if op['action'] == 'update' and data.get('current') != op['base']:
        return 'conflict'
    if data.get('approved') != fingerprint:
        return 'review'
    return 'reserve' if prior is None else 'reclaim'


def evaluate(data):
    op = data['operation']
    key = digest([required(op, name) for name in ('product', 'kind', 'item', 'target')])
    if op['kind'] not in ('ticket', 'report', 'alert') or op['action'] not in ('create', 'update'):
        raise ValueError('Use a supported operation.')
    if not isinstance(op['payload'], dict) or not op['payload']:
        raise ValueError('Supply the exact fields shown in the preview.')
    if op['action'] == 'update':
        required(op, 'remote_id')
        required(op, 'base')
    elif 'base' in op or 'remote_id' in op:
        raise ValueError('An existing item requires an update.')
    fingerprint = digest(op)
    return dict(key=key, digest=fingerprint, next=next_step(data, op, key, fingerprint))


try:
    print(json.dumps(evaluate(json.load(sys.stdin))))
except (TypeError, ValueError, KeyError, AttributeError) as error:
    raise SystemExit(f'Invalid delivery: {error}') from None
