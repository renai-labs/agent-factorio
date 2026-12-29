"""Convert selected root turns from trace exports into complete conversation rows."""
import argparse
import os
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
import json
import sys
from datetime import datetime, timezone


def decoded(value):
    if isinstance(value, str) and value.strip().startswith(('[', '{')):
        try:
            return json.loads(value)
        except ValueError:
            return value
    return value


def message(value, role):
    value = decoded(value)
    if isinstance(value, list):
        for item in reversed(value):
            if isinstance(item, dict) and item.get('role', role) != role:
                continue
            return message(item, role)
    if isinstance(value, dict):
        for k in ('messages', 'message', 'content', 'parts', 'text', 'value',
                  'question' if role == 'user' else 'answer', 'input' if role == 'user' else 'output'):
            if k in value:
                return message(value[k], role)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'Missing {role} text. Check capture and field mapping.')
    return dict(role=role, text=value)


def timestamp(value):
    if isinstance(value, (int, float)) or (isinstance(value, str) and value.isdigit()):
        n = float(value)
        return datetime.fromtimestamp(n / (1e9 if n >= 1e17 else 1000 if n >= 1e12 else 1), timezone.utc).isoformat()
    at = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if at.tzinfo is None:
        raise ValueError('Include UTC offset')
    return at.astimezone(timezone.utc).isoformat()


def turn(source, raw):
    key = raw.get('sessionId') or raw.get('trace_id') or raw.get('id')
    at = raw.get('timestamp')
    data = raw
    cost = None
    tools = raw.get('tools', [])
    if source == 'langfuse':
        cost = raw.get('totalCost')
        observations = raw.get('observations', [])
        if any(not isinstance(o, dict) for o in observations):
            raise ValueError('Fetch the full Langfuse trace with observation objects')
        tools = sorted([o for o in observations if o.get('type') == 'TOOL'],
                       key=lambda o: timestamp(o.get('endTime') or o['startTime']))
    elif source == 'posthog':
        p = raw['properties']
        key = p.get('$ai_session_id') or p['$ai_trace_id']
        cost = p.get('$ai_total_cost_usd')
        data = dict(input=p['$ai_input'], output=p['$ai_output_choices'])
    elif source == 'braintrust':
        key = raw.get('session_id') or raw['root_span_id']
        at = raw['created']
    elif source == 'langsmith':
        at = raw['start_time']
        key = raw.get('trace_id') or raw['id']
        data = dict(input=raw['inputs'], output=raw['outputs'])
    elif source == 'datadog':
        attrs = raw['attributes']
        key = attrs['trace_id']
        at = attrs['start_ns']
        data = attrs['meta']
    elif source in ('sentry', 'otel'):
        if source == 'otel':
            attrs = {a['key']: a['value'].get('stringValue') for a in raw['attributes']}
            at = raw['startTimeUnixNano']
            key = attrs.get('gen_ai.conversation.id') or raw['traceId']
        else:
            attrs = raw['data']
            key = attrs.get('gen_ai.conversation.id') or raw['trace_id']
        data = dict(input=attrs['gen_ai.input.messages'], output=attrs['gen_ai.output.messages'])
    else:
        raise ValueError('Unknown source')
    if not key:
        raise ValueError('Missing conversation key')
    events = [message(data['input'], 'user')]
    for item in tools:
        out = decoded(item.get('output'))
        status = item.get('ok', out.get('success') if isinstance(out, dict) else None)
        if item.get('level') == 'ERROR':
            status = False
        events.append(dict(role='tool', name=item['name'], ok=status))
    events.append(message(data['output'], 'assistant'))
    start = timestamp(at)
    revision = timestamp(raw.get('updatedAt') or raw.get('endTime') or start)
    return str(key), start, revision, events, cost


def langfuse_observations(records):
    traces = {}
    for obs in records:
        group = traces.setdefault((obs['projectId'], obs['traceId']), {})
        if obs['id'] in group and group[obs['id']] != obs:
            raise ValueError('Conflicting observation revisions')
        group[obs['id']] = obs
    for (_, trace), group in traces.items():
        roots = [o for o in group.values() if o.get('isRootObservation') or not o.get('parentObservationId')]
        if len(roots) != 1:
            raise ValueError('Fetch all observations for each trace before grading')
        root = roots[0]
        if not root.get('endTime'):
            raise ValueError('Unfinished root observation')
        for o in group.values():
            if o != root and o.get('parentObservationId') not in group:
                raise ValueError('Incomplete observation tree')
            if o['type'] == 'TOOL' and (not o.get('endTime') or timestamp(o['endTime']) > timestamp(root['endTime'])):
                raise ValueError('Tool result outside the completed turn')
        costs = [o.get("totalCost") for o in group.values() if o["type"] in ("GENERATION", "EMBEDDING")]
        yield dict(id=trace, sessionId=root.get('sessionId'), timestamp=root['startTime'],
                   endTime=root['endTime'], input=root['input'], output=root['output'],
                   observations=list(group.values()), totalCost=sum(costs) if costs and None not in costs else None)


