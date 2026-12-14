"""Installer preflight: a known conflict cannot partially migrate the core."""
from pathlib import Path
import unittest
import test_distribution as baseline


class InstallPreflight(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed
    copy_old = baseline.Distribution.copy_old

    def snapshot(self, path):
        return {p.relative_to(path).as_posix(): p.read_bytes()
                for p in path.rglob('*') if p.is_file() and not p.is_symlink()}

    def test_existing_local_conflict_blocks_all_migration(self):
        self.copy_old('v0.7.18')
        path = self.installed() / 'sdd-spec/SKILL.md'
        path.write_text(path.read_text() + '\nlocal edit\n')
        before = self.snapshot(self.installed())
        out = self.install(expected=2)
        self.assertIn('Conflito preservado', out)
        self.assertIn('Núcleo bloqueado antes', out)
        self.assertNotIn('Conflito preservado: ' + str(self.installed() / 'sdd-workflow'), out)
        self.assertEqual(self.snapshot(self.installed()), before)
        self.assertFalse((self.installed().parent / 'modular-sdd-backups').exists())

    def test_candidate_migrates_0719_and_keeps_backups(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                self.copy_old('v0.7.19', agent)
                target = self.installed(agent)
                old = self.snapshot(target)
                self.install(agent)
                self.assertEqual(self.snapshot(target), self.snapshot(baseline.SKILLS))
                backups = target.parent / 'modular-sdd-backups'
                archived = {p.parent.name + '/' + f.relative_to(p.parent).as_posix(): f.read_bytes()
                            for p in backups.glob('v0.7.19.*/*/SKILL.md')
                            for f in p.parent.rglob('*') if f.is_file()}
                self.assertEqual(archived, old)
                self.assertEqual(len(list(backups.glob('v0.7.19.*/*/SKILL.md'))), 11)
                self.install(agent)
                self.assertEqual(len(list(backups.glob('v0.7.19.*/*/SKILL.md'))), 11)

    def test_0719_conflict_preserves_entire_set(self):
        self.copy_old('v0.7.19')
        path = self.installed() / 'sdd-workflow/SKILL.md'
        path.write_text(path.read_text() + '\nlocal edit\n')
        before = self.snapshot(self.installed())
        self.install(expected=2)
        self.assertEqual(self.snapshot(self.installed()), before)
        self.assertFalse((self.installed().parent / 'modular-sdd-backups').exists())

    def test_symlink_conflict_blocks_new_modules(self):
        self.installed().mkdir(parents=True)
        external = self.root / 'external'
        external.mkdir()
        (external / 'SKILL.md').write_text('user skill')
        link = self.installed() / 'sdd-spec'
        link.symlink_to(external, target_is_directory=True)
        self.install(expected=2)
        self.assertEqual(list(self.installed().iterdir()), [link])
        self.assertTrue(link.is_symlink())
        self.assertEqual((external / 'SKILL.md').read_text(), 'user skill')

    def test_symlink_install_destination_blocks_before_writing(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                external = self.root / ('external-skills-' + agent)
                external.mkdir()
                (external / 'keep.txt').write_text('preserve')
                target = self.installed(agent)
                target.parent.mkdir()
                target.symlink_to(external, target_is_directory=True)
                before = self.snapshot(external)
                out = self.install(agent, expected=2)
                self.assertIn('Destino é symlink', out)
                self.assertTrue(target.is_symlink())
                self.assertEqual(self.snapshot(external), before)

    def test_symlink_configuration_base_blocks_before_writing(self):
        external = self.root / 'external-config'
        external.mkdir()
        (external / 'keep.txt').write_text('preserve')
        base = self.installed().parent
        base.symlink_to(external, target_is_directory=True)
        before = self.snapshot(external)
        out = self.install(expected=2)
        self.assertIn('Destino é symlink', out)
        self.assertTrue(base.is_symlink())
        self.assertEqual(self.snapshot(external), before)
        self.assertFalse((external / 'skills').exists())

    def test_global_symlink_with_trailing_components(self):
        external = self.root / 'redirected-config'
        external.mkdir()
        link = self.home / '.claude'
        link.symlink_to(external, target_is_directory=True)
        for suffix in ('/', '//', '/.', '/.//'):
            with self.subTest(suffix=suffix):
                self.env['CLAUDE_CONFIG_DIR'] = str(link) + suffix
                out = self.run_cmd('bash', str(baseline.ROOT / 'install.sh'),
                                   '--agent', 'claude-code', '--global', '--core-only', expected=2)
                self.assertIn('Destino é symlink', out)
                self.assertEqual(list(external.iterdir()), [])
                self.assertTrue(link.is_symlink())

    def test_backup_symlink_blocks_migration(self):
        self.copy_old('v0.7.19')
        external = self.root / 'external-backups'
        external.mkdir()
        backups = self.installed().parent / 'modular-sdd-backups'
        backups.symlink_to(external, target_is_directory=True)
        before = self.snapshot(self.installed())
        out = self.install(expected=2)
        self.assertIn('Destino é symlink', out)
        self.assertEqual(self.snapshot(self.installed()), before)
        self.assertEqual(list(external.iterdir()), [])
        self.assertTrue(backups.is_symlink())

    def test_dry_run_reports_conflicts_without_changes(self):
        self.copy_old('v0.7.19')
        (self.installed() / 'sdd-spec' / '.DS_Store').write_bytes(b'Finder metadata')
        before = self.snapshot(self.installed())
        out = self.install('claude-code', '--dry-run', expected=2)
        self.assertIn('Conflito preservado', out)
        self.assertEqual(self.snapshot(self.installed()), before)
        self.assertFalse((self.installed().parent / 'modular-sdd-backups').exists())

    def test_unknown_legacy_design_blocks_before_install(self):
        legacy = self.installed() / 'sdd-design'
        legacy.mkdir(parents=True)
        (legacy / 'SKILL.md').write_text('unknown legacy')
        out = self.install(expected=2)
        self.assertIn(str(legacy), out)
        self.assertEqual(list(self.installed().iterdir()), [legacy])


if __name__ == '__main__':
    unittest.main()
