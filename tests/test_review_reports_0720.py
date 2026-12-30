"""Private report artifacts: integrity, not proof of reviewer independence."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_inventory_baseline_0721 import open_earlier, regularize_earlier

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/sdd-implement/scripts/check-execution.py'


class ReviewReports(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.journal = self.state / 'journal.jsonl'
        self.root = self.state / 'project'
        self.root.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        self.a = self.state / 'standards.md'
        self.b = self.state / 'spec.md'
        self.a.write_text('Standards: complete report\n')
        self.b.write_text('Spec: complete report\n')
        open_earlier(self.root, self.journal, '--criterion', 'CA1:manual', '--ref', 'plan')
        self.call('manual', '--ca', 'CA1', '--ref', 'fixture')
        self.call('read', '--name', 'revisao', '--ref', 'read')
        self.call('review-start', '--ref', 'start')

    def call(self, action, *args, expected=0, data=None):
        regularize_earlier(self.root, self.journal, action, args)
        p = subprocess.run([sys.executable, str(SCRIPT), action, str(self.journal), *args],
                           cwd=self.root, text=True, capture_output=True,
                           input=json.dumps(data) if data is not None else None)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def review(self, *extra, expected=0):
        return self.call('review-pass', '--standards', 'r1', '--spec', 'r2', '--ref', 'reviewed',
                         *extra, expected=expected)

    def archived(self):
        return list(self.state.glob('review-*.txt'))

    def finish(self):
        self.call('read', '--name', 'verificacao', '--ref', 'read')
        self.call('verify', '--ref', 'fixture', '--', sys.executable, '-c', 'pass')
        self.call('handoff', '--ref', 'handoff')
        self.call('close', 'ATENDIDO', 'checked')

    def test_reports_preserved_and_checked_in_history(self):
        originals = {self.a.read_bytes(), self.b.read_bytes()}
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b))
        files = self.archived()
        self.assertEqual(len(files), 2)
        self.assertEqual({p.read_bytes() for p in files}, originals)
        for p in files:
            self.assertEqual(p.stat().st_mode & 0o077, 0)
            self.assertEqual(p.name, 'review-' + hashlib.sha256(p.read_bytes()).hexdigest() + '.txt')
        self.a.unlink()
        self.b.unlink()
        self.finish()
        self.call('check')
        self.call('check', '--historical')
        files[0].write_text('tampered')
        self.assertIn('parecer ausente ou alterado', self.call('check', '--historical', expected=2))
        self.call('check', expected=2)

    def test_report_does_not_claim_completeness_from_archived_bytes(self):
        self.a.write_text('Standards: summary only')
        self.b.write_text('Spec: summary only')
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b))
        self.finish()
        for options in ((), ('--historical',)):
            result = json.loads(self.call('report', *options))
            self.assertTrue(result['review']['report_files_present'])
            self.assertIsNone(result['review']['full_reports'])

    def test_missing_or_partial_inputs_fail_before_record(self):
        before = self.journal.read_bytes()
        self.review('--standards-file', str(self.a), expected=2)
        self.review('--standards-file', str(self.a), '--spec-file', str(self.state / 'missing'), expected=2)
        self.b.write_text('')
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b), expected=2)
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertFalse(self.archived())

    def test_symlink_and_oversized_report_rejected(self):
        self.b.unlink()
        self.b.symlink_to(self.a)
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b), expected=2)
        self.b.unlink()
        self.b.write_bytes(b'x' * (2 * 1024 * 1024 + 1))
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b), expected=2)
        self.assertFalse(self.archived())

    def test_invalid_review_target_does_not_archive(self):
        (self.root / 'changed.txt').write_text('delta')
        before = self.journal.read_bytes()
        self.review('--standards-file', str(self.a), '--spec-file', str(self.b), expected=2)
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertFalse(self.archived())

    def test_legacy_references_remain_valid(self):
        self.review()
        self.finish()
        self.call('check', '--historical')
        self.assertFalse(self.archived())

    def test_cannot_declare_archive_metadata_via_event(self):
        self.call('event', data={'kind': 'review', 'axes': ['Standards', 'Spec'],
                  'reports': {'Standards': 'r1', 'Spec': 'r2'}, 'blocking': False,
                  'ref': 'fake', 'report_files': {'Standards': 'a'*64, 'Spec': 'b'*64}}, expected=2)
        self.assertFalse(self.archived())
