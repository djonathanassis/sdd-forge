"""Reference retrieval and report provenance, not proof of agent comprehension."""
import hashlib
import json
import sys
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import open_earlier


class ReferenceEvidence(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--reference-evidence', '--criterion', 'CA1:manual', '--ref', 'plan')

    def report(self, *args, expected=1):
        return json.loads(self.call('report', *args, expected=expected))

    def archives(self):
        return sorted(self.state.glob('reference-*.txt'))

    def test_read_returns_and_archives_installed_reference(self):
        source = fixture.SCRIPT.parents[1] / 'references/scaffolds.md'
        data = source.read_bytes()
        out = self.mark('read', '--name', 'scaffolds')
        sha = hashlib.sha256(data).hexdigest()
        self.assertIn(data.decode('utf-8').splitlines()[0], out)
        self.assertIn(sha, out)
        archived, = self.archives()
        self.assertEqual(archived.read_bytes(), data)
        self.assertEqual(archived.stat().st_mode & 0o077, 0)
        r = self.report()['reference_access']
        self.assertEqual(r['mode'], 'captured-bytes')
        self.assertEqual(r['comprehension'], 'UNVERIFIED')
        self.assertEqual(r['captures'], [{'name': 'scaffolds', 'sha256': sha, 'available_for_phase': True}])
        self.assertNotIn(data.decode('utf-8').splitlines()[0], json.dumps(r))
        self.mark('read', '--name', 'scaffolds')
        self.assertEqual(len(self.archives()), 1)

    def test_generic_read_and_declared_hash_rejected(self):
        before = self.journal.read_bytes()
        event = {'kind': 'read', 'name': 'scaffolds', 'ref': 'claim'}
        self.call('event', data=event, expected=2)
        self.call('event', data=dict(event, reference_sha256='a'*64), expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertEqual(self.archives(), [])

    def test_tampered_reference_rejected(self):
        self.mark('read', '--name', 'scaffolds')
        self.archives()[0].write_text('tampered')
        self.call('check', expected=2)
        self.call('report', '--historical', expected=2)

    def test_phase_order_and_final_report(self):
        self.mark('read', '--name', 'verificacao', expected=2)
        self.assertEqual(self.archives(), [])
        self.mark('manual', '--ca', 'CA1')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        self.call('review-pass', '--standards', 's', '--spec', 'p', '--ref', 'checked')
        self.mark('read', '--name', 'verificacao')
        for action in ('bootstrap', 'verify'):
            self.call(action, '--ref', action, '--', sys.executable, '-c', 'pass')
        self.mark('handoff')
        self.call('close', 'ATENDIDO', 'checked')
        before = self.journal.read_bytes()
        r = self.report('--historical', expected=0)
        self.assertEqual([e['kind'] for e in r['verification']], ['bootstrap', 'verify'])
        self.assertEqual([e['receipts'] for e in r['verification']], [[1], [2]])
        self.assertTrue(all(e['exit'] == 0 for e in r['verification']))
        self.assertEqual(len(r['reference_access']['captures']), 2)
        self.assertEqual(before, self.journal.read_bytes())
        self.archives()[0].unlink()
        self.call('check', '--historical', expected=2)

    def test_legacy_declaration_not_upgraded(self):
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--criterion', 'CA1:manual', '--ref', 'old')
        self.mark('read', '--name', 'scaffolds')
        r = self.report()['reference_access']
        self.assertEqual(r['mode'], 'declared')
        self.assertEqual(r['declared_names'], ['scaffolds'])
        self.assertEqual(r['captures'], [])
        self.assertEqual(self.archives(), [])


if __name__ == '__main__':
    unittest.main()
