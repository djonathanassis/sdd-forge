"""Candidate migration using the actual updater, installer and published snapshot.

The archive transport and agent executables are simulated; no GitHub API call,
external integration installation or model execution is performed.
"""
import json
from pathlib import Path
import shutil
import tarfile
import unittest
import test_distribution as baseline
import test_migration_integration as migration

ROOT = baseline.ROOT
VERSION = baseline.VERSION
u = migration.u


class CandidateUpdate(unittest.TestCase):
    run_cmd = baseline.Distribution.run_cmd
    previous = 'v0.7.20'

    def setUp(self):
        baseline.Distribution.setUp(self)
        self.old = ROOT / 'migration' / self.previous
        self.assertTrue(self.old.is_dir(), 'snapshot ausente: ' + self.previous)
        self.archive = self.root / 'candidate.tar.gz'
        with tarfile.open(self.archive, 'w:gz') as tar:
            for name in ('VERSION', 'DEPENDENCIES', 'install.sh', 'scripts/migrations.sh',
                         'skills', 'migration/' + self.previous):
                tar.add(ROOT / name, arcname='candidate/' + name)
        gh = self.bin / 'gh'
        gh.write_text("""#!/bin/sh
case "$4" in
*/releases*) printf '%s' "$TEST_RELEASES" ;;
*/commits/*) printf '%s' "$TEST_COMMIT" ;;
*/tarball/*) cat "$TEST_ARCHIVE" ;;
*) exit 1 ;;
esac
""")
        gh.chmod(0o755)
        self.env.update(TEST_ARCHIVE=str(self.archive),
                        TEST_RELEASES=json.dumps([{'tag_name': 'v' + VERSION,
                                                   'draft': False, 'prerelease': True}]),
                        TEST_COMMIT=json.dumps({'sha': 'a' * 40}))

    def prepare(self, agent, scope):
        if scope == 'project':
            base = self.project / ('.claude' if agent == 'claude-code' else '.opencode')
        elif agent == 'claude-code':
            base = Path(self.env['CLAUDE_CONFIG_DIR'])
        else:
            base = Path(self.env['XDG_CONFIG_HOME']) / 'opencode'
        dest = base / 'skills'
        shutil.copytree(self.old, dest)
        for name in ('tdd', 'code-review', 'untangle-codebase', 'custom-skill'):
            (dest / name).mkdir()
            (dest / name / 'SKILL.md').write_text('---\nname: ' + name + '\n---\nexternal')
        for name in ('settings.json', 'opencode.json', 'modular-sdd-matt-ref',
                     'modular-sdd-untangle-ref'):
            (base / name).write_text(json.dumps({'fixture': name}) if name.endswith('.json') else 'a' * 40 + '\n')
        return dest

    def update(self, agent, scope, *extra, expected=0):
        args = ['--project', str(self.project)] if scope == 'project' else ['--global']
        return self.run_cmd('bash', str(ROOT / 'update.sh'), '--agent', agent, *args,
                            '--version', 'v' + VERSION, *extra, expected=expected)

    def exercise(self, agent, scope):
        dest = self.prepare(agent, scope)
        before = u.tree(dest.parent)
        before_agents = (self.project / 'AGENTS.md').read_bytes()
        before_external = {name: u.tree(dest / name) for name in
                           ('tdd', 'code-review', 'untangle-codebase', 'custom-skill')}
        out = self.update(agent, scope, '--dry-run')
        self.assertIn('Dry-run concluído', out)
        self.assertEqual(u.tree(dest.parent), before)
        self.assertIn('Atualização concluída', self.update(agent, scope))
        for name in u.OWN:
            self.assertEqual(u.tree(dest / name), u.tree(ROOT / 'skills' / name))
            self.assertEqual(u.release_of(dest / name), VERSION)
        backups = list((dest.parent / 'modular-sdd-backups').glob(self.previous + '.*/*'))
        self.assertEqual(len(backups), 11)
        for archived in backups:
            self.assertEqual(u.tree(archived), u.tree(self.old / archived.name))
        for name, snapshot in before_external.items():
            self.assertEqual(u.tree(dest / name), snapshot)
        for name in ('settings.json', 'opencode.json', 'modular-sdd-matt-ref',
                     'modular-sdd-untangle-ref'):
            self.assertEqual((dest.parent / name).read_bytes(), before[name])
        self.assertEqual((self.project / 'AGENTS.md').read_bytes(), before_agents)
        for file in (ROOT / 'skills').rglob('*'):
            if file.is_file():
                installed = dest / file.relative_to(ROOT / 'skills')
                self.assertEqual(bool(file.stat().st_mode & 0o111),
                                 bool(installed.stat().st_mode & 0o111), str(file))
        after = u.tree(dest.parent)
        self.update(agent, scope)
        self.assertEqual(u.tree(dest.parent), after)

    def test_claude_project(self):
        self.exercise('claude-code', 'project')

    def test_claude_global(self):
        self.exercise('claude-code', 'global')

    def test_opencode_project(self):
        self.exercise('opencode', 'project')

    def test_opencode_global(self):
        self.exercise('opencode', 'global')

    def test_modified_core_refuses_dry_run_and_update(self):
        dest = self.prepare('claude-code', 'project')
        p = dest / 'sdd-spec/SKILL.md'
        p.write_text(p.read_text() + '\nlocal edit\n')
        before = u.tree(dest.parent)
        self.update('claude-code', 'project', '--dry-run', expected=2)
        self.update('claude-code', 'project', expected=2)
        self.assertEqual(u.tree(dest.parent), before)

    def test_backup_symlink_refuses_dry_run_and_update(self):
        dest = self.prepare('opencode', 'project')
        external = self.root / 'external'
        external.mkdir()
        (external / 'keep').write_text('preserve')
        link = dest.parent / 'modular-sdd-backups'
        link.symlink_to(external, target_is_directory=True)
        before = u.tree(dest)
        self.update('opencode', 'project', '--dry-run', expected=2)
        self.update('opencode', 'project', expected=2)
        self.assertEqual(u.tree(dest), before)
        self.assertTrue(link.is_symlink())
        self.assertEqual(u.tree(external), {'keep': b'preserve'})


class UpdateFromV0721(CandidateUpdate):
    previous = 'v0.7.21'


class UpdateFromLastStable(CandidateUpdate):
    previous = 'v0.7.22'


if __name__ == '__main__':
    unittest.main()
