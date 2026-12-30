"""Delivery check links a real current schema 3 closure and staged bytes to the task."""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys

# Direct imports of distributed scripts must not pollute the install source.
sys.dont_write_bytecode = True
import unittest
import test_authorization_0720 as auth
from unittest.mock import patch
from test_inventory_baseline_0721 import open_earlier, regularize_earlier

VERIFIER = auth.SCRIPT.parents[2] / "sdd-implement/scripts/check-execution.py"
SPEC = importlib.util.spec_from_file_location("delivery_fixture_journal", VERIFIER)
EXEC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXEC)


class DeliveryPreflight(unittest.TestCase):
    setUp = auth.Authorization.setUp
    git = auth.Authorization.git
    cli = auth.Authorization.cli
    approve = auth.Authorization.approve
    write_receipt = auth.Authorization.write_receipt

    def journal_cmd(self, *args, expected=0):
        regularize_earlier(self.root, self.journal, args[0], args[1:])
        output = io.StringIO()
        cwd = os.getcwd()
        try:
            os.chdir(self.root)
            with patch.object(sys, 'argv', [str(VERIFIER), args[0], str(self.journal), *args[1:]]), contextlib.redirect_stdout(output):
                code = EXEC.journal_main()
        finally:
            os.chdir(cwd)
        self.assertEqual(code, expected, output.getvalue())

    def prepare(self, close=True, bound=True, extra=None):
        self.journal = self.private / 'journal.jsonl'
        task = self.root / 'docs/features/F001-demo/task.md'
        task.parent.mkdir(parents=True)
        task.write_text('# F001-T001 — Demo\n\n- Status: Em andamento\n\n## Critérios de aceite\n- [ ] F001-T001-CA01 — demo\n\n## Evidências e bloqueios\nCA01: prova manual do teste.\n')
        self.git('add', task.relative_to(self.root).as_posix())
        self.git('commit', '-qm', 'task fixture')
        self.approve('commit', ('src.php',))
        open_earlier(self.root, self.journal, '--criterion', 'F001-T001-CA01:manual', '--ref', 'plan')
        (self.root / 'src.php').write_text('reviewed')
        if extra:
            (self.root / extra).write_text('reviewed but not staged')
        self.journal_cmd('manual', '--ca', 'F001-T001-CA01', '--ref', 'fixture evidence')
        self.journal_cmd('read', '--name', 'revisao', '--ref', 'read')
        self.journal_cmd('review-start', '--ref', 'start')
        self.journal_cmd('review-pass', '--standards', 'a', '--spec', 'b', '--ref', 'checked')
        self.journal_cmd('read', '--name', 'verificacao', '--ref', 'read')
        self.journal_cmd('verify', '--ref', 'fixture', '--', sys.executable, '-c', 'pass')
        self.journal_cmd('handoff', '--ref', 'handoff')
        if close:
            extra = ('--task', 'F001-T001', '--delivery-file', task.relative_to(self.root).as_posix()) if bound else ('--no-delivery', 'fixture')
            self.journal_cmd('close', 'ATENDIDO', 'checked', *extra)
        self.git('add', 'src.php')

    def check(self, expected=0, task='F001-T001'):
        argv = [sys.executable, str(auth.SCRIPT), 'delivery', '--project', str(self.root),
                '--task', task, '--spec', 'spec.md', '--plan', 'plan.md', '--action', 'commit',
                '--path', 'src.php', '--receipt', str(self.receipt), '--allow-declared', '--journal', str(self.journal)]
        p = subprocess.run(argv, text=True, capture_output=True)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def test_current_closed_task_and_exact_index(self):
        self.prepare()
        before = self.git('rev-parse', 'HEAD').stdout
        self.assertIn('ENTREGA CONFERIDA', self.check())
        self.assertEqual(before, self.git('rev-parse', 'HEAD').stdout)

    def test_pending_or_unbound_cannot_deliver(self):
        self.prepare(close=False)
        self.assertIn('journal-not-closed-attended', self.check(2))
        self.journal_cmd('close', 'ATENDIDO', 'unbound', '--no-delivery', 'fixture')
        self.assertIn('journal-task-mismatch-or-unbound', self.check(2))

    def test_stale_worktree_cannot_deliver(self):
        self.prepare()
        (self.root / 'src.php').write_text('changed after close')
        self.assertIn('journal-current-check-failed', self.check(2))

    def test_partial_stage_cannot_deliver(self):
        self.prepare()
        path = self.root / 'src.php'
        path.write_text('different staged bytes')
        self.git('add', 'src.php')
        path.write_text('reviewed')
        self.assertIn('staged-content-mismatch', self.check(2))

    def test_unstaged_tracked_change_outside_scope(self):
        self.prepare(extra='extra.php')
        self.assertIn('staged-content-mismatch: extra.php', self.check(2))

    def test_untracked_change_outside_scope(self):
        self.prepare(extra='new.php')
        self.assertIn('staged-content-mismatch: new.php', self.check(2))

    def test_other_task_receipt_cannot_reuse_journal(self):
        self.prepare()
        data = json.loads(self.receipt.read_text())
        data['task'] = 'F001-T002'
        self.write_receipt(data)
        self.assertIn('journal-task-mismatch-or-unbound', self.check(2, task='F001-T002'))
