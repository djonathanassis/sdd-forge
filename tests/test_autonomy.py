"""Offline policy contracts and migration, no model execution."""
import unittest
from test_distribution import ROOT, SKILLS
import test_reliability as previous
class AutonomyPolicy(unittest.TestCase):
    def check(self, relative, *phrases):
        body=(SKILLS/relative).read_text()
        if relative == 'sdd-workflow/SKILL.md':
            body += '\n' + '\n'.join(p.read_text() for p in sorted((SKILLS/'sdd-workflow/references').glob('*.md')))
        for phrase in phrases: self.assertIn(phrase,body,relative)
    def test_minimal_prompt_and_gates(self):
        self.check('sdd-workflow/SKILL.md','não precisa repetir Docker','Não dispense aprovação obrigatória de Standard/Strict','não invente aprovação dos seams')
    def test_git_unambiguous(self):
        for name in ('workflow','implement','setup'):
            self.check(f'sdd-{name}/SKILL.md','`continue`, `prosseguir`, `ok` ou silêncio','autorização Git')
    def test_release_loaded(self):
        self.check('sdd-workflow/SKILL.md','versão e origem efetivamente carregadas','não apenas VERSION no disco')
        self.check('sdd-doctor/SKILL.md','release da skill efetivamente carregada','UNKNOWN')
    def test_durable_instructions(self):
        self.check('sdd-setup/templates/agents-section.md','política de uso condicional','gravar pendência transitória','`README.md` (fonte dos comandos reais')
        self.check('sdd-setup/SKILL.md','sem frases transitórias')
    def test_isolated_bootstrap(self):
        self.check('sdd-setup/references/ambiente.md','repita o caminho completo documentado','sem dados do usuário','Não remova volumes nomeados/external','não amplie autorização para prune/down -v','não declare portabilidade')
        self.check('sdd-implement/references/verificacao.md','repita a primeira execução limpa completa','teste focalizado não substitui')
    def test_no_deps_conditional(self):
        self.check('sdd-setup/references/ambiente.md','--no-deps se precisar de banco')
        self.check('sdd-implement/SKILL.md','`--no-deps` somente se independentes')
    def test_scaffold_and_correction(self):
        self.check('sdd-implement/references/scaffolds.md','rotas e endpoints registrados (inclusive implícitos)','não importe instruções conflitantes')
        self.check('sdd-implement/references/revisao.md','comando com exit 0 não prova alteração')
    def test_sources_and_language(self):
        self.check('sdd-workflow/SKILL.md','Context7 se disponível','código-fonte instalado','Português por padrão','não alegue ter consultado fonte inacessível')
    def test_backlog(self):
        for i in range(1,23): self.assertIn(f'MEL-{i:03}',(ROOT/'BACKLOG.md').read_text())
        self.assertIn('TEST-05',(ROOT/'ROADMAP.md').read_text())
class AutonomyMigration(unittest.TestCase):
    setUp=previous.ReliabilityMigration.setUp
    run_cmd=previous.ReliabilityMigration.run_cmd
    install=previous.ReliabilityMigration.install
    installed=previous.ReliabilityMigration.installed
    copy_old=previous.ReliabilityMigration.copy_old
    def migrate(self,agent):
        self.copy_old('v0.7.16',agent); self.install(agent)
        target=self.installed(agent)
        for f in SKILLS.rglob('*'):
            if f.is_file(): self.assertEqual(f.read_bytes(),(target/f.relative_to(SKILLS)).read_bytes())
        archives=list((target.parent/'modular-sdd-backups').glob('v0.7.16.*/*/SKILL.md'))
        self.assertEqual(len(archives),11)
        for b in archives:
            old=ROOT/'migration/v0.7.16'/b.parent.name
            for f in old.rglob('*'):
                if f.is_file(): self.assertEqual(f.read_bytes(),(b.parent/f.relative_to(old)).read_bytes())
        self.install(agent)
        self.assertEqual(len(list((target.parent/'modular-sdd-backups').glob('v0.7.16.*/*/SKILL.md'))),11)
    def test_claude(self): self.migrate('claude-code')
    def test_opencode(self): self.migrate('opencode')
    def test_modified_preserved(self):
        self.copy_old('v0.7.16'); p=self.installed()/'sdd-workflow/SKILL.md'; p.write_text(p.read_text()+'\nLOCAL\n'); self.install(expected=2); self.assertTrue(p.read_text().endswith('LOCAL\n'))
