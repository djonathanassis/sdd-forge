"""Reviewer-supplied verdicts: no silent pass for a recorded blocked round."""
import json
import unittest
import test_review_reports_0720 as legacy
from test_inventory_baseline_0721 import open_earlier


class ReviewVerdicts(unittest.TestCase):
    call = legacy.ReviewReports.call
    review = legacy.ReviewReports.review
    archived = legacy.ReviewReports.archived
    finish = legacy.ReviewReports.finish
    # Do not inherit legacy test cases; set up the same fixture in the new mode.
    def setUp(self):
        legacy.ReviewReports.setUp(self)
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--review-verdicts', '--criterion', 'CA1:manual', '--ref', 'plan')
        self.call('manual', '--ca', 'CA1', '--ref', 'fixture')
        self.call('read', '--name', 'revisao', '--ref', 'read')
        self.call('review-start', '--ref', 'start')
        self.a.write_text('Standards report\nSDD-REVIEW: PASS\n')
        self.b.write_text('Spec report\nSDD-REVIEW: BLOCKED\n')

    def result(self, expected=0):
        return self.call('review-result', '--standards', 'r1', '--spec', 'r2',
                         '--standards-file', str(self.a), '--spec-file', str(self.b),
                         '--ref', 'original returns', expected=expected)

    def test_blocked_round_preserved_and_prevents_close(self):
        self.result(expected=1)
        self.assertEqual(len(self.archived()), 2)
        self.call('read', '--name', 'verificacao', '--ref', 'read', expected=2)
        self.call('handoff', '--ref', 'premature', expected=2)
        self.call('close', 'ATENDIDO', 'premature', expected=1)
        report = json.loads(self.call('report', expected=1))
        self.assertEqual(report['review']['rounds'][0]['verdicts']['Spec'], 'BLOCKED')
        self.assertIsNone(report['review']['reviewed_target'])
        self.b.write_text('Spec final report\nSDD-REVIEW: PASS\n')
        self.result(expected=2)  # cannot approve without a fresh review-start
        self.call('review-start', '--ref', 'new review')
        self.result()
        self.finish()
        report = json.loads(self.call('report', '--historical'))
        self.assertEqual([r['verdicts']['Spec'] for r in report['review']['rounds']],
                         ['BLOCKED', 'PASS'])

    def test_standards_blocker_also_blocks(self):
        self.a.write_text('Standards report\nSDD-REVIEW: BLOCKED\n')
        self.b.write_text('Spec report\nSDD-REVIEW: PASS\n')
        self.result(expected=1)
        self.call('check', expected=1)

    def test_missing_conflicting_or_nonterminal_verdict(self):
        before = self.journal.read_bytes()
        for body in ('Spec report', 'SDD-REVIEW: PASS\nSDD-REVIEW: BLOCKED',
                     'SDD-REVIEW: PASS\nadditional prose'):
            self.b.write_text(body)
            self.result(expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertFalse(self.archived())

    def test_legacy_bypass_refused(self):
        self.review(expected=2)
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b), expected=2)
        self.call('event', data={'kind': 'review', 'axes': ['Standards', 'Spec'],
                  'reports': {'Standards': 'r1', 'Spec': 'r2'}, 'blocking': False,
                  'ref': 'fake'}, expected=2)

    def test_identical_reports_and_changed_target_refused(self):
        self.b.write_bytes(self.a.read_bytes())
        self.result(expected=2)
        self.b.write_text('Spec report\nSDD-REVIEW: PASS\n')
        (self.root / 'changed.txt').write_text('delta')
        self.result(expected=2)
        self.assertFalse(self.archived())

    def test_replay_rejects_falsified_verdict(self):
        self.result(expected=1)
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        rows[-1]['event']['verdicts']['Spec'] = 'PASS'
        self.journal.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.call('check', expected=2)
