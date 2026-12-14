"""Textual release contracts and offline migration; not agent behavior tests."""
import unittest
import test_distribution as base
from test_distribution import ROOT, SKILLS

class ReliabilityPolicy(unittest.TestCase):
    def check(self, relative, phrases):
        text=(SKILLS/relative).read_text()
        if relative == 'sdd-workflow/SKILL.md':
            text += '\n' + '\n'.join(p.read_text() for p in sorted((SKILLS/'sdd-workflow/references').glob('*.md')))
        for phrase in phrases:
            self.assertIn(phrase,text,relative)

    def test_g2_final_evidence(self):
        self.check('sdd-workflow/SKILL.md',('alvo final','Major/Blocker resolvidos na versão final','autor não é confirmação independente','revalide G1','G2 permanece pendente e não decomponha tarefas Strict','única checagem focalizada'))

    def test_proportional_egm_exit(self):
        self.check('sdd-workflow/SKILL.md',('Resolve findings with agent','Pause Review','Um Stage 8 limpo não resolve Majors do Stage 7','preserve relatórios e registre o desvio'))

    def test_capability_evidence(self):
        self.check('sdd-doctor/SKILL.md',('CONFIRMADO, NÃO SUPORTADO e NÃO VERIFICADO','docs/claude.md','busca inconclusiva','O script estático não certifica'))
        self.check('sdd-setup/references/integracoes.md',('NÃO VERIFICADO','docs/claude.md','procedimento de evidência do sdd-doctor'))

    def test_matt_handoff(self):
        self.check('sdd-setup/references/integracoes.md',('Handoff de preparação incompleta','não bloqueia descoberta/spec','entrada explícita equivalente oficialmente aceita'))
        self.check('sdd-workflow/SKILL.md',('configuração incompleta não impede etapas independentes','Não declare Matt configurado apenas por ter as skills disponíveis','retome somente a parte faltante'))

    def test_written_literals(self):
        self.check('sdd-spec/references/contratos-e-testes.md',('releia o arquivo real após a gravação','escapes Unicode literais','caracteres/bytes','conteúdo decodificado de escape textual'))
        self.check('sdd-spec/references/criar.md',('conferência do documento gravado',))
        self.check('sdd-spec/references/atualizar.md',('Releia o documento gravado',))

    def test_scaffold_conflict(self):
        self.check('sdd-implement/references/scaffolds.md',('leia novos AGENTS.md, CLAUDE.md','autorização explícita para alteração/remoção de instruções','Preserve instruções preexistentes'))
        self.check('sdd-implement/references/verificacao.md',('Não considere G4 atendido com conflito material de instruções pendente',))

    def test_temporary_artifacts(self):
        self.check('sdd-implement/references/scaffolds.md',('diretórios temporários isolados','artefatos comprovadamente criados pela execução atual','se houver dúvida, preserve','não os inclua no commit sem autorização','preservando serviços preexistentes'))

    def test_backlog_and_roadmap(self):
        for i in range(1,9): self.assertIn(f'MEL-{i:03}',(ROOT/'BACKLOG.md').read_text())
        self.assertIn('Parcial; revisão ampla pendente',(ROOT/'BACKLOG.md').read_text())
        self.assertIn('Brownfield Standard',(ROOT/'ROADMAP.md').read_text())
        self.check('sdd-setup/references/integracoes.md',('reutilize as respostas e o contrato da seção 3, sem duplicá-los',))

class ReliabilityMigration(unittest.TestCase):
    setUp=base.Distribution.setUp
    run_cmd=base.Distribution.run_cmd
    install=base.Distribution.install
    installed=base.Distribution.installed
    copy_old=base.Distribution.copy_old

    def migrate(self, agent):
        self.copy_old('v0.7.15',agent); self.install(agent)
        target=self.installed(agent)
        for f in SKILLS.rglob('*'):
            if f.is_file(): self.assertEqual(f.read_bytes(),(target/f.relative_to(SKILLS)).read_bytes())
        backups=list((target.parent/'modular-sdd-backups').glob('v0.7.15.*/*/SKILL.md'))
        self.assertEqual(len(backups),11)
        for b in backups:
            old=ROOT/'migration/v0.7.15'/b.parent.name
            for f in old.rglob('*'):
                if f.is_file(): self.assertEqual(f.read_bytes(),(b.parent/f.relative_to(old)).read_bytes())
        self.install(agent)
        self.assertEqual(len(list((target.parent/'modular-sdd-backups').glob('v0.7.15.*/*/SKILL.md'))),11)

    def test_migration_claude(self): self.migrate('claude-code')
    def test_migration_opencode(self): self.migrate('opencode')
    def test_modified_0715_preserved(self):
        self.copy_old('v0.7.15')
        p=self.installed()/'sdd-workflow/SKILL.md'; p.write_text(p.read_text()+'\nLOCAL\n')
        self.install(expected=2)
        self.assertTrue(p.read_text().endswith('LOCAL\n'))
