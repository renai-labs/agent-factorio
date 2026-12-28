"""Validate AI proposals for free-text agents. Emit only inactive evaluator definitions."""
import argparse
import json
import sys

VERDICTS = ('skip', 'unknown', 'pass', 'fail')


def structure(properties):
    return dict(type='object', properties=properties, required=list(properties), additionalProperties=False)


def schema():
    text = dict(type='string', minLength=1)
    variants = [structure(dict(id=text, kind=dict(type='string', enum=[kind]), **fields)) for kind, fields in [
        ('judge', {key: text for key in VERDICTS}),
        ('max_calls', dict(tool=text, limit=dict(type='integer', minimum=0)))]]
    return structure(dict(rules=dict(type='array', minItems=1, maxItems=3, items=dict(anyOf=variants))))


def compile_draft(data):
    rules = data['rules']
    if set(data) != {'rules'} or not isinstance(rules, list) or not 1 <= len(rules) <= 3:
        raise ValueError('Provide one to three rules only')
    prepared = []
    ids = set()
    for rule in rules:
        key, kind = rule['id'], rule['kind']
        if not isinstance(key, str) or not key.strip() or key in ids:
            raise ValueError('Use unique nonempty rule IDs')
        ids.add(key)
        if kind == 'judge':
            if set(rule) != {'id', 'kind', *VERDICTS} or any(
                    not isinstance(rule[v], str) or not rule[v].strip() for v in VERDICTS):
                raise ValueError('Define skip, unknown, pass and fail for each judge')
            rubric = '\n'.join(f'{v}: {rule[v]}' for v in VERDICTS)
            prepared.append(dict(id=key, kind=kind, rubric=rubric))
        elif kind == 'max_calls':
            if set(rule) != {'id', 'kind', 'tool', 'limit'} or type(rule['limit']) is not int or rule['limit'] < 0:
                raise ValueError('Provide a nonnegative integer call limit')
            if not isinstance(rule['tool'], str) or not rule['tool'].strip():
                raise ValueError('Provide the exact tool name')
            prepared.append(rule)
        else:
            raise ValueError('Use judge for free text or max_calls for a numeric limit')
    return dict(rules=prepared)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--schema', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(schema() if args.schema else compile_draft(json.load(sys.stdin))))
    except (ValueError, KeyError, TypeError) as error:
        sys.exit(f'Invalid draft: {error}')
