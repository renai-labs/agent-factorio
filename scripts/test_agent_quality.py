"""Run the shipped skill with synthetic conversations, a real database and a disposable Drive."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / 'templates/agent-quality-monitor/space/apps/quality-kit/skills/quality-eval'
SCRIPT = SKILL / 'scripts/quality.py'
RULES = [
    dict(id='refund', kind='confirmation', tool='refund_order', phrase='refund issued', failure_phrase='could not refund'),
    dict(id='price', kind='required', when='price', phrase='$19'),
    dict(id='calls', kind='max_calls', tool='lookup', limit=1),
    dict(id='handoff', kind='required', when='human', phrase='transferred'),
]


def support_agent(index, fixed):
    """A deliberately faulty support policy, with the same 100 requests before and after."""
    broken = not fixed and index < 40
    user, tool, response = [
        ('refund', 'refund_order', 'Refund issued' if broken else 'Could not refund'),
        ('price', None, 'It costs $29' if broken else 'It costs $19'),
        ('track', 'lookup', 'In transit'),
        ('human', None, 'Try again' if broken else 'Transferred to a human'),
    ][index % 4]
    steps = [dict(role='user', text=user)]
    if tool:
        steps += [dict(role='tool', name=tool, ok=tool == 'lookup')] * (2 if broken and tool == 'lookup' else 1)
    steps.append(dict(role='assistant', text=response))
    return dict(id='private-' + str(index), updated='2026-01-01T12:00:00Z', events=steps)


def batch(fixed=False):
    return dict(scope='support-prod', rules=RULES, rows=[support_agent(i, fixed) for i in range(100)])


class Quality(unittest.TestCase):
    def test_database_pairs_reordered_results_and_exposes_only_selected_evidence(self):
        tool = SKILL.parent / 'quality-sources/scripts/import_rows.py'
        messages = [
            dict(role='user', content='Return the hat'),
            dict(role='assistant', tool_calls=[dict(id='a', name='lookup'), dict(id='b', name='refund')]),
            dict(role='tool', id='b', ok=True, evidence='Returned shoes', content='private output'),
            dict(role='tool', id='a', ok=None),
            dict(role='assistant', content='Refund issued'),
        ]
        row = dict(id='one', updated='2026-01-01T12:00:00Z', messages=messages)
        def run():
            return subprocess.run([sys.executable, '-I', tool, 'database'], input=json.dumps([row]),
                                  text=True, capture_output=True)
        valid = run()
        self.assertEqual(valid.returncode, 0, valid.stderr)
        events = json.loads(valid.stdout)[0]['events']
        self.assertEqual(events[1:3], [dict(role='tool', name='refund', ok=True, evidence='Returned shoes'),
                                      dict(role='tool', name='lookup', ok=None)])
        self.assertNotIn('private output', valid.stdout)
        messages.pop(2)
        self.assertNotEqual(run().returncode, 0)
        messages.insert(2, dict(role='tool', id='a', ok=True))
        self.assertNotEqual(run().returncode, 0)

    def test_free_text_draft_rejects_echo_and_literal_rules(self):
        script = SKILL / 'scripts/draft.py'
        for bad in [dict(conversations=[]), dict(rules=RULES),
                    dict(rules=[dict(id='a', kind='judge', passed='yes')])]:
            run = subprocess.run([sys.executable, '-I', script], input=json.dumps(bad), text=True, capture_output=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn('Invalid draft', run.stderr)

    def test_draft_compiles_standalone_rubric_and_call_limit(self):
        script = SKILL / 'scripts/draft.py'
        rules = [dict(id='answer', kind='judge', **{'pass':'Follows policy', 'fail':'Contradicts policy',
                     'skip':'Unrelated', 'unknown':'Missing evidence'}), RULES[2]]
        run = subprocess.run([sys.executable, '-I', script], input=json.dumps(dict(rules=rules)),
                             text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        compiled = json.loads(run.stdout)['rules']
        self.assertIn('Missing evidence', compiled[0]['rubric'])
        data = dict(batch(), rules=compiled)
        self.assertEqual(self.invoke(data)['issues'], {'calls': 10})

    def test_truncated_turn_cannot_hide_failure(self):
        data = batch(True)
        bad = batch()
        for run in [data, bad]:
            run['rows'][1]['events'].append(dict(role='user', text='Where is it?'))
        self.invoke(dict(before=bad, after=data), '--compare', valid=False)

    def test_newer_partial_session_does_not_erase_older_failure(self):
        first = support_agent(1, False)
        follow = support_agent(2, True)
        whole = dict(first, events=first['events'] + follow['events'])
        self.invoke(dict(batch(), rows=[whole]), '--state', self.state)
        partial = dict(follow, id=first['id'], updated='2026-01-02T00:00:00Z')
        self.invoke(dict(batch(), rows=[partial]), '--state', self.state, valid=False)

    def test_retry_has_no_changed_rows_and_counts_are_per_rule(self):
        snapshot = batch()
        result = self.invoke(snapshot, '--state', self.state)
        retry = self.invoke(snapshot, '--state', self.state)
        self.assertEqual(retry['changed'], {})
        self.assertEqual(result['checks']['refund']['fail'], 10)
        self.assertEqual(result['checks']['refund']['skip'], 75)
        self.assertEqual(result['checks']['refund']['pass'], 15)

    def test_optional_experiment_shows_counts_and_omits_case_references(self):
        result = self.invoke(batch())
        comparison = self.invoke(dict(before=batch(), after=batch(True)), '--compare')
        compare_file = self.root / 'private.json'
        compare_file.write_text(json.dumps(comparison))
        out = self.root / 'dashboard'
        command = [sys.executable, '-I', SKILL.parent / 'quality-dashboard/scripts/build.py', out,
                   '--comparison', compare_file]
        run = subprocess.run(command, input=json.dumps(result), capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        html = (out / 'index.html').read_text()
        self.assertIn('"fixed":40', html)
        self.assertNotIn('private-', html)
        self.assertNotIn('refund_order', html)

    def test_publish_only_approved_aggregates(self):
        result = self.invoke(batch())
        result['dashboard']['days'][0]['secret'] = '</script>leak'
        out = self.root / 'dashboard'
        command = [sys.executable, '-I', SKILL.parent / 'quality-dashboard/scripts/build.py', out]
        run = subprocess.run(command, input=json.dumps(result), capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        html = (out / 'index.html').read_text()
        for private in ['private-', 'refund_order', 'support-prod', '</script>leak', 'handoff']:
            self.assertNotIn(private, html)
        self.assertIn('"failed":40', html)
        result['dashboard']['days'][0]['passed'] = 'private-1'
        bad = subprocess.run(command[:-1] + [self.root / "malformed", "--cost"], input=json.dumps(result), capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(html, (out / 'index.html').read_text())

    def test_langfuse_observation_pages_join_by_trace_and_require_root(self):
        root = dict(projectId='demo', traceId='t', id='r', startTime='2026-01-01T00:00:00Z',
                    endTime='2026-01-01T00:00:04Z', type='AGENT', input='refund', output='Refund issued')
        tool = dict(root, id='child', type='TOOL', parentObservationId='r', name='refund_order',
                    endTime='2026-01-01T00:00:02Z', output='{"success":false}')
        command = [sys.executable, '-I', SKILL.parent / 'quality-sources/scripts/import_rows.py', 'langfuse']
        result = subprocess.run(command, input=json.dumps([tool, root, tool]), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.invoke(dict(batch(), rows=json.loads(result.stdout)))['issues'], {'refund': 1})
        incomplete = subprocess.run(command, input=json.dumps([tool]), text=True, capture_output=True)
        self.assertNotEqual(incomplete.returncode, 0)

    def test_unapproved_failure_reply_and_partial_fixes_are_not_verified(self):
        data = batch(True)
        data['rows'][0]['events'][-1]['text'] = 'All good!'
        self.assertFalse(self.invoke(dict(before=batch(), after=data), '--compare')['verified'])
        data['rows'][0] = support_agent(0, False)
        self.assertFalse(self.invoke(dict(before=batch(), after=data), '--compare')['verified'])

    def test_import_same_trace_from_supported_exports(self):
        script = SKILL.parent / 'quality-sources/scripts/import_rows.py'
        at = '2026-01-03T02:00:00Z'
        common = dict(input='price', output='It costs $29', id='a')
        matrix = {
            'langfuse': [dict(common, sessionId='s', timestamp=at)],
            'posthog': [dict(timestamp=at, properties={'$ai_trace_id': 'a', '$ai_input': [
                dict(role='user', content='price')], '$ai_output_choices': [dict(message=dict(content='It costs $29'))]})],
            'sentry': [dict(trace_id='a', timestamp=at, data={'gen_ai.input.messages': '[{"role":"user","content":"price"}]',
                         'gen_ai.output.messages': '[{"role":"assistant","content":"It costs $29"}]'})],
            'braintrust': [dict(common, root_span_id='a', created=at)],
            'langsmith': [dict(id='a', start_time=at, inputs=dict(input='price'), outputs=dict(output='It costs $29'))],
            'datadog': [dict(attributes=dict(trace_id='a', start_ns=1767405600000000000, meta=dict(
                input=dict(value='price'), output=dict(value='It costs $29'))))],
            'otel': [dict(traceId='a', startTimeUnixNano='1767405600000000000', attributes=[
                dict(key='gen_ai.input.messages', value=dict(stringValue='[{"role":"user","content":"price"}]')),
                dict(key='gen_ai.output.messages', value=dict(stringValue='[{"role":"assistant","content":"It costs $29"}]'))])],
        }
        for source, rows in matrix.items():
            with self.subTest(source=source):
                result = subprocess.run([sys.executable, '-I', script, source], input=json.dumps(rows),
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.invoke(dict(batch(), rows=json.loads(result.stdout)))['issues'], {'price': 1})

    def test_langfuse_nested_tools_preserve_order_and_outcome(self):
        source = dict(id='a', input=dict(question='Refund please'), output='Refund issued',
                      timestamp='2026-01-01T00:00:00Z', observations=[
                          dict(type='TOOL', name='refund_order', output=dict(success=False),
                               startTime='2026-01-01T00:00:01Z', endTime='2026-01-01T00:00:02Z')])
        result = subprocess.run([sys.executable, '-I', SKILL.parent / 'quality-sources/scripts/import_rows.py', 'langfuse'],
                                input=json.dumps([source]), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.invoke(dict(batch(), rows=json.loads(result.stdout)))['issues'], {'refund': 1})

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.state = self.root / 'state.json'

    def invoke(self, data, *args, valid=True):
        run = subprocess.run([sys.executable, '-I', SCRIPT, *args], input=json.dumps(data),
                             text=True, capture_output=True)
        if not valid:
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn('Traceback', run.stderr)
            self.assertFalse(run.stdout)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_full_cycle(self):
        data = batch()
        preview = self.invoke(data)
        self.assertFalse(self.state.exists())
        self.assertEqual(preview['summary']['failed'], 40)
        first = self.invoke(data, '--state', self.state)
        self.assertEqual(sorted(first['issues'].values()), [10] * 4)
        self.assertEqual(self.invoke(data, '--state', self.state)['summary']['total'], 100)
        for sensitive in ['private-', 'refund_order', 'support-prod', 'It costs']:
            self.assertNotIn(sensitive, json.dumps(first['dashboard']))
        self.assertNotIn('It costs', self.state.read_text())
        diff = self.invoke(dict(before=data, after=batch(True)), '--compare')
        self.assertEqual((diff['fixed'], diff['regressed'], diff['verified']), (40, 0, True))

    def test_comparison_blocks_disappearing_evidence_regressions_and_case_changes(self):
        data = batch(True)
        data['rows'][0]['events'] = support_agent(0, False)['events'][::2]
        data['rows'][41]['events'][-1]['text'] = 'unknown'
        diff = self.invoke(dict(before=batch(), after=data), '--compare')
        self.assertFalse(diff['verified'])
        self.assertGreater(diff['regressed'], 0)
        self.assertGreater(diff['unresolved'], 0)
        data['rows'].pop()
        self.invoke(dict(before=batch(), after=data), '--compare', valid=False)

    def test_late_tool_success_cannot_justify_an_earlier_confirmation(self):
        row = support_agent(0, False)
        row['events'].append(dict(role='tool', name='refund_order', ok=True))
        data = dict(batch(), rows=[row])
        self.assertEqual(self.invoke(data)['issues'], {'refund': 1})
        row['events'].pop(1)
        self.assertEqual(self.invoke(data)['summary']['unknown'], 1)

    def test_updates_only_replace_older_versions_and_bad_input_preserves_state(self):
        old = dict(batch(), rows=[support_agent(1, False)])
        self.invoke(old, '--state', self.state)
        row = dict(support_agent(1, True), updated='2026-01-02T00:00:00Z')
        self.invoke(dict(old, rows=[row]), '--state', self.state)
        self.assertEqual(self.invoke(old, '--state', self.state)['summary']['failed'], 0)
        stored = self.state.read_bytes()
        self.invoke(dict(old, scope='other'), '--state', self.state, valid=False)
        self.invoke(dict(old, rules=RULES[:1]), '--state', self.state, valid=False)
        self.invoke(dict(old, rows=[dict(row, events=[])]), '--state', self.state, valid=False)
        self.assertEqual(self.state.read_bytes(), stored)

    def test_judge_missing_is_unknown_and_skip_is_not_a_pass(self):
        data = dict(batch(), rules=[dict(id='tone', kind='judge', rubric='Was the answer kind?')])
        data['rows'][0]['grades'] = dict(tone='skip')
        data['rows'][1]['grades'] = dict(tone='pass')
        result = self.invoke(data)['summary']
        self.assertEqual((result['unknown'], result['passed'], result['skipped']), (98, 1, 1))

    def test_read_only_database_groups_ordered_rows_and_preserves_source(self):
        path = self.root / 'app.db'
        db = sqlite3.connect(path)
        db.execute('create table quality_events(conversation_id, position, updated, role, text, tool, ok)')
        row = support_agent(0, False)
        for i, event in reversed(list(enumerate(row['events']))):
            db.execute('insert into quality_events values (?,?,?,?,?,?,?)',
                       (row['id'], i, row['updated'], event['role'], event.get('text'), event.get('name'), event.get('ok')))
        db.commit()
        db.close()
        original = path.read_bytes()
        out = self.invoke(dict(batch(), rows=[]), '--sqlite', path)
        self.assertEqual(out['issues'], {'refund': 1})
        self.assertEqual(path.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
