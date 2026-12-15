"""Synthetic trace fixtures; not proof of real agent compatibility."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/sdd-workflow/scripts/check-skill-trace.py'


def call_record(skill, key='tool1'):
    return {'type': 'assistant', 'message': {'role': 'assistant', 'content': [
        {'type': 'tool_use', 'name': 'Skill', 'id': key, 'input': {'skill': skill}}]}}


def bridge_call(skill, key='bridge1'):
    row = call_record(skill, key)
    row['message']['content'][0].update(name='mcp__opencode__skill', input={'id': skill})
    return row


def bridge_result(key='bridge1', error=False, content=None):
    row = result_record(key, error)
    row['message']['content'][0]['content'] = (
        [{'type': 'text', 'text': 'private-output'}] if content is None else content)
    return row


def result_record(key='tool1', error=False):
    return {'type': 'user', 'message': {'role': 'user', 'content': [
        {'type': 'tool_result', 'tool_use_id': key, 'is_error': error, 'content': 'private-output'}]}}


def oc_tool(skill, status='completed', **extra):
    return {'info': {'role': 'assistant'}, 'parts': [
        dict(type='tool', tool='skill', state={'status': status, 'input': {'name': skill}, 'output': 'private-output'}, **extra)]}


class SkillTrace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.trace = Path(tmp.name) / 'private-session.json'

    def check(self, agent, rows, *extra, expected=0):
        if agent == 'claude-code':
            self.trace.write_text('\n'.join(json.dumps(row) for row in rows))
        else:
            self.trace.write_text(json.dumps({'messages': rows}))
        before = self.trace.read_bytes()
        proc = subprocess.run([sys.executable, str(SCRIPT), '--agent', agent,
                               '--trace', str(self.trace), '--require', 'sdd-tasks',
                               '--from-record', '1', *extra], capture_output=True, text=True)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        self.assertEqual(self.trace.read_bytes(), before)
        self.assertNotIn('private-output', proc.stdout)
        self.assertNotIn(str(self.trace), proc.stdout)
        return json.loads(proc.stdout)

    def test_claude_matched_result_not_contract_execution(self):
        r = self.check('claude-code', [call_record('sdd-tasks'), result_record()])
        self.assertEqual(r['skills'][0]['state'], 'INVOKED')
        self.assertEqual(r['contract_execution'], 'UNVERIFIED')
        self.assertEqual(r['origin_and_release'], 'UNVERIFIED')
        self.assertEqual(len(r['trace_sha256']), 64)

    def test_read_and_text_do_not_prove_invocation(self):
        row = call_record('sdd-tasks')
        row['message']['content'][0]['name'] = 'Read'
        row['message']['content'].append({'type': 'text', 'text': 'Skill invoked'})
        r = self.check('claude-code', [row, result_record()], expected=1)
        self.assertEqual(r['skills'][0]['state'], 'UNVERIFIED')

    def test_failed_missing_and_ambiguous_result(self):
        for rows, state in (
            ([call_record('sdd-tasks'), result_record(error=True)], 'FAILED'),
            ([call_record('sdd-tasks'), result_record('other')], 'UNVERIFIED'),
            ([call_record('sdd-tasks'), result_record(), result_record(error=True)], 'UNVERIFIED'),
        ):
            with self.subTest(state=state):
                r = self.check('claude-code', rows, expected=1)
                self.assertEqual(r['skills'][0]['state'], state)

    def test_scope_excludes_older_or_later_calls(self):
        rows = [call_record('sdd-tasks'), result_record(), call_record('sdd-spec', 'tool2')]
        self.check('claude-code', rows, '--from-record', '3', expected=1)
        self.check('claude-code', rows, '--through-record', '1', expected=1)

    def test_opencode_tool_result_and_exact_name(self):
        r = self.check('opencode', [oc_tool('sdd-tasks')])
        self.assertEqual(r['skills'][0]['state'], 'INVOKED')
        self.check('opencode', [oc_tool('other:sdd-tasks')], expected=1)

    def test_native_load_is_distinct_from_tool_success(self):
        r = self.check('opencode', [{'type': 'skill', 'id': 'm1', 'name': 'sdd-tasks',
                                     'text': 'private-output'}], expected=1)
        self.assertEqual(r['skills'][0]['state'], 'LOAD_OBSERVED')

    def test_opencode_error_and_nonexecuted(self):
        for row, expected_state in ((oc_tool('sdd-tasks', 'error'), 'FAILED'),
                                    (oc_tool('sdd-tasks', executed=False), 'UNVERIFIED')):
            r = self.check('opencode', [row], expected=1)
            self.assertEqual(r['skills'][0]['state'], expected_state)

    def test_hybrid_four_invocations_with_native_envelope(self):
        # Synthetic shape based on the reported R2 harness, not the original export.
        names = ['sdd-workflow', 'sdd-implement', 'tdd', 'code-review']
        rows = []
        for i, name in enumerate(names):
            rows.extend([bridge_call(name, f'bridge{i}'), bridge_result(f'bridge{i}')])
        r = self.check('claude-code', rows, '--require', 'sdd-workflow',
                       '--require', 'sdd-implement', '--require', 'tdd',
                       '--require', 'code-review', expected=1)
        # The fixture helper also requires sdd-tasks, which was not invoked here.
        states = {item['skill']: item['state'] for item in r['skills']}
        self.assertEqual(states, dict.fromkeys(names, 'INVOKED') | {'sdd-tasks': 'UNVERIFIED'})
        for item in r['skills']:
            if item['skill'] in names:
                event, = item['events']
                self.assertEqual(event['tool'], 'mcp__opencode__skill')
                self.assertEqual(event['result_record'], event['record'] + 1)
        rows.extend([call_record('sdd-tasks'), result_record()])
        complete = self.check('claude-code', rows, '--require', 'sdd-workflow',
                              '--require', 'sdd-implement', '--require', 'tdd',
                              '--require', 'code-review')
        self.assertTrue(complete['all_invocations_observed'])
        self.assertEqual(complete['format'], 'assistant-user-jsonl')
        self.assertEqual(complete['contract_execution'], 'UNVERIFIED')
        self.assertEqual(complete['origin_and_release'], 'UNVERIFIED')

    def test_bridge_exact_tool_and_id_not_name_or_suffix(self):
        for tool, inputs in (
            ('mcp__other__skill', {'id': 'sdd-tasks'}),
            ('mcp__opencode__skills', {'id': 'sdd-tasks'}),
            ('mcp__opencode__skill', {'skill': 'sdd-tasks'}),
            ('mcp__opencode__skill', {'name': 'sdd-tasks'}),
            ('mcp__opencode__skill', {'id': 'other:sdd-tasks'}),
            ('Skill', {'id': 'sdd-tasks'}),
        ):
            with self.subTest(tool=tool, inputs=inputs):
                row = bridge_call('sdd-tasks')
                row['message']['content'][0].update(name=tool, input=inputs)
                r = self.check('claude-code', [row, bridge_result()], expected=1)
                self.assertEqual(r['skills'][0]['events'], [])

    def test_bridge_failed_or_missing_or_empty_result(self):
        call = bridge_call('sdd-tasks')
        for returns, state in (
            ([bridge_result(error=True)], 'FAILED'),
            ([], 'UNVERIFIED'),
            ([bridge_result('wrong-id')], 'UNVERIFIED'),
            ([bridge_result(content='   ')], 'UNVERIFIED'),
            ([bridge_result(content=[{'type': 'text', 'text': ''}])], 'UNVERIFIED'),
            ([bridge_result(content={'status': 'success'})], 'UNVERIFIED'),
            ([bridge_result(), bridge_result(error=True)], 'UNVERIFIED'),
        ):
            with self.subTest(state=state, returns=returns):
                r = self.check('claude-code', [call] + returns, expected=1)
                self.assertEqual(r['skills'][0]['state'], state)

    def test_duplicate_call_id_other_tool_or_skill_is_ambiguous(self):
        for other in (call_record('other', 'bridge1'), bridge_call('other')):
            with self.subTest(other=other):
                r = self.check('claude-code', [bridge_call('sdd-tasks'), other,
                                               bridge_result()], expected=1)
                self.assertEqual(r['skills'][0]['state'], 'UNVERIFIED')
        other = call_record('other', 'bridge1')
        other['message']['content'][0]['name'] = 'Read'
        r = self.check('claude-code', [other, bridge_call('sdd-tasks'),
                                       bridge_result()], expected=1)
        self.assertEqual(r['skills'][0]['state'], 'UNVERIFIED')

    def test_bridge_scope_order_and_explicit_session_conflict(self):
        rows = [bridge_call('sdd-tasks'), bridge_result()]
        self.check('claude-code', rows, '--through-record', '1', expected=1)
        self.check('claude-code', rows, '--from-record', '2', expected=1)
        self.check('claude-code', list(reversed(rows)), expected=1)
        rows[0]['sessionId'] = 'private-session-one'
        rows[1]['sessionId'] = 'private-session-two'
        r = self.check('claude-code', rows, expected=1)
        self.assertEqual(r['skills'][0]['state'], 'UNVERIFIED')
        self.assertNotIn('private-session-', json.dumps(r))
        rows[1]['sessionId'] = 'private-session-one'
        self.assertEqual(self.check('claude-code', rows)['skills'][0]['state'], 'INVOKED')

    def test_bridge_string_result_and_no_prose_or_role_spoofing(self):
        row = bridge_call('sdd-tasks')
        self.check('claude-code', [row, bridge_result(content='private-output')])
        text = {'type': 'assistant', 'message': {'role': 'assistant', 'content': [
            {'type': 'text', 'text': 'mcp__opencode__skill sdd-tasks invoked'}]}}
        self.check('claude-code', [text, bridge_result()], expected=1)
        row['message']['role'] = 'user'
        self.check('claude-code', [row, bridge_result()], expected=1)

    def test_invalid_format_or_range(self):
        self.check('opencode', [{'unknown': True}], expected=2)
        self.check('claude-code', [call_record('sdd-tasks')], '--through-record', '4', expected=2)


if __name__ == '__main__':
    unittest.main()
