"""Interrupted reviews are private diagnostic evidence, never a completed round."""
import json
import unittest
import test_review_reports_0720 as fixture
from test_inventory_baseline_0721 import open_earlier


class ReviewInterrupted(unittest.TestCase):
    call = fixture.ReviewReports.call
    finish = fixture.ReviewReports.finish
    archived = fixture.ReviewReports.archived

    def setUp(self):
        fixture.ReviewReports.setUp(self)
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts',
                  '--criterion', 'CA1:manual', '--ref', 'plan')
        self.call('manual', '--ca', 'CA1', '--ref', 'fixture')
        self.call('read', '--name', 'revisao', '--ref', 'read')
        self.call('review-start', '--ref', 'start')
        self.a.write_text('Standards full\nSDD-REVIEW: PASS\n')
        self.b.write_text('Spec partial without verdict\n')

    def interrupt(self, *args, expected=1, reason='provider-limit'):
        return self.call('review-interrupted', '--reason', reason,
                         '--ref', 'private-provider-detail', *args, expected=expected)

    def result(self, expected=0):
        return self.call('review-result', '--standards', 'r1', '--spec', 'r2',
                         '--standards-file', str(self.a), '--spec-file', str(self.b),
                         '--ref', 'original returns', expected=expected)

    def report(self, *args, expected=1):
        before = self.journal.read_bytes()
        raw = self.call('report', *args, expected=expected)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertNotIn('private-provider-detail', raw)
        return json.loads(raw)

    def test_partial_pass_is_not_approval(self):
        self.interrupt('--standards-file', str(self.a))
        r = self.report()
        self.assertEqual(r['g4'], 'PENDENTE')
        self.assertEqual(r['review']['rounds'], [])
        self.assertIsNone(r['review']['reviewed_target'])
        i = r['review']['interruptions'][0]
        self.assertEqual(i['archived_axes'], ['Standards'])
        self.assertEqual(i['missing_axes'], ['Spec'])
        self.assertEqual(i['target'], i['observed_target'])
        self.assertEqual(len(self.archived()), 1)
        self.call('read', '--name', 'verificacao', '--ref', 'premature', expected=2)
        self.call('handoff', '--ref', 'premature', expected=2)
        self.call('close', 'ATENDIDO', 'premature', expected=1)

    def test_retry_requires_fresh_round_and_both_verdicts(self):
        self.interrupt('--standards-file', str(self.a), '--spec-file', str(self.b))
        self.b.write_text('Spec final\nSDD-REVIEW: PASS\n')
        self.result(expected=2)
        self.call('review-start', '--ref', 'fresh')
        self.a.write_text('Standards fresh\nSDD-REVIEW: PASS\n')
        self.result()
        self.finish()
        r = self.report('--historical', expected=0)
        self.assertEqual(r['g4'], 'ATENDIDO_HISTORICO')
        self.assertEqual(len(r['review']['interruptions']), 1)
        self.assertEqual(len(r['review']['rounds']), 1)
        self.assertEqual(len(self.archived()), 4)

    def test_zero_returns_and_duplicate_interruption(self):
        self.interrupt(reason='unsupported-mode')
        r = self.report()
        self.assertEqual(r['review']['interruptions'][0]['missing_axes'], ['Spec', 'Standards'])
        self.assertFalse(self.archived())
        before = self.journal.read_bytes()
        self.interrupt(expected=2)
        self.assertEqual(before, self.journal.read_bytes())

    def test_changed_target_is_preserved_but_not_approved(self):
        (self.root / 'changed.txt').write_text('unexpected delta')
        self.interrupt('--standards-file', str(self.a))
        i = self.report()['review']['interruptions'][0]
        self.assertNotEqual(i['target'], i['observed_target'])
        self.call('review-start', '--ref', 'unrecorded delta', expected=2)

    def test_tampered_partial_archive_rejected(self):
        self.interrupt('--standards-file', str(self.a))
        self.archived()[0].write_text('tampered')
        self.call('check', expected=2)

    def test_invalid_source_does_not_close_round(self):
        before = self.journal.read_bytes()
        self.interrupt('--standards-file', str(self.state / 'missing'), expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertIsNotNone(self.report()['review']['open_target'])
        self.assertFalse(self.archived())

    def test_open_round_cannot_be_replaced_silently(self):
        before = self.journal.read_bytes()
        out = self.call('review-start', '--ref', 'retry without interruption', expected=2)
        self.assertIn('registre review-interrupted', out)
        self.assertEqual(before, self.journal.read_bytes())
        self.interrupt('--standards-file', str(self.a))
        self.call('review-start', '--ref', 'recorded retry')

    def test_correction_requires_recorded_interruption(self):
        (self.root / 'changed.txt').write_text('correction')
        before = self.journal.read_bytes()
        args = ('--ca', 'CA1', '--material', 'yes', '--environment', 'no',
                '--path', 'changed.txt', '--ref', 'correction')
        out = self.call('change', *args, expected=2)
        self.assertIn('registre review-interrupted', out)
        self.assertEqual(before, self.journal.read_bytes())
        self.interrupt('--standards-file', str(self.a))
        self.call('change', *args)
        self.call('manual', '--ca', 'CA1', '--ref', 'new evidence')
        self.call('review-start', '--ref', 'corrected target')

    def test_resume_retains_anchor_after_interruption(self):
        self.interrupt('--standards-file', str(self.a))
        r = self.report('--resume')
        self.assertFalse(r['target']['changed'])
        self.assertIsNotNone(r['target']['anchor'])
        (self.root / 'changed.txt').write_text('unreported delta')
        r = self.report('--resume')
        self.assertTrue(r['target']['changed'])
        self.assertIn('TARGET_CHANGED', r['pending_checks'])
        self.assertIn('REVIEW_PENDING', r['pending_checks'])

    def test_cannot_fake_interruption_through_generic_event(self):
        self.call('event', data={'kind': 'review-interrupted', 'ref': 'fake'}, expected=2)
        self.assertEqual(self.report()['review']['interruptions'], [])


if __name__ == '__main__':
    unittest.main()
