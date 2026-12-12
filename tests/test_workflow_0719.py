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
