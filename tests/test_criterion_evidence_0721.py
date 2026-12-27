"""Proportional evidence and isolated Red claims; synthetic command logs only."""
import json
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import open_earlier


class CriterionEvidence(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        self.init('CA4:environment')

    def init(self, *criteria):
        args = [a for c in criteria for a in ('--criterion', c)]
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts', '--red-evidence',
                     '--criterion-evidence', '--ref', 'plan', *args)

    def command(self, action, ca=None, script='pass', expected=0, *extra):
        args = ['--ca', ca] if ca is not None else []
        return self.call(action, '--ref', action, *args, *extra, '--',
                         sys.executable, '-c', script, expected=expected)

    def report(self, expected=1):
        return json.loads(self.call('report', expected=expected))

    def review(self):
        a, b = self.state / 'standards.md', self.state / 'spec.md'
        a.write_text('Standards report\nSDD-REVIEW: PASS\n')
        b.write_text('Spec report\nSDD-REVIEW: PASS\n')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        self.call('review-result', '--standards', 'a', '--spec', 'b',
                  '--standards-file', str(a), '--spec-file', str(b), '--ref', 'returns')

    def test_environment_scaffold_to_close_without_tdd(self):
        self.mark('read', '--name', 'scaffolds')
        self.command('prepare')
        (self.root / 'Dockerfile').write_text('fixture')
        self.mark('scaffold', '--environment', 'yes')
        self.command('environment-check', 'CA4')
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.command('bootstrap')
        self.command('verify')
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'checked')
        r = self.report(expected=0)
        self.assertEqual(r['criteria'][0]['evidence'], 'environment-check')
        self.assertEqual(r['tdd']['recorded_reds'], [])
        self.assertEqual(r['criteria'][0]['receipts'], [2])
        self.call('check', '--historical')

    def test_manual_environment_needs_no_fictitious_scaffold(self):
        (self.root / 'Dockerfile').write_text('fixture')
        self.mark('change', '--ca', 'CA4', '--path', 'Dockerfile',
                  '--material', 'yes', '--environment', 'yes')
        self.command('environment-check', 'CA4')
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.command('verify', expected=2)  # clean bootstrap still required
        self.command('bootstrap')
        self.command('verify')
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'checked')
        r = self.report(expected=0)
        self.assertEqual(r['criteria'][0]['evidence'], 'environment-check')
        self.assertEqual(r['tdd']['recorded_reds'], [])
        self.assertEqual(r['commands']['started'], 3)
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        self.assertFalse(any(row.get('event', {}).get('kind') == 'scaffold' or
                             row.get('event', {}).get('name') == 'scaffolds'
                             for row in rows))

    def manual_environment(self, material='no'):
        (self.root / 'Dockerfile').write_text('fixture')
        self.mark('change', '--ca', 'CA4', '--path', 'Dockerfile',
                  '--material', material, '--environment', 'yes')

    def test_prepare_after_manual_environment_change(self):
        self.manual_environment()
        self.assertEqual(self.report()['preparation']['status'], 'not-recorded')
        self.command('prepare', script='raise SystemExit(1)', expected=1)
        self.assertEqual(self.report()['preparation']['steps'], [])
        self.command('prepare')
        self.assertEqual(self.report()['preparation']['steps'], [{'receipts': [2], 'exit': 0}])
        self.command('environment-check', 'CA4')
        before = self.journal.read_bytes()
        out = self.command('prepare', expected=2)
        self.assertIn('preparação inicial encerrada', out)
        self.assertEqual(before, self.journal.read_bytes())
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.command('bootstrap')
        self.command('verify')
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'checked')
        self.call('check', '--historical')

    def test_prepare_after_material_environment_but_not_scaffold(self):
        self.manual_environment('yes')
        self.command('prepare')
        self.mark('read', '--name', 'scaffolds')
        (self.root / 'generated.php').write_text('fixture')
        before = self.journal.read_bytes()
        self.mark('scaffold', '--environment', 'yes', expected=2)
        self.assertEqual(before, self.journal.read_bytes())

    def test_prepare_not_reopened_by_environment_after_red(self):
        self.journal.unlink()
        self.init('CA1:new', 'CA4:environment')
        self.manual_environment()
        self.command('prepare')
        self.mark('tdd')
        self.command('red', 'CA1', "print('missing class'); raise SystemExit(1)", 1,
                     '--failure-kind', 'functional', '--expect-failure', 'missing class')
        (self.root / 'Dockerfile').write_text('environment correction')
        self.mark('change', '--ca', 'CA4', '--path', 'Dockerfile',
                  '--material', 'no', '--environment', 'yes')
        before = self.journal.read_bytes()
        self.command('prepare', expected=2)
        self.assertEqual(before, self.journal.read_bytes())

    def test_previous_candidate_keeps_prepare_order(self):
        # Simulate an old header before any command, not a migration of evidence.
        header = json.loads(self.journal.read_text())
        self.assertTrue(header.pop('environment_prepare'))
        self.journal.write_text(json.dumps(header) + '\n')
        self.manual_environment()
        before = self.journal.read_bytes()
        self.assertIn('preparação inicial fora de ordem',
                      self.command('prepare', expected=2))
        self.assertEqual(before, self.journal.read_bytes())
        self.assertEqual(self.report()['preparation']['mode'], 'historical-order')

    def test_environment_change_invalidates_check(self):
        self.command('environment-check', 'CA4')
        (self.root / 'Dockerfile').write_text('changed')
        self.mark('change', '--ca', 'CA4', '--path', 'Dockerfile',
                  '--material', 'yes', '--environment', 'yes')
        self.assertIsNone(self.report()['criteria'][0]['evidence'])
        self.mark('read', '--name', 'revisao')
        self.mark('review-start', expected=2)
        self.command('environment-check', 'CA4')
        self.review()

    def test_environment_check_cannot_replace_functional_tdd(self):
        self.journal.unlink()
        self.init('CA1:new')
        before = self.journal.read_bytes()
        self.command('environment-check', 'CA1', expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertFalse(list(self.state.glob('command-*.log')))

    def test_environment_failure_cannot_cover_criterion(self):
        self.command('environment-check', 'CA4', 'raise SystemExit(1)', 1)
        self.assertIsNone(self.report()['criteria'][0]['evidence'])
        self.command('environment-check', 'CA4')
        self.assertEqual(self.report()['criteria'][0]['receipts'], [2])

    def test_environment_generic_event_cannot_supply_evidence(self):
        self.call('run', '--', sys.executable, '-c', 'pass')
        self.call('event', data={'kind': 'environment-check', 'ids': ['CA4'],
                                 'ref': 'retroactive'}, expected=2)
        self.assertIsNone(self.report()['criteria'][0]['evidence'])

    def test_single_ca_red_required_before_command(self):
        self.journal.unlink()
        self.init('CA1:new', 'CA3:new')
        self.mark('tdd')
        before = self.journal.read_bytes()
        out = self.command('red', 'CA1,CA3',
                           "print('missing class'); raise SystemExit(1)", 2,
                           '--failure-kind', 'functional', '--expect-failure', 'missing class')
        self.assertIn('um único CA', out)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertFalse(list(self.state.glob('command-*.log')))
        self.command('red', 'CA1', "print('missing class'); raise SystemExit(1)", 1,
                     '--failure-kind', 'functional', '--expect-failure', 'missing class')
        self.assertEqual([r['id'] for r in self.report()['tdd']['recorded_reds']], ['CA1'])

    def test_environment_type_requires_explicit_mode(self):
        self.journal.unlink()
        out = self.call('init', '--criterion', 'CA4:environment', '--ref', 'plan', '--observe-writes', '--review-verdicts',
                  '--target-evidence', '--integrations', 'core-only', '--profile', 'light', expected=2)
        self.assertIn('--criterion-evidence', out)
        self.assertFalse(self.journal.exists())


if __name__ == '__main__':
    unittest.main()
