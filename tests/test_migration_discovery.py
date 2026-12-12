"""Offline tests of snapshot discovery; no model, Docker or network."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT/'scripts/migrations.sh'


class MigrationDiscovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dest = self.root/'installed'
        self.dest.mkdir()
        self.migration = self.root/'migration'
        self.migration.mkdir()
        self.env = dict(os.environ, ROOT=str(self.root), DEST=str(self.dest), RELEASE='0.7.18')

    def run_helper(self, code):
        return subprocess.check_output(['bash', '-eu', '-o', 'pipefail', '-c', 'source "$1"; '+code, 'test', str(HELPER)], env=self.env, text=True).splitlines()

    def snapshot(self, label, text='old'):
        p = self.migration/label/'sdd-spec'
        p.mkdir(parents=True)
        (p/'SKILL.md').write_text(text)
        return p

    def installed(self, text):
        p = self.dest/'sdd-spec'
        p.mkdir()
        (p/'SKILL.md').write_text(text)
        q = self.root/'skills/sdd-spec'
        q.mkdir(parents=True)
        (q/'SKILL.md').write_text('new')
        return p

    def migrate(self):
        return self.run_helper('upgrade_known(){ if diff -qr "$ROOT/migration/$2/$1" "$DEST/$1" >/dev/null 2>&1; then echo "$2"; mv "$DEST/$1" "$ROOT/archived"; fi; }; migrate_skill sdd-spec')

    def test_numeric_order_variants_and_legacy(self):
        for v in ['v0.7.9','v0.7.10','v0.7.13-claude','v0.7.13-codex','v0.7.17','v0.7','v0.6','v0.7.18','v0.8.0','v1.0.0','v0.7.017','vbad']:
            self.snapshot(v)
        self.assertEqual(self.run_helper('migration_candidates'), ['v0.7.17','v0.7.13-codex','v0.7.13-claude','v0.7.10','v0.7.9','v0.7'])

    def test_future_release_discovered_without_code_change(self):
        self.env['RELEASE'] = '1.0.0'
        for v in ['v0.7.17','v0.8.0','v0.10.0','v1.0.0','v1.1.0']:
            self.snapshot(v)
        self.assertEqual(self.run_helper('migration_candidates'), ['v0.10.0','v0.8.0','v0.7.17'])

    def test_newest_exact_match_archived(self):
        self.snapshot('v0.7.16'); self.snapshot('v0.7.17'); self.installed('old')
        self.assertEqual(self.migrate(), ['v0.7.17'])
        self.assertEqual((self.root/'archived/SKILL.md').read_text(), 'old')

    def test_modified_preserved(self):
        self.snapshot('v0.7.17'); p = self.installed('local')
        self.assertEqual(self.migrate(), [])
        self.assertEqual((p/'SKILL.md').read_text(), 'local')

    def test_current_content_not_archived(self):
        self.snapshot('v0.7.17', 'new'); p = self.installed('new')
        self.assertEqual(self.migrate(), [])
        self.assertTrue(p.is_dir())

    def test_symlink_preserved(self):
        snapshot = self.snapshot('v0.7.17'); p = self.installed('old')
        shutil.rmtree(p); p.symlink_to(snapshot, target_is_directory=True)
        self.assertEqual(self.migrate(), [])
        self.assertTrue(p.is_symlink())

    def test_nested_symlink_preserved(self):
        snapshot = self.snapshot('v0.7.17'); p = self.installed('old')
        (p/'link').symlink_to(snapshot/'SKILL.md')
        self.assertEqual(self.migrate(), [])
        self.assertTrue((p/'link').is_symlink())

    def test_snapshot_symlink_ignored(self):
        p = self.snapshot('v0.7.16')
        (self.migration/'v0.7.17').symlink_to(p.parent, target_is_directory=True)
        self.assertEqual(self.run_helper('migration_candidates'), ['v0.7.16'])


if __name__ == '__main__':
    unittest.main()
