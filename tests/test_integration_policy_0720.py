"""Textual routing checks; integration execution requires real agents."""
import unittest
from test_distribution import SKILLS


class IntegrationPolicy(unittest.TestCase):
    def test_review_and_read_only_fallback(self):
        design = (SKILLS / 'sdd-workflow/references/revisao.md').read_text()
        analysis = (SKILLS / 'sdd-workflow/references/analise-estrutural.md').read_text()
        self.assertIn('confirmação dos Major/Blocker no alvo final', design)
        self.assertIn('não substitua por fragmentos', design)
        self.assertIn('Quando não houver modo somente leitura comprovado', analysis)
        self.assertIn('Não solicite invocação de refatoração ampla', analysis)
