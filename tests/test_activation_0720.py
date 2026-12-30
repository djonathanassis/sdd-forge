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
