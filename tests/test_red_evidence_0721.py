"""Focal Red evidence: declared marker and observed output, not semantic proof."""
import json
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import open_earlier


class RedEvidence(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark
    record_test_write = fixture.ObservedWrites.record_test_write
    change = fixture.ObservedWrites.change

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        self.init()
        (self.root / 'test.php').write_text('new test')
        self.record_test_write()

    def init(self, *extra):
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts', '--red-evidence',
                     '--criterion', 'CA1:new', '--ref', 'plan', *extra)
        self.mark('tdd')

    def red(self, output, *, kind='functional', marker='HealthTest expected 200 got 404',
            code=1, expected=1):
        return self.call('red', '--ca', 'CA1', '--ref', 'health red',
                         '--failure-kind', kind, '--expect-failure', marker,
                         '--', sys.executable, '-c',
                         f'print({output!r}); raise SystemExit({code})', expected=expected)

    def green(self):
        self.call('green', '--ca', 'CA1', '--ref', 'health green',
                  '--', sys.executable, '-c', 'pass')

    def report(self, *args, expected=1):
        return json.loads(self.call('report', *args, expected=expected))

    def test_unexpected_bootstrap_failure_does_not_prove_functional_red(self):
        out = self.red('Unable to find SpringBootConfiguration', expected=2)
        self.assertIn('falha esperada não encontrada', out)
        self.assertEqual(self.report()['tdd']['recorded_reds'], [])
        (self.root / 'app.php').write_text('implementation')
        self.change(expected=2)

    def test_classification_mismatch_rejected_before_execution(self):
        before = self.journal.read_bytes()
        self.red('configuration absent', kind='bootstrap', marker='configuration absent', expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertFalse(list(self.state.glob('command-*.log')))

    def test_retry_same_ref_and_complete_red_green(self):
        self.red('wrong failure', expected=2)
        self.red('HealthTest expected 200 got 404')
        (self.root / 'app.php').write_text('implemented')
        self.change()
        self.green()
        r = self.report()
        reds = r['tdd']['recorded_reds']
        self.assertEqual(len(reds), 1)
        self.assertEqual(reds[0]['receipts'], [2])
        self.assertEqual(reds[0]['failure_kind'], 'functional')
        self.assertNotEqual(reds[0]['target'], r['criteria'][0]['target'])
        self.assertNotIn('HealthTest expected', json.dumps(r))

    def test_bootstrap_criterion_explicitly_scoped(self):
        self.journal.unlink()
        self.init('--bootstrap-ca', 'CA1')
        (self.root / 'test.php').write_text('bootstrap assertion')
        self.record_test_write()
        self.red('configuration absent', kind='bootstrap', marker='configuration absent')
        self.assertEqual(self.report()['tdd']['recorded_reds'][0]['failure_kind'], 'bootstrap')

    def test_missing_marker_and_generic_event_cannot_bypass(self):
        before = self.journal.read_bytes()
        self.call('red', '--ca', 'CA1', '--ref', 'missing',
                  '--', sys.executable, '-c', 'raise SystemExit(1)', expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.call('run', '--', sys.executable, '-c', 'raise SystemExit(1)', expected=1)
        self.call('event', data={'kind': 'red', 'id': 'CA1', 'ref': 'retroactive'}, expected=2)
        self.assertEqual(self.report()['tdd']['recorded_reds'], [])

    def test_successful_command_with_marker_is_not_red(self):
        self.red('HealthTest expected 200 got 404', code=0, expected=2)
        self.assertEqual(self.report()['tdd']['recorded_reds'], [])
        self.mark('red-reject', '--ca', 'CA1')

    def test_replay_rechecks_marker_in_log(self):
        self.red('HealthTest expected 200 got 404')
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        for row in rows:
            if row['type'] == 'start':
                row['intent']['expected_failure'] = 'different marker'
            if row['type'] == 'event' and row['event']['kind'] == 'red':
                row['event']['expected_failure'] = 'different marker'
        self.journal.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.assertIn('falha esperada não encontrada', self.call('check', expected=2))


if __name__ == '__main__':
    unittest.main()
