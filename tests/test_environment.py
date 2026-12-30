"""Offline environment policy and migration tests; Docker and agents are simulated."""
import unittest
import test_distribution as base
from test_distribution import ROOT, SKILLS

class EnvironmentPolicy(unittest.TestCase):
    def test_policy_stages(self):
        for name in ('sdd-setup','sdd-workflow','sdd-spec','sdd-plan-task','sdd-implement','sdd-doctor'):
            text=(SKILLS/name/'SKILL.md').read_text()
            self.assertIn('Docker',text,name)
            self.assertRegex(text,'container|docker compose run',name)
        self.assertIn('- Ambiente de desenvolvimento: Docker obrigatório.',(SKILLS/'sdd-setup/templates/agents-section.md').read_text())
        self.assertIn('G4 fica pendente',(SKILLS/'sdd-implement/references/verificacao.md').read_text())

    def test_proportional_layout(self):
        policy=(SKILLS/'sdd-setup/references/ambiente.md').read_text()
        for text in ('Estrutura nativa na raiz','Serviços declarados diretamente','backend/docker-compose.yml','frontend/docker-compose.yml','sem front-end','sem reorganizar automaticamente','compose.yaml'):
            self.assertIn(text,policy)

class DockerInventory(unittest.TestCase):
    setUp=base.Distribution.setUp
    run_cmd=base.Distribution.run_cmd
    install=base.Distribution.install
    doctor=base.Distribution.doctor
    installed=base.Distribution.installed
    copy_old=base.Distribution.copy_old

    def docker_stub(self, compose='2.24.0', cli_ok=True):
        script=self.bin/'docker'
        script.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "'+str(self.root/'docker-calls')+'"\n'
            + ('[ "$1" = --version ] && { echo Docker; exit 0; }\n' if cli_ok else '[ "$1" = --version ] && exit 1\n')
            + ('[ "$*" = "compose version --short" ] && { echo '+compose+'; exit 0; }\n' if compose else '')+'exit 99\n')
        script.chmod(0o755)

    def configured(self):
        (self.project/'AGENTS.md').write_text('## Modular SDD\n### Ambiente de desenvolvimento\n- Ambiente de desenvolvimento: Docker obrigatório.\n')

    def test_unconfigured_docker_unavailable(self):
        self.docker_stub(None,False); self.install()
        out=self.doctor('claude-code','--core-only')
        self.assertIn('[INFO] Docker CLI não respondeu',out)
        self.assertIn('pendência futura',out)

    def test_configured_docker_unavailable(self):
        self.docker_stub(None,False); self.configured(); self.install(expected=2)
        out=self.doctor('claude-code','--core-only',expected=2)
        self.assertIn('[WARN] Docker CLI não respondeu',out)
        self.assertIn('não use runtime no host',out)

    def test_compose_inventory_read_only(self):
        self.docker_stub(); self.configured()
        (self.project/'compose.yaml').write_text('services: {}\n')
        self.install('opencode'); out=self.doctor('opencode','--core-only')
        self.assertIn('[OK] Docker Compose: 2.24.0',out)
        self.assertIn('Compose raiz encontrado: compose.yaml',out)
        self.assertIn('Daemon, contexto local autorizado, include',out)
        self.assertEqual(set((self.root/'docker-calls').read_text().splitlines()),{'--version','compose version --short'})

    def test_compose_v1_and_conflicting_names(self):
        self.docker_stub('1.29.2'); self.configured()
        for name in ('compose.yaml','docker-compose.yml'):
            (self.project/name).write_text('services: {}\n')
        self.install(expected=2); out=self.doctor('claude-code','--core-only',expected=2)
        self.assertIn('[WARN] Docker Compose moderno não confirmado',out)
        self.assertIn('Múltiplos arquivos Compose',out)

    def test_migrate_0714_both_agents(self):
        for agent in ('claude-code','opencode'):
            with self.subTest(agent=agent):
                self.copy_old('v0.7.14',agent); self.install(agent)
                target=self.installed(agent)
                for file in SKILLS.rglob('*'):
                    if file.is_file(): self.assertEqual(file.read_bytes(),(target/file.relative_to(SKILLS)).read_bytes())
                archives=list((target.parent/'modular-sdd-backups').glob('v0.7.14.*/*/SKILL.md'))
                self.assertEqual(len(archives),11)
                for skill in archives:
                    original=ROOT/'migration/v0.7.14'/skill.parent.name
                    for file in original.rglob('*'):
                        if file.is_file(): self.assertEqual(file.read_bytes(),(skill.parent/file.relative_to(original)).read_bytes())
                self.install(agent)
                self.assertEqual(len(list((target.parent/'modular-sdd-backups').glob('v0.7.14.*/*/SKILL.md'))),11)

    def test_modified_0714_preserved(self):
        self.copy_old('v0.7.14')
        p=self.installed()/'sdd-setup/SKILL.md'; p.write_text(p.read_text()+'\nLOCAL\n')
        self.install(expected=2)
        self.assertTrue(p.read_text().endswith('LOCAL\n'))

if __name__=='__main__': unittest.main()
