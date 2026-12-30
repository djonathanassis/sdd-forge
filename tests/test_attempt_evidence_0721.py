"""Link typed retries and surface private diagnostics; synthetic CLI evidence."""
import json
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import open_earlier
import test_criterion_evidence_0721 as criterion_fixture


class AttemptEvidence(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark
    review = criterion_fixture.CriterionEvidence.review

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        self.init('CA4:environment')

    def init(self, criterion, linked=True):
        flags = ['--attempt-evidence'] if linked else []
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts', '--red-evidence',
                     '--criterion-evidence', *flags, '--criterion', criterion, '--ref', 'plan')

    def cmd(self, kind, ref, script='pass', *extra, expected=0):
        return self.call(kind, '--ref', ref, *extra, '--', sys.executable, '-c',
                         script, expected=expected)

    def report(self, *args, expected=1):
        return json.loads(self.call('report', *args, expected=expected))

    def final_ready(self):
        self.cmd('environment-check', 'runtime', 'pass', '--ca', 'CA4')
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.cmd('verify', 'final suite')

    def acknowledge(self):
        sha = self.report()['rejections']['snapshot']['sha256']
        self.mark('handoff', '--ack-rejections', sha)

    def test_marker_change_requires_reason_before_rerun(self):
        self.journal.unlink()
        self.init('CA1:new')
        self.mark('tdd')
        script = "print('observed fixture failure'); raise SystemExit(1)"
        options = ('--ca', 'CA1', '--failure-kind', 'functional', '--expect-failure')
        self.cmd('red', 'fixture red', script, *options, 'expected fixture failure', expected=2)
        before = self.journal.read_bytes()
        out = self.cmd('red', 'fixture red', script, *options, 'observed fixture failure', expected=2)
        self.assertIn('--changed-reason', out)
        self.assertEqual(before, self.journal.read_bytes())
        self.cmd('red', 'fixture red', script, *options, 'observed fixture failure',
                 '--changed-reason', 'fixture marker format corrected', expected=1)
        r = self.report('--resume')
        self.assertEqual(r['attempts']['discarded'], [
            {'receipt': 1, 'kind': 'red', 'criteria': ['CA1'], 'exit': 1}])
        self.assertEqual(r['attempts']['retries'], [
            {'previous_receipt': 1, 'receipt': 2, 'changed': ['marker'], 'reason_recorded': True}])
        self.assertIn('REJECTIONS_TO_REVIEW', r['pending_checks'])
        self.assertEqual([entry['receipt'] for entry in r['rejections']['entries']], [1, None])
        self.assertNotIn('observed fixture failure', json.dumps(r))
        self.assertNotIn('fixture marker format corrected', json.dumps(r))
        self.assertEqual(r['failed_steps'], [])

    def test_nonzero_breakdown_distinguishes_rejected_red_and_raw_exit(self):
        self.journal.unlink()
        self.init('CA1:new')
        self.mark('tdd')
        options = ('--ca', 'CA1', '--failure-kind', 'functional')
        script = "print('observed fixture failure'); raise SystemExit(1)"
        self.cmd('red', 'fixture red', script, *options, '--expect-failure',
                 'absent fixture marker', expected=2)
        self.cmd('red', 'fixture red', script, *options, '--expect-failure',
                 'observed fixture failure', '--changed-reason', 'observed log corrected marker', expected=1)
        r = self.report()['commands']
        self.assertEqual(r['nonzero_exits'], 2)
        self.assertEqual(r['nonzero_breakdown'], {
            'recorded_red': {'count': 1, 'receipts': [2]},
            'discarded': {'count': 1, 'receipts': [1]},
            'other': {'count': 0, 'receipts': []}})
        self.assertEqual([row['exit'] for row in r['receipts']], [1, 1])
        self.assertEqual([row['disposition'] for row in r['receipts']], ['discarded', 'associated'])
        self.assertEqual(self.report('--resume')['commands']['nonzero_breakdown'], r['nonzero_breakdown'])
        self.assertNotIn('observed fixture failure', json.dumps(r))

    def test_environment_receipt_history_and_latest_evidence(self):
        self.cmd('environment-check', 'runtime', 'pass', '--ca', 'CA4')
        self.final_ready()
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'fixture')
        r = self.report(expected=0)
        self.assertEqual(r['criteria'][0]['receipts'], [2])
        self.assertEqual([row['receipt'] for row in r['commands']['receipts']
                          if row['kind'] == 'environment-check' and row['criteria'] == ['CA4']], [1, 2])
        self.assertEqual(self.report('--historical', expected=0)['commands'], r['commands'])

    def test_argv_change_and_identical_retry(self):
        self.cmd('preflight', 'validation', 'raise SystemExit(1)', expected=1)
        self.cmd('preflight', 'validation', 'raise SystemExit(1)', expected=1)
        before = self.journal.read_bytes()
        self.cmd('preflight', 'validation', 'pass', expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.cmd('preflight', 'validation', 'pass', '--changed-reason', 'fixture flags corrected')
        r = self.report()
        self.assertEqual(r['attempts']['retries'], [
            {'previous_receipt': 1, 'receipt': 2, 'changed': [], 'reason_recorded': False},
            {'previous_receipt': 2, 'receipt': 3, 'changed': ['argv'], 'reason_recorded': True}])
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        retry = next(row for row in rows if row['type'] == 'start' and row['seq'] == 3)
        self.assertEqual(retry.pop('changed_reason'), 'fixture flags corrected')
        self.journal.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.assertIn('--changed-reason', self.call('check', expected=2))

    def test_ack_required_and_changed_diagnostics_before_close(self):
        self.cmd('preflight', 'validation', 'raise SystemExit(1)', expected=1)
        self.cmd('preflight', 'validation', 'pass', '--changed-reason', 'fixture corrected')
        self.final_ready()
        before = self.journal.read_bytes()
        self.mark('handoff', expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.acknowledge()
        self.call('check')
        self.cmd('preflight', 'late invalid command', expected=2)
        self.assertIn('diagnóstico de rejeições mudou', self.call('check', expected=1))
        self.call('close', 'ATENDIDO', 'fixture', expected=1)
        self.call('reopen', 'review new diagnostics')
        self.acknowledge()
        self.call('close', 'ATENDIDO', 'fixture')
        self.assertTrue(self.report(expected=0)['rejections']['matches_ack'])
        self.cmd('preflight', 'after close', expected=2)
        historical = self.report('--historical', expected=0)
        self.assertFalse(historical['rejections']['matches_ack'])
        self.call('check', '--historical')

    def test_no_rejection_requires_no_extra_ack(self):
        self.final_ready()
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'fixture')
        r = self.report(expected=0)
        self.assertEqual(r['rejections']['snapshot']['count'], 0)
        self.assertTrue(r['rejections']['matches_ack'])

    def test_legacy_retry_and_diagnostic_are_not_retroactive(self):
        self.journal.unlink()
        self.init('CA4:environment', linked=False)
        self.cmd('preflight', 'validation', 'raise SystemExit(1)', expected=1)
        self.cmd('preflight', 'validation', 'pass')
        self.final_ready()
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'fixture')
        r = self.report(expected=0)
        self.assertEqual(r['attempts']['mode'], 'historical-order')
        self.assertEqual(r['rejections']['snapshot']['count'], 1)
        self.assertIsNone(r['rejections']['acknowledged'])

    def test_invalid_diagnostic_is_visible_without_rewriting(self):
        self.final_ready()
        sidecar = self.journal.parent / 'rejections.jsonl'
        sidecar.write_bytes(b'not a JSON record\n')
        sidecar.chmod(0o600)
        before = sidecar.read_bytes()
        r = self.report('--resume')
        self.assertEqual(r['rejections']['status'], 'unavailable')
        self.assertIn('REJECTIONS_TO_REVIEW', r['pending_checks'])
        self.assertEqual(sidecar.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