def database_rows(records):
    """Consume ordered, scoped conversations. Never copy raw tool inputs or results."""
    for row in records:
        pending = {}
        events = []
        for item in row['messages']:
            role = item['role']
            if role == 'tool':
                key = item['id']
                if key not in pending:
                    raise ValueError('Unmatched or repeated tool result')
                ok = item.get('ok')
                if ok is not None and type(ok) is not bool:
                    raise ValueError('Expected an explicit boolean or null status')
                event = dict(role=role, name=pending.pop(key), ok=ok)
                if item.get('evidence') is not None:
                    evidence = item['evidence']
                    if not isinstance(evidence, str) or not evidence.strip():
                        raise ValueError('Provide only reviewed evidence text')
                    event['evidence'] = evidence
                events.append(event)
                continue
            calls = item.get('tool_calls') or []
            if role not in ('user', 'assistant') or (calls and role != 'assistant'):
                raise ValueError('Expected user input or assistant output')
            if pending and role == 'user':
                raise ValueError('Unresolved tool calls at turn boundary')
            content = item.get('content')
            if content or not calls:
                if not isinstance(content, str) or not content.strip():
                    raise ValueError('Expected message text')
                events.append(dict(role=role, text=content))
            for call in calls:
                key = call['id']
                if not isinstance(key, str) or not key.strip() or key in pending:
                    raise ValueError('Missing or ambiguous tool call ID')
                pending[key] = call['name']
        if pending:
            raise ValueError('Missing tool result')
        yield dict(id=row['id'], updated=timestamp(row['updated']), events=events)


def convert(source, records):
    if source == 'database':
        yield from database_rows(records)
        return
    if source == "langfuse" and records and "traceId" in records[0] and "startTime" in records[0]:
        records = langfuse_observations(records)
    grouped = {}
    for raw in records:
        key, start, revision, events, cost = turn(source, raw)
        turns = grouped.setdefault(key, {})
        if start in turns:
            raise ValueError('Repeated or ambiguous turn time. Deduplicate and order the source first.')
        turns[start] = (revision, events, cost)
    for key, turns in grouped.items():
        versions, chunks, costs = zip(*(turns[k] for k in sorted(turns)))
        yield dict(id=key, updated=max(versions), events=[e for chunk in chunks for e in chunk],
                   cost_usd=sum(costs) if None not in costs else None)


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError('Use the verified Langfuse origin directly')


def fetch(args):
    if args.source != 'langfuse' or not all((args.start, args.end, args.project, args.environment, args.agent)):
        raise ValueError('Specify a Langfuse project, environment, agent, start and end')
    host = urlsplit(args.host)
    if not host.hostname or host.username or host.password or host.query or host.fragment or host.path.strip('/'):
        raise ValueError('Expected a Langfuse origin')
    if host.scheme != 'https' and not (host.scheme == 'http' and host.hostname in ('localhost', '127.0.0.1')):
        raise ValueError('Use HTTPS for Langfuse')
    start, end = timestamp(args.start), timestamp(args.end)
    if start >= end:
        raise ValueError('Expected a positive window')
    key = os.environ['LANGFUSE_SECRET_KEY']
    headers = {'Authorization': 'Bearer ' + key, 'langfuse-project-id': args.project}
    endpoint = args.host.rstrip('/') + '/api/public/v2/observations?'
    client = build_opener(DirectOnly)

    def pages(**params):
        params.update(limit=100, environment=args.environment)
        for _ in range(50):
            request = Request(endpoint + urlencode(params), headers=headers)
            with client.open(request, timeout=25) as response:
                page = json.load(response)
            for obs in page['data']:
                if obs['projectId'] != args.project or obs['environment'] != args.environment:
                    raise ValueError('Unexpected project or environment')
                yield obs
            cursor = page['meta'].get('cursor')
            if not cursor:
                return
            params['cursor'] = cursor
        raise ValueError('Too many pages. Narrow the window.')

    # Filter root metadata before requesting any conversation content.
    roots = pages(fields='core,basic', name=args.agent, isRootObservation='true',
                  fromStartTime=start, toStartTime=end)
    selected = {}
    for obs in roots:
        if obs['name'] != args.agent or not obs['isRootObservation']:
            raise ValueError('Unexpected root observation')
        if not obs.get('endTime') or timestamp(obs['endTime']) > end:
            raise ValueError('Window overlaps an unfinished trace. Retry with a settled window.')
        selected[obs['traceId']] = obs['id']
        if len(selected) > args.max_traces:
            raise ValueError('Trace budget exceeded. Narrow the window.')
    for trace, root in selected.items():
        observations = list(pages(fields='core,basic,io,usage', traceId=trace))
        if any(o['traceId'] != trace for o in observations) or not any(o['id'] == root for o in observations):
            raise ValueError('Could not recover the selected trace')
        yield from observations


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['database', 'langfuse', 'posthog', 'sentry', 'braintrust', 'langsmith', 'datadog', 'otel'])
    for flag in ('host', 'project', 'environment', 'agent', 'start', 'end'):
        parser.add_argument('--' + flag)
    parser.add_argument('--max-traces', type=int, default=100)
    args = parser.parse_args()
    try:
        data = list(fetch(args)) if args.host else json.load(sys.stdin)
        print(json.dumps(list(convert(args.source, data)), allow_nan=False))
    except (ValueError, AttributeError, IndexError, KeyError, TypeError, OverflowError, OSError) as error:
        sys.exit(f'Cannot map complete root turns: {error}')
