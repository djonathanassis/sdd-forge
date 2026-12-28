"""Compact triage reuses replay; it is not a new authorization mechanism."""
import json
import sys
import unittest
import test_report_0720 as fixture


class ResumeReport(unittest.TestCase):
    setUp = fixture.Report.setUp
    call = fixture.Report.call
    mark = fixture.Report.mark
    run_test = fixture.Report.run_test
    report = fixture.Report.report
    slice = fixture.Report.slice
    finish = fixture.Report.finish

    def test_initial_and_duration_samples(self):
        r = self.report('--resume', expected=1)
        self.assertEqual(r['scope'], 'resume')
        self.assertEqual(r['criteria_without_recorded_evidence'], ['CA1', 'CA2'])
        self.assertIn('MISSING_CRITERIA_EVIDENCE', r['pending_checks'])
        self.assertIsNone(r['target']['changed'])
        self.assertIsNone(r['commands']['captured_duration_ms'])
        self.mark('tdd')
        self.slice('first')
        r = self.report('--resume', expected=1)
        self.assertEqual(r['criteria_without_recorded_evidence'], ['CA2'])
        self.assertEqual(r['commands']['duration_samples'], 2)
        self.assertGreaterEqual(r['commands']['captured_duration_ms'], 0)

    def test_open_review_and_changed_target(self):
        self.mark('tdd')
        self.slice('first')
        self.mark('manual', '--ca', 'CA2')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        r = self.report('--resume', expected=1)
        self.assertIn('OPEN_REVIEW', r['pending_checks'])
        self.assertEqual(r['read_references'], ['revisao'])
        self.assertFalse(r['target']['changed'])
        (self.root / 'app.txt').write_text('delta')
        r = self.report('--resume', expected=1)
        self.assertTrue(r['target']['changed'])
        self.assertIn('TARGET_CHANGED', r['pending_checks'])

    def test_pending_receipt_and_failed_command(self):
        self.mark('tdd')
        self.mark('test-write', '--ca', 'CA1')
        self.call('red', '--ca', 'CA1', '--ref', 'private-red', '--',
                  sys.executable, '-c', 'pass', expected=2)
        self.call('run', '--', sys.executable, '-c', 'pass')
        r = self.report('--resume', expected=1)
        self.assertEqual(r['failed_steps'], [{'kind': 'red', 'criteria': ['CA1']}])
        self.assertEqual(r['commands']['unassociated_seqs'], [2])
        self.assertIn('FAILED_COMMANDS', r['pending_checks'])
        self.assertIn('UNASSOCIATED_RECEIPTS', r['pending_checks'])

    def test_interrupted_command_is_not_recreated(self):
        with self.journal.open('a') as stream:
            stream.write(json.dumps({'type': 'start', 'seq': 1, 'argv': ['private-command'],
                                     'cwd': str(self.root)}) + '\n')
        r = self.report('--resume', expected=1)
        self.assertEqual(r['commands']['active_seq'], 1)
        self.assertIn('INTERRUPTED_COMMAND', r['pending_checks'])

    def test_handoff_close_and_drift(self):
        self.finish()
        r = self.report('--resume')
        self.assertEqual(r['g4'], self.report()['g4'])
        self.assertEqual(r['pending_checks'], ['REGULARIZATION_PENDING', 'WORKFLOW_CLOSE_PENDING'])
        self.call('close', 'ATENDIDO', 'private-close')
        r = self.report('--resume')
        self.assertEqual(r['pending_checks'], ['CONFIRM_DELIVERY_SCOPE'])
        self.assertFalse(r['target']['changed'])
        (self.root / 'app.txt').write_text('delta')
        r = self.report('--resume', expected=1)
        self.assertTrue(r['target']['changed'])
        self.assertEqual(r['pending_checks'], ['TARGET_CHANGED'])

    def test_tampered_log_and_manual_close(self):
        self.mark('tdd')
        self.slice('first')
        self.call('close-manual', '--authorization', 'private-auth', '--ref', 'private-proof')
        r = self.report('--resume', expected=1)
        self.assertEqual(r['pending_checks'], ['MANUAL_DECISION'])
        (self.state / 'command-0001.log').write_text('tampered')
        self.assertEqual(self.report('--resume', expected=2)['g4'], 'INVALIDO')


if __name__ == '__main__':
    unittest.main()
