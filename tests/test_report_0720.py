"""Read-only report uses existing replay and check, not a new approval mechanism."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

# Direct imports of distributed scripts must not pollute the install source.
sys.dont_write_bytecode = True
import tempfile
import unittest
from unittest.mock import patch
from test_inventory_baseline_0721 import open_earlier, regularize_earlier

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/sdd-implement/scripts/check-execution.py'
SPEC = importlib.util.spec_from_file_location('execution_report', SCRIPT)
EXEC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXEC)


class Report(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.journal = self.state / 'journal.jsonl'
        self.root = self.state / 'project'
        self.root.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        open_earlier(self.root, self.journal, '--criterion', 'CA1:new', '--criterion', 'CA2:manual', '--ref', 'private-plan')

    def call(self, action, *args, expected=0):
        regularize_earlier(self.root, self.journal, action, args)
        output = io.StringIO()
        with patch.object(sys, 'argv', [str(SCRIPT), action, str(self.journal), *args]), contextlib.redirect_stdout(output):
            code = EXEC.journal_main()
        self.assertEqual(code, expected, output.getvalue())
        return output.getvalue()

    def mark(self, action, *args):
        self.call(action, '--ref', 'private-reference', *args)

    def run_test(self, kind, ref, code, *args):
        self.call(kind, '--ref', ref, *args, '--', sys.executable, '-c',
                  f"print('private-log'); raise SystemExit({code})", expected=code)

    def report(self, *args, expected=0):
        before = {p.name: p.read_bytes() for p in self.state.iterdir() if p.is_file()}
        output = self.call('report', *args, expected=expected)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.state.iterdir() if p.is_file()})
        self.assertNotIn('private-', output)
        return json.loads(output)

    def slice(self, suffix):
        self.mark('test-write', '--ca', 'CA1')
        self.run_test('red', f'red-{suffix}', 1, '--ca', 'CA1')
        (self.root / 'app.txt').write_text(suffix)
        self.mark('change', '--ca', 'CA1', '--material', 'yes', '--environment', 'no')
        self.run_test('green', f'green-{suffix}', 0, '--ca', 'CA1')

    def finish(self):
        self.mark('tdd')
        self.slice('first')
        self.slice('second')
        self.mark('manual', '--ca', 'CA2')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        self.call('review-pass', '--standards', 'private-standards', '--spec', 'private-spec', '--ref', 'private-reviewed')
        self.mark('read', '--name', 'verificacao')
        self.run_test('verify', 'private-suite', 0)
        self.mark('handoff')

    def test_open_and_blocked(self):
        r = self.report(expected=1)
        self.assertEqual(r['g4'], 'PENDENTE')
        self.assertEqual(r['commands']['started'], 0)
        self.assertTrue(all(c['evidence'] is None for c in r['criteria']))
        self.call('close', 'BLOQUEADO', 'private-reason', expected=1)
        r = self.report(expected=1)
        self.assertEqual(r['last_decision'], 'BLOQUEADO')
        self.assertFalse(r['closed'])

    def test_slices_handoff_close_and_drift(self):
        self.finish()
        r = self.report()
        self.assertEqual(r['g4'], 'CONSISTENTE_SEM_CLOSE')
        self.assertEqual(r['criteria'][0]['green_events'], 2)
        self.assertEqual(r['criteria'][0]['evidence'], 'green')
        self.assertEqual(r['criteria'][0]['receipts'], [4])
        self.assertEqual(r['criteria'][1]['evidence'], 'manual')
        self.assertEqual({key: r['commands'][key] for key in
                          ('started', 'completed', 'interrupted', 'unassociated', 'nonzero_exits')},
                         {'started': 5, 'completed': 5, 'interrupted': False,
                          'unassociated': 0, 'nonzero_exits': 2})
        self.assertEqual(r['commands']['nonzero_breakdown']['recorded_red'],
                         {'count': 2, 'receipts': [1, 3]})
        self.assertEqual(r['commands']['receipts'][0],
                         {'receipt': 1, 'exit': 1, 'kind': 'red',
                          'criteria': ['CA1'], 'disposition': 'associated'})
        self.assertFalse(r['review']['full_reports'])
        self.assertFalse(r['review']['report_files_present'])
        self.report('--historical', expected=1)
        self.call('close', 'ATENDIDO', 'private-close')
        self.assertEqual(self.report()['g4'], 'ATENDIDO_REGISTRADO')
        (self.root / 'app.txt').write_text('changed')
        self.assertEqual(self.report(expected=1)['g4'], 'PENDENTE')
        historical = self.report('--historical')
        self.assertEqual(historical['g4'], 'ATENDIDO_HISTORICO')
        self.assertEqual(historical['commands'], r['commands'])
        os.chdir(self.state)
        shutil.rmtree(self.root)
        self.assertEqual(self.report('--historical')['scope'], 'historical')
        self.assertEqual(self.report(expected=2)['g4'], 'INVALIDO')

    def test_nonzero_unassociated_and_legacy_discard(self):
        self.call('run', '--', sys.executable, '-c', 'raise SystemExit(5)', expected=5)
        r = self.report(expected=1)
        self.assertEqual(r['commands']['nonzero_breakdown']['other'], {'count': 1, 'receipts': [1]})
        self.assertEqual(r['commands']['receipts'][0]['disposition'], 'unassociated')
        self.call('discard', 'private-reason')
        r = self.report(expected=1)
        self.assertEqual(r['commands']['nonzero_breakdown']['discarded'], {'count': 1, 'receipts': [1]})
        self.assertEqual(r['commands']['nonzero_breakdown']['other']['count'], 0)
        self.call('run', '--', sys.executable, '-c', 'pass')
        self.call('discard', 'private-zero-discard')
        r = self.report(expected=1)
        self.assertEqual(r['commands']['nonzero_exits'], 1)
        self.assertEqual(r['commands']['receipts'][1]['exit'], 0)
        self.assertEqual(r['commands']['receipts'][1]['disposition'], 'discarded')

    def test_manual_close_not_automatic(self):
        self.call('close-manual', '--authorization', 'private-auth', '--ref', 'private-proof')
        self.assertEqual(self.report(expected=1)['g4'], 'MANUAL_REGISTRADO')
        self.report('--historical', expected=1)

    def test_stale_evidence_and_tampered_log(self):
        self.mark('tdd')
        self.slice('first')
        self.mark('test-write', '--ca', 'CA1')
        r = self.report(expected=1)
        self.assertIsNone(r['criteria'][0]['evidence'])
        self.assertEqual(r['criteria'][0]['green_events'], 1)
        (self.state / 'command-0001.log').write_text('tampered')
        self.assertEqual(self.report(expected=2)['g4'], 'INVALIDO')


if __name__ == '__main__':
    unittest.main()
