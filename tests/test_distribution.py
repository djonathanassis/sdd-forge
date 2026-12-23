"""Offline package tests. Agent CLIs are deliberately stubbed; no LLM invoked."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT/'VERSION').read_text().strip()
SKILLS = ROOT/'skills'

class Distribution(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root/'home'; self.home.mkdir()
        self.bin = self.root/'bin'; self.bin.mkdir()
        self.project = self.root/'project'; self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), CLAUDE_CONFIG_DIR=str(self.home/'.claude'), XDG_CONFIG_HOME=str(self.home/'.config'), XDG_DATA_HOME=str(self.home/'.local/share'), PATH=str(self.bin)+os.pathsep+os.environ['PATH'])
        for name, version in [('claude','2.1.341'), ('opencode','2.4.4')]:
            path=self.bin/name
            path.write_text(f'#!/bin/sh\n[ "$1" = --version ] && {{ echo {version}; exit 0; }}\nexit 99\n'); path.chmod(0o755)
        (self.project/'AGENTS.md').write_text('## Modular SDD\nPerfil: Strict\n')

    def run_cmd(self, *cmd, expected=0):
        p=subprocess.run(cmd, cwd=ROOT, env=self.env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(p.returncode, expected, p.stdout)
        return p.stdout

    def install(self, agent='claude-code', *extra, expected=0, base=None):
        return self.run_cmd('bash', str((base or ROOT)/'install.sh'), '--agent', agent, '--project', str(self.project), '--core-only', *extra, expected=expected)

    def doctor(self, agent='claude-code', *extra, expected=0):
        return self.run_cmd('bash', str(SKILLS/'sdd-doctor/scripts/doctor.sh'), '--agent', agent, '--project', str(self.project), *extra, expected=expected)

    def installed(self, agent='claude-code'):
        return self.project/('.claude' if agent=='claude-code' else '.opencode')/'skills'

    def copy_old(self, version, agent='claude-code'):
        shutil.copytree(ROOT/'migration'/version, self.installed(agent))

    def test_release_headers_and_unmodified_architecture(self):
        files=list(SKILLS.glob('*/SKILL.md'))
        self.assertEqual(len(files),11)
        self.run_cmd(sys.executable, str(ROOT/'scripts/sync-version.py'), '--check')
        for p in files:
            s=p.read_text()
            self.assertIn(f'<!-- Modular SDD release: {VERSION} -->', s)
            self.assertIn('name: '+p.parent.name+'\n',s)
        for name in ('sdd-hld','sdd-lld','sdd-roadmap'):
            old=ROOT/'migration/v0.7.12'/name
            self.assertTrue((old/'SKILL.md').is_file(), f'snapshot histórico ausente: {name}')
            self.assertTrue((old/'templates'/f'{name[4:]}.md').is_file(), f'molde histórico ausente: {name}')
            for p in old.rglob('*'):
                if p.is_file():
                    new=SKILLS/name/p.relative_to(old)
                    if p.name=='SKILL.md':
                        strip=lambda s: re.sub(r'\nv?<!-- Modular SDD release: .*? -->\n','',re.sub(r'v0\.7\.\d+','VERSION',s))
                        if name == 'sdd-roadmap':
                            # A03 authorizes only routing, prerequisites, dependency/status
                            # checks, selection and approval. Other historical sections stay exact.
                            changed = {'# Roadmap de produto por entrevista', '## Antes de começar',
                                       '### Fases e priorização', '### Acompanhamento das funcionalidades',
                                       '### Seleção da próxima funcionalidade', '## Validar e gravar'}
                            def protected(text):
                                sections = re.split(r'(?=^#{1,3} )', strip(text), flags=re.M)
                                return [part for part in sections
                                        if part and part.splitlines()[0] not in changed]
                            self.assertEqual(protected(p.read_text()), protected(new.read_text()))
                        else:
                            self.assertEqual(strip(p.read_text()),strip(new.read_text()))
                    elif p.relative_to(old).as_posix() == {
                        'sdd-hld': 'templates/hld.md',
                        'sdd-lld': 'templates/lld.md',
                        'sdd-roadmap': 'templates/roadmap.md',
                    }[name]:
                        # v0.7.19 explicitly changes only these visual templates.
                        self.assertIn('Mermaid', new.read_text())
                    else: self.assertEqual(p.read_bytes(),new.read_bytes())

    def test_every_needed_file_reaches_the_commit(self):
        """Scripts used by the entry points and the newest tests; checked here because this file is already tracked."""
        needed = {'tests/test_egm_0721.py', 'tests/egm_normative_0721.txt', 'tests/test_roadmap_0722.py', 'tests/test_specification_0722.py', 'tests/test_task_decomposition_0722.py'}
        for entry in ('install.sh', 'update.sh'):
            needed |= set(re.findall(r'\$ROOT/(scripts/[\w.-]+)', (ROOT/entry).read_text()))
        self.assertIn('scripts/migrations.sh', needed)
        for name in sorted(needed):
            with self.subTest(name):
                self.assertTrue((ROOT/name).is_file(), 'ausente da distribuição')
                if (ROOT/'.git').exists():
                    index = subprocess.run(['git','-C',str(ROOT),'ls-files','-s','--',name],stdout=subprocess.PIPE,text=True).stdout
                    self.assertTrue(index, 'fora do próximo commit: git add')
                    # git add -N registers the empty blob, which a plain commit leaves out.
                    self.assertNotIn('e69de29bb2d1d6434b8b29ae775ad8c2e48c5391', index, 'conteúdo fora do índice: git add')

    def test_bash_syntax(self):
        for p in [ROOT/'install.sh', SKILLS/'sdd-doctor/scripts/doctor.sh']:
            self.run_cmd('bash','-n',str(p))

    def test_dry_run_no_files(self):
        out=self.install('claude-code','--dry-run')
        self.assertIn('Doctor: seria executado',out)
        self.assertFalse(self.installed().exists())

    def test_fresh_claude_idempotent(self):
        self.install()
        self.assertEqual(len(list(self.installed().glob('*/SKILL.md'))),11)
        self.assertIn('Já instalado: sdd-workflow',self.install())
        self.assertFalse((self.project/'.claude/modular-sdd-backups').exists())

    def test_fresh_opencode(self):
        self.install('opencode')
        self.assertEqual(len(list(self.installed('opencode').glob('*/SKILL.md'))),11)

    def test_migrate_0711(self):
        self.copy_old('v0.7.11'); self.install()
        backups=self.project/'.claude/modular-sdd-backups'
        # Some unchanged modules match both release snapshots; the installer uses the newest match.
        self.assertEqual(len(list(backups.glob('v0.7.1[12].*/*/SKILL.md'))),11)
        self.assertEqual(len(list(self.installed().glob('*/SKILL.md'))),11)

    def test_migrate_0712(self):
        self.copy_old('v0.7.12'); self.install()
        backups=self.project/'.claude/modular-sdd-backups'
        self.assertEqual(len(list(backups.glob('v0.7.12.*/*/SKILL.md'))),11)

    def test_local_modification_preserved(self):
        self.copy_old('v0.7.12')
        p=self.installed()/'sdd-spec/SKILL.md'; p.write_text(p.read_text()+'\nLOCAL\n')
        out=self.install(expected=2)
        self.assertIn('Conflito preservado',out)
        self.assertTrue(p.read_text().endswith('LOCAL\n'))

    def test_claude_other_agent_paths_ignored(self):
        self.install()
        for p in [self.home/'.agents/skills/sdd-spec', self.project/'.opencode/skills/sdd-spec']:
            p.mkdir(parents=True); (p/'SKILL.md').write_text('outro agente')
        out=self.doctor('claude-code','--core-only')
        self.assertNotIn('/.agents/skills/sdd-spec',out)
        self.assertNotIn('/.opencode/skills/sdd-spec',out)

    def test_doctor_version_and_collision(self):
        self.install()
        p=self.installed()/'sdd-spec/SKILL.md'; p.write_text(p.read_text().replace(f'release: {VERSION}', 'release: 0.7.1'))
        global_dir=self.home/'.claude/skills/sdd-spec'; global_dir.mkdir(parents=True)
        shutil.copy2(SKILLS/'sdd-spec/SKILL.md',global_dir/'SKILL.md')
        out=self.doctor('claude-code','--core-only',expected=2)
        self.assertIn('versão 0.7.1 diverge',out); self.assertIn('cópias candidatas com conteúdo divergente',out)

    def plugin(self, key, name, *, state=True, scope='user', project=None, version='0.1.1'):
        home=self.home/'.claude'; (home/'plugins').mkdir(parents=True,exist_ok=True)
        manifest=home/'plugins/installed_plugins.json'; settings=home/'settings.json'
        m=json.loads(manifest.read_text()) if manifest.exists() else {'version':2,'plugins':{}}
        s=json.loads(settings.read_text()) if settings.exists() else {'enabledPlugins':{}}
        path=home/'plugins/cache'/key.replace('@','_')/version/'skills'/name
        path.mkdir(parents=True,exist_ok=True); (path/'SKILL.md').write_text(f'---\nname: {name}\ndisable-model-invocation: true\n---\n')
        item={'scope':scope,'installPath':str(path.parents[1]),'version':version}
        if project: item['projectPath']=str(project)
        m['plugins'][key]=[item]; s['enabledPlugins'][key]=state
        manifest.write_text(json.dumps(m)); settings.write_text(json.dumps(s))

    def test_claude_plugin_inventory_manual_and_scope(self):
        self.install()
        self.plugin('egm@egm','egm-review')
        self.plugin('other@market','egm-review-loop',scope='project',project=self.root/'other')
        self.plugin('disabled@market','egm-brainstorm',state=False)
        out=self.doctor('claude-code','--no-matt',expected=2)
        self.assertIn('plugin egm@egm v0.1.1 (user, enabled-config)',out)
        self.assertIn('invocação manual exigida',out)
        self.assertIn('EGM consta habilitado na configuração',out)
        self.assertNotIn('other@market',out)
        self.assertIn('disabled-config',out)
        self.assertIn('não cache como prova de ativação',out)

    def test_project_setting_overrides_user_plugin(self):
        self.install(); self.plugin('egm@egm','egm-review')
        (self.project/'.claude/settings.local.json').write_text('{"enabledPlugins":{"egm@egm":false}}')
        out=self.doctor('claude-code','--no-matt',expected=2)
        self.assertIn('disabled-config',out); self.assertNotIn('EGM consta habilitado',out)

    def test_namespaced_plugin_copy_detected(self):
        self.install(); self.plugin('mattpocock-skills@market','tdd',version='1')
        p=self.installed()/'tdd'; p.mkdir(); (p/'SKILL.md').write_text('---\nname: tdd\n---\nlocal')
        out=self.doctor('claude-code','--core-only',expected=2)
        self.assertIn('cópia local e plugin mattpocock-skills@market diferentes',out)
        self.assertIn('não é colisão de nome comprovada',out)

    def test_global_install(self):
        out=self.run_cmd('bash',str(ROOT/'install.sh'),'--agent','claude-code','--global','--core-only')
        self.assertIn('0 erro(s), 0 aviso(s)',out)
        self.assertEqual(len(list((self.home/'.claude/skills').glob('*/SKILL.md'))),11)

    def test_symlink_preserved(self):
        self.installed().mkdir(parents=True)
        target=self.root/'user-skill'; target.mkdir(); (target/'SKILL.md').write_text('user content')
        p=self.installed()/'sdd-spec'; p.symlink_to(target, target_is_directory=True)
        self.install(expected=2)
        self.assertTrue(p.is_symlink()); self.assertEqual((target/'SKILL.md').read_text(),'user content')

    def test_doctor_corrupt_manifest_is_unknown(self):
        self.install()
        m=self.home/'.claude/plugins/installed_plugins.json'; m.parent.mkdir(parents=True); m.write_text('{invalid')
        out=self.doctor('claude-code','--no-matt',expected=2)
        self.assertIn('estado UNKNOWN',out); self.assertNotIn('EGM consta habilitado',out)

    def test_doctor_transient_state_informational(self):
        self.install()
        (self.project/'AGENTS.md').write_text('## Modular SDD\nEGM: nenhuma revisão executada\n')
        out=self.doctor('claude-code','--core-only')
        self.assertIn('afirmação de estado transitório',out)

    def test_doctor_no_missing_future_artifacts_error(self):
        self.install()
        out=self.doctor('claude-code','--core-only')
        self.assertIn('ainda não existe',out); self.assertIn('0 erro(s), 0 aviso(s)',out)
        self.assertFalse((self.project/'docs').exists())

if __name__=='__main__': unittest.main()
