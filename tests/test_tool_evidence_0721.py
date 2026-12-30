"""Installed implementation-tool integrity, including ignored paths; synthetic evidence."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import ORIGIN, open_earlier, regularize_earlier, signed


class ToolEvidence(unittest.TestCase):
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name)
        self.root = self.state / 'project'
        self.root.mkdir()
        self.journal = self.state / 'journal.jsonl'
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        (self.root / '.gitignore').write_text('.opencode/\nvendor/\n')
        (self.root / 'app.php').write_text('fixture')
        self.install = self.root / '.opencode/skills/sdd-implement'
        shutil.copytree(fixture.SCRIPT.parents[1], self.install)
        self.script = self.install / 'scripts/check-execution.py'
        self.init()

    def call(self, action, *args, expected=0, data=None):
        regularize_earlier(self.root, self.journal, action, args)
        p = subprocess.run([sys.executable, str(self.script), action, str(self.journal), *args],
                           cwd=self.root, text=True, capture_output=True,
                           input=json.dumps(data) if data is not None else None)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def init(self, *flags):
        self.call('init', '--observe-writes', '--review-verdicts', '--target-evidence',
                  '--reference-evidence', '--tool-evidence', '--criterion', 'CA1:manual',
                  '--integrations', 'core-only', '--profile', 'light', '--ref', 'plan', *flags)

    def report(self, *args, expected=1):
        return json.loads(self.call('report', *args, expected=expected))

    def ready(self):
        self.mark('manual', '--ca', 'CA1')
        self.mark('read', '--name', 'revisao')
        started = self.mark('review-start')
        a, b = self.state / 'standards.md', self.state / 'spec.md'
        a.write_text(signed(started, 'Standards\nSDD-REVIEW: PASS\n'))
        b.write_text(signed(started, 'Spec\nSDD-REVIEW: PASS\n'))
        self.call('review-result', '--standards', 's', '--spec', 'p',
                  '--standards-file', str(a), '--spec-file', str(b), '--ref', 'review', *ORIGIN)
        self.mark('read', '--name', 'verificacao')
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass')
        self.mark('handoff')

    def test_baseline_ignored_install_and_unrelated_ignored_files(self):
        baseline = json.loads(self.journal.read_text())['tool_manifest']
        self.assertEqual(len(baseline), 8)  # evidencias-casos.md entrou no manifesto
        self.assertEqual(baseline['scripts/check-execution.py'],
                         hashlib.sha256(self.script.read_bytes()).hexdigest())
        self.assertTrue(all((self.install / name).is_file() for name in baseline))
        (self.root / 'vendor').mkdir()
        (self.root / 'vendor/ignored').write_text('unrelated')
        self.ready()
        self.call('close', 'ATENDIDO', 'checked')
        self.assertEqual(self.report(expected=0)['tool_integrity']['status'], 'match')

    def test_changed_verifier_blocks_live_check_and_close(self):
        self.ready()
        before = self.journal.read_bytes()
        with self.script.open('a') as f:
            f.write('\n# changed fixture\n')
        r = self.report('--resume')
        self.assertIn('TOOL_INTEGRITY_PENDING', r['pending_checks'])
        self.assertEqual(r['tool_integrity']['changed'], ['scripts/check-execution.py'])
        self.assertIn('ferramental divergiu', self.call('check', expected=1))
        self.assertIn('ferramental divergiu', self.call('close', 'ATENDIDO', 'checked', expected=2))
        self.assertEqual(before, self.journal.read_bytes())

    def test_reference_change_or_missing_blocks_before_read(self):
        source = self.install / 'references/revisao.md'
        original = source.read_bytes()
        source.write_bytes(original + b'\nchanged fixture\n')
        before = self.journal.read_bytes()
        self.assertEqual(self.report()['tool_integrity']['changed'], ['references/revisao.md'])
        self.mark('read', '--name', 'revisao', expected=2)
        self.assertFalse(list(self.state.glob('reference-*.txt')))
        source.unlink()
        self.assertEqual(self.report()['tool_integrity']['status'], 'unavailable')
        outside = self.state / 'outside.md'
        outside.write_bytes(original)
        source.symlink_to(outside)
        self.assertEqual(self.report()['tool_integrity']['status'], 'unavailable')
        self.assertEqual(before, self.journal.read_bytes())

    def test_history_survives_install_change_and_copy_can_resume(self):
        other = self.state / 'another-agent/sdd-implement'
        shutil.copytree(self.install, other)
        self.script = other / 'scripts/check-execution.py'
        self.ready()
        self.call('close', 'ATENDIDO', 'checked')
        r = self.report(expected=0)
        self.assertEqual(r['tool_integrity']['status'], 'match')
        self.assertEqual(r['tool_integrity']['close_snapshot'], r['tool_integrity']['manifest_sha256'])
        shutil.rmtree(self.install)
        (other / 'references/evidencias.md').write_text('new version')
        self.call('check', expected=1)
        self.call('check', '--historical')
        historical = self.report('--historical', expected=0)
        self.assertEqual(historical['tool_integrity']['status'], 'historical-not-checked')
        self.assertEqual(historical['tool_integrity']['close_snapshot'], r['tool_integrity']['close_snapshot'])

    def test_manifest_reference_and_close_replay_binding(self):
        self.ready()
        self.call('close', 'ATENDIDO', 'checked')
        original = self.journal.read_text()
        rows = [json.loads(line) for line in original.splitlines()]
        rows[0]['tool_manifest']['references/revisao.md'] = 'a' * 64
        self.journal.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.assertIn('referência diverge', self.call('check', '--historical', expected=2))
        rows = [json.loads(line) for line in original.splitlines()]
        rows[-1].pop('tool_close')
        self.journal.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.assertIn('close sem snapshot', self.call('check', '--historical', expected=2))

    def test_legacy_no_retroactive_requirement(self):
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--reference-evidence', '--criterion', 'CA1:manual', '--ref', 'old')
        self.ready_legacy()
        self.call('close', 'ATENDIDO', 'checked')
        (self.install / 'references/evidencias.md').write_text('new version')
        self.assertEqual(self.report(expected=0)['tool_integrity']['status'], 'not-recorded')

    def ready_legacy(self):
        self.mark('manual', '--ca', 'CA1')
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        self.call('review-pass', '--standards', 's', '--spec', 'p', '--ref', 'review')
        self.mark('read', '--name', 'verificacao')
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass')
        self.mark('handoff')

    def test_command_mutating_tools_cannot_supply_evidence(self):
        script = "from pathlib import Path; Path('.opencode/skills/sdd-implement/references/evidencias.md').write_text('changed')"
        self.call('preflight', '--ref', 'fixture', '--', sys.executable, '-c', script, expected=2)
        r = self.report()
        self.assertEqual(r['tool_integrity']['status'], 'mismatch')
        self.assertEqual(r['attempts']['discarded'][0]['receipt'], 1)
        self.assertEqual(r['commands']['completed'], 1)


if __name__ == '__main__':
    unittest.main()
