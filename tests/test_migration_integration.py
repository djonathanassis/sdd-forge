"""Exercise the actual installer and updater preflight with an isolated candidate."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('forge_update', ROOT/'scripts/update.py')
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)


class MigrationIntegration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pkg = self.root/'candidate'
        self.pkg.mkdir()
        shutil.copy2(ROOT/'install.sh', self.pkg/'install.sh')
        shutil.copy2(ROOT/'DEPENDENCIES', self.pkg/'DEPENDENCIES')
        (self.pkg/'scripts').mkdir()
        shutil.copy2(ROOT/'scripts/migrations.sh', self.pkg/'scripts/migrations.sh')
        self.old = ROOT/'migration/v0.7.17'
        shutil.copytree(self.old, self.pkg/'migration/v0.7.17')
        shutil.copytree(self.old, self.pkg/'skills')
        (self.pkg/'VERSION').write_text('0.7.18\n')
        for p in (self.pkg/'skills').glob('*/SKILL.md'):
            p.write_text(p.read_text().replace('release: 0.7.17','release: 0.7.18'))
        (self.pkg/'skills/sdd-doctor/VERSION').write_text('0.7.18\n')
        self.bin = self.root/'bin'
        self.bin.mkdir()
        for name in ('claude','opencode'):
            p = self.bin/name
            p.write_text('#!/bin/sh\nexit 0\n')
            p.chmod(0o755)
        self.env = dict(os.environ, PATH=str(self.bin)+os.pathsep+os.environ['PATH'])

    def install(self, agent, project):
        return subprocess.run(['bash', str(self.pkg/'install.sh'), '--agent', agent, '--project', str(project), '--core-only', '--no-doctor'], env=self.env, capture_output=True, text=True)

    def exercise(self, agent, local):
        project = self.root/'project'
        dest = project/local/'skills'
        shutil.copytree(self.old, dest)
        external = dest/'custom-skill'
        external.mkdir(); (external/'SKILL.md').write_text('custom')
        self.assertTrue(u.preflight(self.pkg, dest, 'v0.7.18'))
        result = self.install(agent, project)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        backups = dest.parent/'modular-sdd-backups'
        archived = list(backups.glob('v0.7.17.*/*'))
        self.assertEqual(len(archived), len(u.OWN))
        for p in archived:
            self.assertEqual(u.tree(p), u.tree(self.old/p.name))
        for name in u.OWN:
            self.assertEqual(u.tree(dest/name), u.tree(self.pkg/'skills'/name))
        self.assertEqual((external/'SKILL.md').read_text(), 'custom')
        self.assertTrue(u.preflight(self.pkg, dest, 'v0.7.18'))
        result = self.install(agent, project)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        self.assertEqual(len(list(backups.glob('v0.7.17.*/*'))), len(u.OWN))

    def test_claude_project(self):
        self.exercise('claude-code', '.claude')

    def test_opencode_project(self):
        self.exercise('opencode', '.opencode')

    def test_modified_module_blocks_updater(self):
        project = self.root/'project'
        dest = project/'.claude/skills'
        shutil.copytree(self.old, dest)
        p = dest/'sdd-spec/SKILL.md'
        p.write_text(p.read_text()+'\nLOCAL\n')
        before = u.tree(dest)
        self.assertFalse(u.preflight(self.pkg, dest, 'v0.7.18'))
        self.assertEqual(before, u.tree(dest))


if __name__ == '__main__':
    unittest.main()
