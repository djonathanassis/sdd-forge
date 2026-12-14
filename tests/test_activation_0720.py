"""Persistent routing contracts; real tool invocation needs behavioral validation."""
import unittest
from test_distribution import SKILLS


class ActivationPolicy(unittest.TestCase):
    def test_setup_records_entry_and_review_delegation(self):
        setup = (SKILLS / 'sdd-setup/SKILL.md').read_text()
        template = (SKILLS / 'sdd-setup/templates/agents-section.md').read_text()
        for phrase in ('Entrada obrigatória de mudanças', 'invoque `sdd-workflow`',
                       'Consultas somente leitura e setup solicitado não exigem',
                       'política confirmada pelo usuário', 'Não conceda permissões de ferramenta'):
            self.assertIn(phrase, template)
        self.assertIn('A aprovação deve constar do diff real', setup)
        self.assertIn('Não altere permissões de ferramentas', setup)

    def test_workflow_routes_and_review_respects_permission(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        review = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        for phrase in ('invoque antes de editar', 'mesmo sem pedido explícito',
                       'não aguarde pedido separado de revisão',
                       'solicite a ação necessária sem dispensar o gate'):
            self.assertIn(phrase, core)
        self.assertIn('Invoque revisores obrigatórios no escopo autorizado', implement)
        self.assertIn('nunca contorne permissões', review)

    def test_handoff_preserves_blocked_rounds(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        for phrase in ('confronte review.rounds com os pareceres originais',
                       'cada rodada BLOCKED, resolução e nova rodada PASS',
                       'mantenha G4 pendente até esclarecer'):
            self.assertIn(phrase, core)
