"""Textual routing checks; integration execution requires real agents."""
import unittest
from test_distribution import SKILLS


class IntegrationPolicy(unittest.TestCase):
    def test_capability_confirmation_reused(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('Reutilize a confirmação na mesma sessão', core)
        self.assertIn('Instalação e leitura não comprovam execução', core)
        self.assertIn('ela não constitui enforcement nem aprovação', core)

    def test_review_and_read_only_fallback(self):
        design = (SKILLS / 'sdd-workflow/references/revisao.md').read_text()
        analysis = (SKILLS / 'sdd-workflow/references/analise-estrutural.md').read_text()
        review = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        self.assertIn('confirmação dos Major/Blocker no alvo final', design)
        self.assertIn('não substitua por fragmentos', design)
        self.assertIn('Quando não houver modo somente leitura comprovado', analysis)
        self.assertIn('Não solicite invocação de refatoração ampla', analysis)
        self.assertIn('--standards-file', review)
        self.assertIn('--spec-file', review)
        self.assertIn('não comprova independência', review)
