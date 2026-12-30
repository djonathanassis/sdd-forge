"""Review-chain regressions: receipts and observed content, not reviewer authenticity."""
import json
import sys
import unittest
import test_review_reports_0720 as fixture
from test_inventory_baseline_0721 import open_earlier


class ReviewChain(unittest.TestCase):
    call = fixture.ReviewReports.call
    finish = fixture.ReviewReports.finish
    archived = fixture.ReviewReports.archived

    def setUp(self):
        fixture.ReviewReports.setUp(self)
        self.journal.unlink()
        (self.root / 'app.txt').write_text('initial')
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts',
                  '--criterion', 'CA1:regression', '--ref', 'plan')
        self.call('tdd', '--ref', 'fixture')
        self.regression()
        self.call('read', '--name', 'revisao', '--ref', 'read')
        self.start()
        self.a.write_text('Standards report\nSDD-REVIEW: BLOCKED\n')
        self.b.write_text('Spec report\nSDD-REVIEW: PASS\n')
        self.result(expected=1)

    def regression(self, script='pass', expected=0):
        return self.call('regression', '--ca', 'CA1', '--ref', 'regression',
                         '--', sys.executable, '-c', script, expected=expected)

    def change(self, name='app.txt'):
        self.call('change', '--ca', 'CA1', '--material', 'yes', '--environment', 'no',
                  '--path', name, '--ref', 'observed correction')

    def start(self, expected=0):
        return self.call('review-start', '--ref', 'round', expected=expected)

    def result(self, expected=0):
        return self.call('review-result', '--standards', 'standards', '--spec', 'spec',
                         '--standards-file', str(self.a), '--spec-file', str(self.b),
                         '--ref', 'original reports', expected=expected)

    def test_changed_target_without_delta_rejected(self):
        (self.root / 'app.txt').write_text('unrecorded')
        before = self.journal.read_bytes()
        self.assertIn('alterações não registradas', self.start(expected=2))
        self.assertEqual(before, self.journal.read_bytes())

    def test_delta_without_regression_rejected(self):
        (self.root / 'app.txt').write_text('fixed')
        self.change()
        self.assertIn('exige regressão', self.start(expected=2))

    def test_unreported_extra_file_rejected_even_with_regression(self):
        (self.root / 'app.txt').write_text('fixed')
        (self.root / 'extra.txt').write_text('unreported')
        self.change()
        self.regression()
        self.assertIn('alterações não registradas', self.start(expected=2))

    def test_mutating_regression_does_not_supply_evidence(self):
        (self.root / 'app.txt').write_text('fixed')
        self.change()
        out = self.regression("from pathlib import Path; Path('app.txt').write_text('changed')", expected=2)
        self.assertIn('alvo estável', out)
        self.start(expected=2)

    def test_corrected_round_and_historical_report(self):
        (self.root / 'app.txt').write_text('fixed')
        self.change()
        self.regression()
        self.start()
        self.a.write_text('Standards final report\nSDD-REVIEW: PASS\n')
        self.result()
        self.finish()
        report = json.loads(self.call('report', '--historical'))
        self.assertEqual([r['verdicts']['Standards'] for r in report['review']['rounds']],
                         ['BLOCKED', 'PASS'])
        self.assertEqual(report['criteria'][0]['target'], report['review']['reviewed_target'])
        self.assertEqual(report['review']['causal_chain'], 'observed-delta-and-target')

    def test_resume_keeps_anchor_after_blocked_review(self):
        report = json.loads(self.call('report', '--resume', expected=1))
        self.assertFalse(report['target']['changed'])
        self.assertIsNotNone(report['target']['anchor'])
        (self.root / 'app.txt').write_text('unrecorded change')
        report = json.loads(self.call('report', '--resume', expected=1))
        self.assertTrue(report['target']['changed'])
        self.assertIn('TARGET_CHANGED', report['pending_checks'])

    def test_retry_same_target_needs_no_fictitious_delta(self):
        self.start()
        self.a.write_text('Standards final report\nSDD-REVIEW: PASS\n')
        self.result()
        self.finish()
        self.call('check', '--historical')


if __name__ == '__main__':
    unittest.main()
