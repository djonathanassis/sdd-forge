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

    def test_invalid_format_or_range(self):
        self.check('opencode', [{'unknown': True}], expected=2)
        self.check('claude-code', [call_record('sdd-tasks')], '--through-record', '4', expected=2)


if __name__ == '__main__':
    unittest.main()
