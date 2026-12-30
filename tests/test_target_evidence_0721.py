"""Scoped targets and clean-copy receipt binding, not isolation/semantic proof."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import ORIGIN, open_earlier, refusals_ack, signed


class TargetEvidence(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        self.call('init', '--observe-writes', '--review-verdicts', '--target-evidence', '--integrations', 'core-only',
                  '--profile', 'light',
                  '--criterion', 'CA1:manual', '--ref', 'plan')

    def start_review(self, expected=0):
        self.mark('manual', '--ca', 'CA1')
        self.mark('read', '--name', 'revisao')
        return self.mark('review-start', expected=expected)

    def review(self):
        started = self.start_review()
        a, b = self.state / 'standards.txt', self.state / 'spec.txt'
        a.write_text(signed(started, 'Standards\nSDD-REVIEW: PASS\n'))
        b.write_text(signed(started, 'Spec\nSDD-REVIEW: PASS\n'))
        self.call('review-result', '--standards', 'a', '--spec', 'b',
                  '--standards-file', str(a), '--spec-file', str(b), '--ref', 'review', *ORIGIN)
        self.mark('read', '--name', 'verificacao')

    def finish(self):
        self.call('verify', '--ref', 'verify', '--', sys.executable, '-c', 'pass')
        self.mark('handoff', *refusals_ack(self.root, self.journal))
        self.call('close', 'ATENDIDO', 'checked')

    def report(self, *args, expected=1):
        return json.loads(self.call('report', *args, expected=expected))

    def record(self, path, action='change'):
        self.mark(action, '--ca', 'CA1', '--material', 'yes', '--environment', 'no', '--path', path)

    def test_unrecorded_initial_delta_rejected(self):
        (self.root / 'app.php').write_text('unrecorded')
        self.start_review(expected=2)
        self.record('app.php')
        self.review()
        self.finish()
        self.call('check', '--historical')

    def test_finder_metadata_does_not_invalidate_but_instructions_do(self):
        finder = self.root / '.DS_Store'
        finder.write_text('one')
        self.review()
        finder.write_text('two')
        self.finish()
        finder.unlink()
        self.call('check')
        (self.root / 'AGENTS.md').write_text('new instructions')
        self.call('check', expected=1)

    def test_tracked_finder_file_is_not_excluded(self):
        self.journal.unlink()
        finder = self.root / '.DS_Store'
        finder.write_text('tracked')
        subprocess.run(['git', 'add', '.DS_Store'], cwd=self.root, check=True)
        self.call('init', '--observe-writes', '--review-verdicts', '--target-evidence', '--integrations', 'core-only',
                  '--profile', 'light',
                  '--criterion', 'CA1:manual', '--ref', 'plan')
        finder.write_text('changed')
        self.start_review(expected=2)

    def test_executable_bit_delta_observed(self):
        (self.root / 'app.php').chmod(0o755)
        self.start_review(expected=2)
        self.record('app.php')
        self.review()
        self.finish()

    def test_scaffold_does_not_absorb_unlisted_change(self):
        self.mark('read', '--name', 'scaffolds')
        (self.root / 'generated.txt').write_text('generated')
        (self.root / 'app.php').write_text('unlisted')
        self.mark('scaffold', '--environment', 'no', '--path', 'generated.txt')
        self.start_review(expected=2)

    def prepare_copy(self):
        self.review()
        clean = self.state / 'clean'
        clean.mkdir()
        shutil.copy2(self.root / 'app.php', clean / 'app.php')
        return clean

    def bootstrap(self, clean, script='pass', expected=0, ref='clean', reason=None):
        # Private journal and copy must be siblings, not within each other.
        return self.call('bootstrap', '--ref', ref, '--clean-copy', str(clean.resolve()),
                         '--copy-path', 'app.php', *(('--changed-reason', reason) if reason else ()),
                         '--', sys.executable, '-c', script,
                         expected=expected)

    def isolated(self):
        # The fixture uses one parent for project and journal. Move journal into
        # its own private child before starting new commands, leaving copy sibling.
        self.journal.unlink()
        private = self.state / 'private'
        private.mkdir(mode=0o700)
        self.journal = private / 'journal.jsonl'
        self.call('init', '--observe-writes', '--review-verdicts', '--target-evidence', '--integrations', 'core-only',
                  '--profile', 'light',
                  '--criterion', 'CA1:manual', '--ref', 'plan')

    def test_copy_real_cwd_and_receipts_survive_removal(self):
        self.isolated()
        clean = self.prepare_copy()
        self.bootstrap(clean, "from pathlib import Path; assert Path.cwd().name == 'clean'; Path('output').write_text('generated')")
        self.bootstrap(clean, "from pathlib import Path; assert Path('output').read_text() == 'generated'")
        self.finish()
        shutil.rmtree(clean)
        result = self.report('--historical', expected=0)['target_evidence']['clean_copy_receipts']
        self.assertEqual(len(result), 2)
        self.assertEqual([r['initial'] for r in result], [True, False])
        self.assertEqual(result[0]['copy_target'], result[1]['copy_target'])
        self.assertNotEqual(result[0]['copy_target'], result[0]['original_target'])

    def test_wrong_copy_and_extra_initial_files_rejected_before_execution(self):
        self.isolated()
        clean = self.prepare_copy()
        (clean / 'extra').write_text('not selected')
        self.bootstrap(clean, expected=2)
        (clean / 'extra').unlink()
        (clean / 'app.php').write_text('wrong bytes')
        self.bootstrap(clean, expected=2)
        self.assertEqual(self.report()['commands']['started'], 0)
        self.bootstrap(self.root, expected=2)

    def test_copy_selected_file_changed_during_command_rejected(self):
        self.isolated()
        clean = self.prepare_copy()
        self.bootstrap(clean, "from pathlib import Path; Path('app.php').write_text('different')", expected=2)
        self.assertEqual(self.report()['target_evidence']['clean_copy_receipts'], [])
        self.assertEqual((self.root / 'app.php').read_text(), 'original')
        shutil.copy2(self.root / 'app.php', clean / 'app.php')
        self.bootstrap(clean, reason="cópia restaurada")
        self.finish()

    def test_retry_repeats_known_sequence_from_first_step(self):
        self.isolated()
        clean = self.prepare_copy()
        self.bootstrap(clean, ref='step-one')
        self.bootstrap(clean, 'raise SystemExit(1)', expected=1, ref='step-two')
        self.assertTrue(self.report()['target_evidence']['retry_pending'])
        before = self.journal.read_bytes()
        self.bootstrap(clean, expected=2, ref='step-two')
        self.assertEqual(before, self.journal.read_bytes())
        self.call('verify', '--ref', 'verify', '--', sys.executable, '-c', 'pass', expected=2)
        self.bootstrap(clean, ref='step-one')
        self.assertTrue(self.report()['target_evidence']['retry_pending'])
        self.bootstrap(clean, ref='step-two', reason='fixture corrigida')
        self.finish()
        evidence = self.report('--historical', expected=0)['target_evidence']
        self.assertFalse(evidence['retry_pending'])
        self.assertEqual(evidence['current_copy_steps'], 2)
        self.assertEqual(evidence['known_retry_steps'], 2)
        self.assertEqual([r['initial'] for r in evidence['clean_copy_receipts']], [True, True, False])

    def test_bootstrap_cannot_mix_two_copies_in_one_sequence(self):
        self.isolated()
        clean = self.prepare_copy()
        other = self.state / 'other-copy'
        other.mkdir()
        shutil.copy2(self.root / 'app.php', other / 'app.php')
        self.bootstrap(clean, ref='step-one')
        before = self.journal.read_bytes()
        self.bootstrap(other, expected=2, ref='step-two')
        self.assertEqual(before, self.journal.read_bytes())
        self.bootstrap(clean, ref='step-two')
        self.finish()

    def test_legacy_finder_scope_unchanged(self):
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--observe-writes', '--review-verdicts',
                  '--criterion', 'CA1:manual', '--ref', 'old')
        self.review()
        self.finish()
        (self.root / '.DS_Store').write_text('legacy target changes')
        self.call('check', expected=1)


if __name__ == '__main__':
    unittest.main()
