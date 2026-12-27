"""All candidate journal modes together: synthetic CLI evidence, no real agent or Docker."""
import json
import shutil
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import ORIGIN, signed


class IntegratedCandidate(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        private = self.state / 'private'
        private.mkdir(mode=0o700)
        self.journal = private / 'journal.jsonl'
        self.call('init', '--observe-writes', '--review-verdicts', '--red-evidence',
                  '--criterion-evidence', '--reference-evidence', '--target-evidence', '--attempt-evidence', '--tool-evidence',
                  '--integrations', 'core-only', '--profile', 'light',
                  '--criterion', 'CA1:new', '--criterion', 'CA2:environment',
                  '--ref', 'fixture plan')

    def cmd(self, kind, ref, *options, script='pass', expected=0):
        self.call(kind, '--ref', ref, *options, '--', sys.executable, '-c', script,
                  expected=expected)

    def report(self, *options, expected=1):
        return json.loads(self.call('report', *options, expected=expected))

    def test_light_journal_full_chain_and_historical_report(self):
        # Environment written manually; no fictitious scaffold or preflight.
        (self.root / 'Dockerfile').write_text('fixture environment')
        self.mark('change', '--ca', 'CA2', '--material', 'yes',
                  '--environment', 'yes', '--path', 'Dockerfile')
        self.cmd('prepare', 'initial build')
        self.cmd('prepare', 'initial install', script="from pathlib import Path; Path('composer.lock').write_text('fixture lock')")
        self.mark('change', '--ca', 'CA2', '--material', 'no',
                  '--environment', 'yes', '--path', 'composer.lock')
        self.mark('tdd')
        (self.root / 'test.php').write_text('assert fixture')
        self.mark('test-write', '--ca', 'CA1', '--path', 'test.php')
        self.cmd('red', 'red', '--ca', 'CA1', '--failure-kind', 'functional',
                 '--expect-failure', 'expected fixture failure',
                 script="print('expected fixture failure'); raise SystemExit(1)", expected=1)
        (self.root / 'app.php').write_text('implemented')
        self.mark('change', '--ca', 'CA1', '--material', 'yes',
                  '--environment', 'no', '--path', 'app.php')
        self.cmd('green', 'green', '--ca', 'CA1')
        self.cmd('environment-check', 'environment', '--ca', 'CA2')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        partial = self.state / 'partial.txt'
        partial.write_text('partial reviewer output')
        self.call('review-interrupted', '--reason', 'provider-limit', '--ref', 'fixture limit',
                  '--standards-file', str(partial), expected=1)
        resumed = self.report('--resume')
        self.assertIn('REVIEW_PENDING', resumed['pending_checks'])
        self.assertFalse(resumed['target']['changed'])
        started = self.mark('review-start')
        standards, spec = self.state / 'standards.txt', self.state / 'spec.txt'
        standards.write_text(signed(started, 'Standards\nSDD-REVIEW: PASS\n'))
        spec.write_text(signed(started, 'Spec\nSDD-REVIEW: PASS\n'))
        self.call('review-result', '--standards', 'standards', '--spec', 'spec',
                  '--standards-file', str(standards), '--spec-file', str(spec), '--ref', 'fixture', *ORIGIN)
        self.mark('read', '--name', 'verificacao')
        clean = self.state / 'copy'
        clean.mkdir()
        paths = ['app.php', 'test.php', 'Dockerfile', 'composer.lock']
        for name in paths:
            shutil.copy2(self.root / name, clean / name)
        options = ['--clean-copy', str(clean.resolve())] + [
            value for name in paths for value in ('--copy-path', name)]
        self.cmd('bootstrap', 'first clean execution', *options)
        self.cmd('verify', 'final verify')
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'fixture decision')
        shutil.rmtree(clean)
        before = self.journal.read_bytes()
        current = self.report(expected=0)
        historical = self.report('--historical', expected=0)
        self.assertEqual(current['g4'], 'ATENDIDO_REGISTRADO')
        self.assertEqual(current['tool_integrity']['status'], 'match')
        self.assertEqual(historical['tool_integrity']['status'], 'historical-not-checked')
        self.assertEqual(current['tool_integrity']['close_snapshot'], current['tool_integrity']['manifest_sha256'])
        self.assertEqual(historical['g4'], 'ATENDIDO_HISTORICO')
        self.assertEqual([c['evidence'] for c in current['criteria']],
                         ['green', 'environment-check'])
        self.assertEqual(len(current['tdd']['recorded_reds']), 1)
        self.assertEqual(len(current['review']['interruptions']), 1)
        self.assertEqual(current['review']['rounds'][0]['verdicts'],
                         {'Standards': 'PASS', 'Spec': 'PASS'})
        self.assertEqual(current['reference_access']['mode'], 'captured-bytes')
        self.assertEqual(current['reference_access']['comprehension'], 'UNVERIFIED')
        self.assertEqual(len(current['target_evidence']['clean_copy_receipts']), 1)
        self.assertEqual(current['commands']['started'], 7)
        self.assertEqual(current['preparation']['status'], 'captured')
        self.assertEqual(current['preparation']['steps'], [{'receipts': [1], 'exit': 0}, {'receipts': [2], 'exit': 0}])
        self.assertEqual(historical['preparation'], current['preparation'])
        self.assertEqual(resumed['preparation'], current['preparation'])
        self.assertEqual(before, self.journal.read_bytes())
        self.call('check', '--historical')


if __name__ == '__main__':
    unittest.main()
