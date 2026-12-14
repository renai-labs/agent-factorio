"""Compare one exact proposed operation with a stored approval and prior receipt. No I/O beyond JSON."""

from hashlib import sha256
import json
import sys


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def required(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f'Expected a nonempty {key}.')
    return value


def decide(data, op, key, digest):
    prior = data.get('prior')
    if prior is not None:
        state = prior.get('state')
        if prior.get('key') != key or state not in ('confirmed', 'failed-no-effect'):
            return 'reconcile'
        if state == 'confirmed' and not prior.get('remoteId'):
            return 'reconcile'
        if op['action'] == 'update' and prior.get('remoteId') != op['remoteId']:
            return 'conflict'
        if state == 'confirmed' and prior.get('digest') == digest:
            return 'skip'
        if op['action'] == 'create' and prior.get('remoteId'):
            return 'use-update'
    if op['action'] == 'update' and op['base'] != data.get('current'):
        return 'conflict'
    if data.get('approved') != digest:
        return 'review'
    return 'reserve' if prior is None else 'reclaim'


def publication(data):
    op = data['operation']
    identity = [required(op, field) for field in ('plan', 'kind', 'item', 'target')]
    required(op, 'version')
    if op['kind'] not in ('spec', 'ticket', 'relation') or op['action'] not in ('create', 'update'):
        raise ValueError('Expected a spec, ticket or relation create or update.')
    if not isinstance(op['payload'], dict) or not op['payload']:
        raise ValueError('Supply the fields shown in the preview.')
    if op['action'] == 'update':
        required(op, 'remoteId')
        required(op, 'base')
    elif 'remoteId' in op or 'base' in op:
        raise ValueError('An existing object requires an update.')
    key, digest = fingerprint(identity), fingerprint(op)
    return dict(key=key, digest=digest, next=decide(data, op, key, digest))


try:
    print(json.dumps(publication(json.load(sys.stdin))))
except (TypeError, KeyError, ValueError, AttributeError) as error:
    raise SystemExit(f'Invalid publication: {error}') from None
