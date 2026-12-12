"""Offline policy contracts; not proof of agent execution."""
import unittest
from test_distribution import ROOT, SKILLS
import test_distribution as baseline

class WorkflowPolicy(unittest.TestCase):
    def test_selective_references(self):
        root = SKILLS / 'sdd-workflow'
        core = (root / 'SKILL.md').read_text()
        for name in ('analise-estrutural.md', 'revisao.md', 'artefatos.md'):
            self.assertIn('references/' + name, core)
            self.assertTrue((root / 'references' / name).is_file())
        self.assertLess((root / 'SKILL.md').stat().st_size, (ROOT / 'migration/v0.7.18/sdd-workflow/SKILL.md').stat().st_size)

    def test_ponytail_compatibility(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        setup = (SKILLS / 'sdd-setup/references/integracoes.md').read_text()
        for phrase in ('Ponytail', 'inclusive por hook', 'Simplifique a solução, não os controles obrigatórios do SDD', 'ausência de Ponytail não bloqueia'):
            self.assertIn(phrase, workflow)
        for phrase in ('Aplique Ponytail quando presente e compatível', 'Não use simplificação para omitir TDD aplicável', 'Não trate um hook como execução de skill'):
            self.assertIn(phrase, implement)
        self.assertIn('não altere hooks/configuração sem autorização', setup)

    def test_light_handoff_and_completion(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        for phrase in ('Invoque efetivamente `sdd-implement` antes da primeira alteração de implementação', 'inclusive bootstrap/scaffold, em todos os perfis', 'Use ticket existente ou registro no chat', 'Dispensa de revisão independente de design não dispensa revisão de código aplicável', 'validação pendente, nunca conclusão'):
            self.assertIn(phrase, workflow)
        self.assertIn('registro no chat, apresentado antes de codificar', implement)

    def test_brownfield_and_fallback(self):
        body = (SKILLS / 'sdd-workflow/references/analise-estrutural.md').read_text()
        for phrase in ('Capacidade obrigatória', 'somente leitura', 'untangle-codebase', 'disable-model-invocation: true', 'procedimento nativo', 'Hidden Links', 'Needless Links', 'Surplus', 'G0 pendente'):
            self.assertIn(phrase, body)

    def test_review_and_resume(self):
        body = (SKILLS / 'sdd-workflow/references/revisao.md').read_text()
        for phrase in ('Um único `review.md` permanente', 'diretório temporário exclusivo', 'checkpoint', 'preserve relatórios', 'autor não é confirmação independente', 'única revisão independente focalizada'):
            self.assertIn(phrase.lower(), body.lower())
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('prepare o plano da próxima tarefa elegível', core)
        self.assertIn('não a implemente antes de G3', core)

    def test_module_references_and_canonical_review(self):
        for skill, names in (
            ('sdd-spec', ('contratos-e-testes.md',)),
            ('sdd-implement', ('scaffolds.md', 'revisao.md')),
            ('sdd-setup', ('integracoes.md',)),
        ):
            root = SKILLS / skill
            core = (root / 'SKILL.md').read_text()
            for name in names:
                self.assertIn('references/' + name, core)
                self.assertTrue((root / 'references' / name).is_file())
            self.assertLess((root / 'SKILL.md').stat().st_size,
                            (ROOT / 'migration/v0.7.18' / skill / 'SKILL.md').stat().st_size)
        setup = (SKILLS / 'sdd-setup/references/integracoes.md').read_text()
        self.assertIn('diretório temporário exclusivo', setup)
        self.assertIn('único review.md', setup)
        self.assertNotIn('docs/features/<feature>/review/', setup)

class Migration0718(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed
    copy_old = baseline.Distribution.copy_old

    def test_update_both_agents(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                self.copy_old('v0.7.18', agent)
                self.install(agent)
                dest = self.installed(agent)
                for p in SKILLS.rglob('*'):
                    if p.is_file():
                        self.assertEqual(p.read_bytes(), (dest / p.relative_to(SKILLS)).read_bytes())
                backups = list((dest.parent / 'modular-sdd-backups').glob('v0.7.18.*/*/SKILL.md'))
                self.assertEqual(len(backups), 11)
                for b in backups:
                    for p in (ROOT / 'migration/v0.7.18' / b.parent.name).rglob('*'):
                        if p.is_file():
                            self.assertEqual(p.read_bytes(), (b.parent / p.relative_to(ROOT / 'migration/v0.7.18' / b.parent.name)).read_bytes())
                self.install(agent)
                self.assertEqual(len(list((dest.parent / 'modular-sdd-backups').glob('v0.7.18.*/*/SKILL.md'))), 11)
