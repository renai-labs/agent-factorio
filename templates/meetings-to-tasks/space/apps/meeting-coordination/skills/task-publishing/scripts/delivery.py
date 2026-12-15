"""Compute an operation key and compare a proposed delivery to its approval and prior receipt."""

from hashlib import sha256
import json
import sys


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def required(op, field):
    value = op.get(field)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f'Expected a stable {field}.')
    return value


def decision(data, op, key, fingerprint):
    prior = data.get('prior')
    if prior is not None:
        state = prior.get('state')
        if prior.get('key') != key or state not in ('confirmed', 'failed-no-effect'):
            return 'reconcile'
        if state == 'confirmed' and not prior.get('remoteId'):
            return 'reconcile'
        if op['action'] == 'update' and prior.get('remoteId') != op['remoteId']:
            return 'conflict'
        if state == 'confirmed' and prior.get('digest') == fingerprint:
            return 'skip'
        if op['action'] == 'create' and prior.get('remoteId'):
            return 'conflict'
    if op['action'] == 'update' and op['base'] != data.get('current'):
        return 'conflict'
    if data.get('approved') != fingerprint:
        return 'review'
    return 'reserve' if prior is None else 'reclaim'


def evaluate(data):
    op = data['operation']
    key = digest([required(op, field) for field in ('kind', 'item', 'target')])
    required(op, 'version')
    actions = {'task': ('create', 'update'), 'assignment': ('update',),
               'recap': ('create', 'update'), 'reminder': ('create',)}
    if op['action'] not in actions[op['kind']]:
        raise ValueError('Invalid action for this delivery kind.')
    if not isinstance(op['payload'], dict) or not op['payload']:
        raise ValueError('Supply the exact reviewed fields.')
    if op['action'] == 'update':
        required(op, 'base')
        required(op, 'remoteId')
    elif 'base' in op or 'remoteId' in op:
        raise ValueError('A create must not target an existing record.')
    fingerprint = digest(op)
    return dict(key=key, digest=fingerprint, next=decision(data, op, key, fingerprint))


try:
    print(json.dumps(evaluate(json.load(sys.stdin))))
except (KeyError, AttributeError, TypeError, ValueError) as error:
    raise SystemExit(f'Invalid delivery: {error}') from None
