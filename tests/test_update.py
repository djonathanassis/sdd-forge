"""Offline updater tests with simulated gh and installer; no external mutations."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import shutil
import tarfile
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('forge_update', Path(__file__).resolve().parents[1]/'scripts/update.py')
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)

def release(tag, pre=False, draft=False):
    return {'tag_name': tag, 'prerelease': pre, 'draft': draft}

def skills(root, version):
    for n in u.OWN:
        p = root/n
        p.mkdir(parents=True)
        (p/'SKILL.md').write_text(f'<!-- Modular SDD release: {version} -->\n{n}\n')

class Updater(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.pkg = self.root/'package'
        self.project = self.root/'project'
        self.dest = self.project/'.claude/skills'
        skills(self.pkg/'skills','0.7.18')
        skills(self.pkg/'migration/v0.7.17','0.7.17')
        skills(self.dest,'0.7.17')
        (self.pkg/'VERSION').write_text('0.7.18\n')
        (self.pkg/'DEPENDENCIES').touch()
        d = self.pkg/'skills/sdd-doctor/scripts'; d.mkdir(); (d/'doctor.sh').touch()
        (self.pkg/'install.sh').write_text('#!/bin/bash\nset -e\n[ "$1" = --agent ] && [ "$2" = claude-code ] && [ "$3" = --core-only ] && [ "$4" = --project ]\ncp -R skills/. "$5/.claude/skills/"\n')
        self.archive = self.root/'archive.tar.gz'
        with tarfile.open(self.archive,'w:gz') as t:
            t.add(self.pkg,arcname='repo-sha')
        self.bin = self.root/'bin'; self.bin.mkdir()
        gh = self.bin/'gh'
        gh.write_text('#!/bin/sh\ncase "$4" in\n*/releases*) printf \'[{"tag_name":"v0.7.18","draft":false,"prerelease":true}]\' ;;\n*/commits/*) printf \'{"sha":"'+'a'*40+'"}\' ;;\n*/tarball/*) cat "$TEST_ARCHIVE" ;;\n*) exit 1 ;;\nesac\n')
        gh.chmod(0o755)
        self.env = patch.dict(os.environ,{'PATH':str(self.bin)+os.pathsep+os.environ['PATH'],'TEST_ARCHIVE':str(self.archive)})
        self.env.start(); self.addCleanup(self.env.stop)
    def invoke(self,*extra):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return u.main(['--agent','claude-code','--project',str(self.project),*extra])
    def test_latest_numeric_stable(self):
        self.assertEqual(u.choose([release('v0.7.9'),release('v0.7.10'),release('v1.0.0',True),release('v2.0.0',False,True)])['tag_name'],'v0.7.10')
    def test_explicit_prerelease(self):
        self.assertEqual(u.choose([release('v0.7.18',True)],'0.7.18')['tag_name'],'v0.7.18')
    def test_no_stable(self):
        with self.assertRaises(u.UpdateError): u.choose([release('v0.7.18',True)])
    def test_prerelease_opt_in(self):
        self.assertEqual(u.choose([release('v0.7.18',True)],prerelease=True)['tag_name'],'v0.7.18')
    def test_check(self):
        self.assertEqual(self.invoke('--check','--prerelease'),0)
    def test_dry_run(self):
        before=u.tree(self.dest)
        self.assertEqual(self.invoke('--version','v0.7.18','--dry-run'),0)
        self.assertEqual(before,u.tree(self.dest))
    def test_modified_blocks_everything(self):
        f=self.dest/'sdd-spec/SKILL.md'; f.write_text(f.read_text()+'LOCAL')
        before=u.tree(self.dest)
        self.assertEqual(self.invoke('--version','v0.7.18'),2)
        self.assertEqual(before,u.tree(self.dest))
    def test_symlink_blocks(self):
        p=self.dest/'sdd-spec'; shutil.rmtree(p); p.symlink_to(self.pkg/'skills/sdd-spec')
        self.assertEqual(self.invoke('--version','v0.7.18'),2)
        self.assertTrue(p.is_symlink())
    def test_downgrade_blocks(self):
        f=self.dest/'sdd-spec/SKILL.md'; f.write_text('<!-- Modular SDD release: 0.7.19 -->\n')
        self.assertEqual(self.invoke('--version','v0.7.18'),2)
    def test_update_and_idempotence(self):
        self.assertEqual(self.invoke('--version','v0.7.18'),0)
        self.assertEqual(u.tree(self.dest),u.tree(self.pkg/'skills'))
        self.assertEqual(self.invoke('--version','v0.7.18'),0)
    def test_archive_traversal(self):
        bad=self.root/'bad.tar.gz'
        with tarfile.open(bad,'w:gz') as t:
            i=tarfile.TarInfo('repo/../../escape'); i.size=1; t.addfile(i,io.BytesIO(b'x'))
        with self.assertRaises(u.UpdateError): u.extract(bad,self.root/'extracted')
    def test_version_mismatch(self):
        with self.assertRaises(u.UpdateError): u.validate(self.pkg,'v0.7.19')
    def test_global_opencode(self):
        with patch.dict(os.environ,{'XDG_CONFIG_HOME':str(self.root/'cfg')}):
            a=type('Args',(),{'project':None,'agent':'opencode'})()
            self.assertEqual(u.destination(a),self.root/'cfg/opencode/skills')
    def test_legacy_two_component_snapshot(self):
        snapshot = self.pkg/'migration/v0.7.17'
        snapshot.rename(snapshot.parent/'v0.7')
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertTrue(u.preflight(self.pkg,self.dest,'v0.7.18'))
    def test_future_snapshot_cannot_authorize_migration(self):
        snapshot = self.pkg/'migration/v0.7.17'
        snapshot.rename(snapshot.parent/'v0.7.19')
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(u.preflight(self.pkg,self.dest,'v0.7.18'))
    def test_unknown_snapshot_blocks(self):
        shutil.rmtree(self.pkg/'migration')
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(u.preflight(self.pkg,self.dest,'v0.7.18'))

if __name__=='__main__': unittest.main()
