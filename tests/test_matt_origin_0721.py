"""Origin metadata regression; no upstream integrity or agent execution proof."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/sdd-doctor/scripts/check-matt-origin.py'
PIN = (ROOT / 'DEPENDENCIES').read_text().split('MATT_DEFAULT_REF=', 1)[1].splitlines()[0]


class MattOrigin(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / '.agents/skills/tdd/SKILL.md'
        self.path.parent.mkdir(parents=True)
        self.path.write_text('---\nname: tdd\n---\ncontract')
        self.receipt = self.root / '.agents/modular-sdd-matt-ref'
        self.lock = self.root / 'skills-lock.json'

    def run_check(self, *extra, expected=2):
        result = subprocess.run([sys.executable, str(SCRIPT), '--skill', 'tdd',
                                 '--path', str(self.path), *extra],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def entry(self, **fields):
        data = {'version': 2, 'skills': {'tdd': {'source': 'mattpocock/skills',
                                                'sourceType': 'github', **fields}}}
        self.lock.write_text(json.dumps(data))
        return ('--lock', str(self.lock))

    def test_matching_scoped_receipt_is_not_runtime_proof(self):
        self.receipt.write_text(PIN + '\n')
        result = self.run_check(expected=0)
        self.assertEqual(result['status'], 'MATCH_METADATA')
        self.assertEqual(result['runtime_origin'], 'UNVERIFIED')
        self.assertEqual(result['contract_compatibility'], 'UNVERIFIED')
        self.assertEqual(len(result['skill_sha256']), 64)

    def test_different_lock_commit_warns(self):
        result = self.run_check(*self.entry(commit='6' * 40))
        self.assertEqual(result['status'], 'MISMATCH')
        self.assertEqual(result['origin_metadata'][0]['source'], 'skills-lock-commit')

    def test_conflicting_metadata_not_silently_selected(self):
        self.receipt.write_text(PIN)
        result = self.run_check(*self.entry(commit='6' * 40))
        self.assertEqual(result['status'], 'CONFLICT')

    def test_ref_and_computed_hash_are_not_commit(self):
        result = self.run_check(*self.entry(ref='6' * 40, computedHash='a' * 64))
        self.assertEqual(result['status'], 'UNKNOWN')
        self.assertEqual(result['origin_metadata'], [])
        self.assertIn('REQUESTED_REF_DIFFERS', result['notes'])

    def test_other_source_not_used(self):
        result = self.run_check(*self.entry(source='other/skills', commit=PIN))
        self.assertEqual(result['status'], 'UNKNOWN')
        self.assertIn('LOCK_ENTRY_UNRECOGNIZED', result['notes'])

    def test_receipt_in_other_scope_not_used(self):
        (self.root / 'modular-sdd-matt-ref').write_text(PIN)
        self.assertEqual(self.run_check()['status'], 'UNKNOWN')

    def test_lock_outside_scope_refused(self):
        elsewhere = self.root / 'other'
        elsewhere.mkdir()
        lock = elsewhere / 'skills-lock.json'
        lock.write_text('{}')
        self.assertEqual(self.run_check('--lock', str(lock), expected=1)['status'], 'INVALID')

    def test_no_write_and_unknown_lock_format(self):
        self.lock.write_text('not json')
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(self.run_check('--lock', str(self.lock))['status'], 'UNKNOWN')
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})


if __name__ == '__main__':
    unittest.main()
