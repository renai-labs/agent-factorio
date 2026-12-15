"""Check a proposed ticket graph. The result describes ordering, never permission to write."""

from graphlib import CycleError, TopologicalSorter
import json
import sys


def identifier(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError('Expected a nonempty, unpadded ID.')
    return value


def ids(values):
    if not isinstance(values, list):
        raise ValueError('Expected an array of IDs.')
    unique = {identifier(value) for value in values}
    if len(values) != len(unique):
        raise ValueError('Repeated ID in a list.')
    return unique


def plan(data):
    requirements = ids(data['requirements'])
    approved = ids(data.get('approved', []))
    if not requirements or not isinstance(data['tickets'], list):
        raise ValueError('Supply requirements and a ticket list.')
    coverage = {key: {'implementation': [], 'verification': []} for key in sorted(requirements)}
    graph, actions, remote = {}, {}, set()
    for row in data['tickets']:
        key = identifier(row['id'])
        action = row['action']
        if key in graph or action not in ('create', 'update', 'reuse', 'defer'):
            raise ValueError('Repeated ticket ID or invalid action.')
        if action in ('reuse', 'update'):
            reference = identifier(row['remoteId'])
            if reference in remote:
                raise ValueError('Two tickets map to the same remote item.')
            remote.add(reference)
        elif action == 'create' and 'remoteId' in row:
            raise ValueError('A create cannot target an existing item.')
        graph[key] = ids(row.get('dependsOn', []))
        actions[key] = action
        covers, verifies = ids(row['covers']), ids(row['verifies'])
        if not (covers or verifies) or not (covers | verifies) <= requirements:
            raise ValueError(f'{key}: missing or unknown requirement.')
        if action != 'defer':
            for req in covers:
                coverage[req]['implementation'].append(key)
            for req in verifies:
                coverage[req]['verification'].append(key)

    writable = {key for key, action in actions.items() if action in ('create', 'update')}
    if not approved <= writable:
        raise ValueError('Only proposed creates or updates can be selected.')
    for key, needs in graph.items():
        if needs - graph.keys():
            raise ValueError(f'{key}: unknown prerequisite {sorted(needs - graph.keys())}.')
    order = TopologicalSorter(graph)
    order.prepare()
    available, selected, held, waves = set(), [], {}, []
    while order.is_active():
        wave = sorted(order.get_ready())
        writes = [key for key in wave if key in writable]
        if writes:
            waves.append(writes)
        for key in wave:
            if key not in approved and actions[key] != 'reuse':
                continue
            missing = graph[key] - available
            if missing:
                held[key] = sorted(missing)
                continue
            available.add(key)
            if key in approved:
                selected.append(key)
        order.done(*wave)

    gaps, remaining = {}, []
    for req, links in coverage.items():
        missing = [kind for kind, keys in links.items() if not keys]
        if missing:
            gaps[req] = missing
        if missing or any(set(keys) - available for keys in links.values()):
            remaining.append(req)
    return dict(waves=waves, coverage=coverage, gaps=gaps, selected=selected, held=held, remaining=remaining)


try:
    print(json.dumps(plan(json.load(sys.stdin))))
except CycleError as error:
    raise SystemExit('Dependency cycle: ' + ' -> '.join(error.args[1])) from None
except (TypeError, KeyError, ValueError, AttributeError) as error:
    raise SystemExit(f'Invalid plan: {error}') from None
