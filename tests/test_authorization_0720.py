import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/sdd-workflow/scripts/check-authorization.py'


class Authorization(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'project'
        self.root.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'Fixture')
        for name in ('spec.md', 'plan.md', 'src.php', 'extra.php'):
            (self.root / name).write_text('baseline ' + name)
        self.git('add', '.')
        self.git('commit', '-qm', 'fixture baseline')
        self.private = Path(self.tmp.name) / 'operator'
        self.private.mkdir(mode=0o700)
        self.receipt = self.private / 'approval.json'
        self.sentinel = self.root / 'sentinel'

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True)

    def cli(self, op, *, action='implement', task='F001-T001', paths=('sentinel',),
            root=None, allow=True, command=None, receipt=None):
        argv = [sys.executable, str(SCRIPT), op, '--project', str(root or self.root),
                '--task', task, '--spec', 'spec.md', '--plan', 'plan.md', '--action', action]
        for path in paths:
            argv += ['--path', path]
        if op != 'proposal':
            argv += ['--receipt', str(receipt or self.receipt)]
            if allow:
                argv += ['--allow-declared']
        if op == 'run':
            argv += ['--', *(command or [sys.executable, '-c', "from pathlib import Path; Path('sentinel').touch()"])]
        return subprocess.run(argv, capture_output=True, text=True)

    def approve(self, action='implement', paths=('sentinel',)):
        result = self.cli('proposal', action=action, paths=paths)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data['approval_ref'], '')
        data['approval_ref'] = 'fixture operator declaration; not authenticated'
        self.write_receipt(data)
        return data

    def write_receipt(self, data):
        self.receipt.write_text(json.dumps(data))
        self.receipt.chmod(0o600)

    def denied(self, result, reason):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(reason, result.stderr)
        self.assertFalse(self.sentinel.exists())

    def test_missing_approval_blocks_command(self):
        self.denied(self.cli('run'), 'PREFLIGHT RECUSADO')

    def test_proposal_is_not_approval(self):
        result = self.cli('proposal')
        self.write_receipt(json.loads(result.stdout))
        self.denied(self.cli('run'), 'missing-approval-reference')

    def test_matching_declared_receipt_runs_and_reports_exit(self):
        self.approve()
        result = self.cli('run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.sentinel.exists())
        self.assertIn('exit=0', result.stdout)
        self.assertIn('NÃO autenticada', result.stdout)

    def test_failed_command_exit_not_masked(self):
        self.approve()
        result = self.cli('run', command=[sys.executable, '-c', 'raise SystemExit(7)'])
        self.assertEqual(result.returncode, 7)
        self.assertIn('exit=7', result.stdout)

    def test_changed_plan_blocks_and_resume_rechecks(self):
        self.approve()
        self.assertEqual(self.cli('check').returncode, 0)
        (self.root / 'plan.md').write_text('changed')
        self.denied(self.cli('run'), 'stale-document-revision')
        self.denied(self.cli('check'), 'stale-document-revision')

    def test_changed_spec_blocks(self):
        self.approve()
        (self.root / 'spec.md').write_text('changed')
        self.denied(self.cli('run'), 'stale-document-revision')

    def test_task_action_scope_and_project_mismatch(self):
        data = self.approve()
        self.denied(self.cli('run', task='OTHER'), 'task-mismatch')
        self.denied(self.cli('check', action='commit'), 'action-mismatch')
        self.denied(self.cli('run', paths=('extra.php',)), 'scope-mismatch')
        other = Path(self.tmp.name) / 'other'
        subprocess.run(['git', 'clone', '-q', str(self.root), str(other)], check=True)
        self.denied(self.cli('run', root=other), 'project-mismatch')

    def test_commit_scope_exact_add_remove_rename(self):
        self.approve('commit', ('src.php',))
        (self.root / 'src.php').write_text('changed')
        self.git('add', 'src.php')
        self.assertEqual(self.cli('check', action='commit', paths=('src.php',)).returncode, 0)
        (self.root / 'extra.php').write_text('unrelated')
        self.git('add', 'extra.php')
        self.denied(self.cli('check', action='commit', paths=('src.php',)), 'staged-scope-mismatch')
        self.git('reset', '-q', 'HEAD', '--', 'extra.php', 'src.php')
        self.denied(self.cli('check', action='commit', paths=('src.php',)), 'staged-scope-mismatch')
        self.git('mv', 'src.php', 'renamed.php')
        self.denied(self.cli('check', action='commit', paths=('src.php',)), 'staged-scope-mismatch')
        self.approve('commit', ('src.php', 'renamed.php'))
        self.assertEqual(self.cli('check', action='commit', paths=('src.php', 'renamed.php')).returncode, 0)
        self.assertIn(b'renamed.php', self.git('diff', '--cached', '--name-only').stdout)

    def test_commit_command_is_never_executed(self):
        self.approve('commit', ('src.php',))
        self.denied(self.cli('run', action='commit', paths=('src.php',)), 'run-only-supports')

    def test_model_declaration_not_authenticated_by_default(self):
        self.approve()
        self.denied(self.cli('run', allow=False), 'human-authority-not-authenticated')
        data = json.loads(self.receipt.read_text())
        data['authority'] = 'human_verified'
        self.write_receipt(data)
        self.denied(self.cli('run'), 'unsupported-authority')

    def test_path_traversal_and_symlink_rejected(self):
        self.approve()
        self.denied(self.cli('run', paths=('../outside',)), 'invalid-path')
        (self.root / 'link').symlink_to(self.private, target_is_directory=True)
        self.denied(self.cli('run', paths=('link/file',)), 'symlink-path')

    def test_private_receipt_required(self):
        self.approve()
        self.receipt.chmod(0o644)
        self.denied(self.cli('run'), 'receipt-not-private')
        inside = self.root / 'approval.json'
        inside.write_text(self.receipt.read_text())
        inside.chmod(0o600)
        self.denied(self.cli('run', receipt=inside), 'receipt-inside-project')

    def test_direct_bypass_is_possible_and_never_certified(self):
        self.denied(self.cli('run'), 'PREFLIGHT RECUSADO')
        subprocess.run([sys.executable, '-c', "from pathlib import Path; Path('sentinel').touch()"], cwd=self.root, check=True)
        self.assertTrue(self.sentinel.exists())
        # The direct write demonstrates the preflight is not a write barrier.
        result = self.cli('check')
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
