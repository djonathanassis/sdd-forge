"""Static Light contract checks; behavior and savings need a real agent."""
import unittest
from test_distribution import SKILLS


class LightProportional(unittest.TestCase):
    def test_context_economy_preserves_exact_inventory(self):
        body = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        section = body.split('## Economia de contexto por fase', 1)[1].split('## Fluxo normal', 1)[0]
        for phrase in ('git status --short --untracked-files=normal',
                       'git check-ignore -v -- caminho',
                       'Não use `git status --ignored --untracked-files=all` por rotina',
                       'enumere os caminhos exatos não ignorados pertinentes',
                       'Não esconda alterações ativas',
                       'Inventário resumido não substitui hashes'):
            self.assertIn(phrase, section)

    def test_read_once_without_skipping_invocations_or_evidence(self):
        body = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        section = body.split('## Economia de contexto por fase', 1)[1].split('## Fluxo normal', 1)[0]
        for phrase in ('invoque efetivamente a skill dona', 'não releia SKILL.md por rotina',
                       'Leia evidencias.md integralmente antes do init',
                       'complete apenas o trecho faltante',
                       'Use read tipado para revisao/verificacao',
                       'não dispense referências obrigatórias',
                       'Consulte --help do subcomando apenas quando houver dúvida'):
            self.assertIn(phrase, section)

    def test_phase_reuse_retains_checks_and_final_verification(self):
        body = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        section = body.split('## Economia de contexto por fase', 1)[1].split('## Fluxo normal', 1)[0]
        for phrase in ('report --resume', 'report completo após a verificação final',
                       'journal, alvo, ferramental, diagnósticos',
                       'Preserve check antes do close', 'check atual antes da entrega/Git',
                       'nem pule bootstrap limpo ou verificação final após revisão',
                       'sem agrupar etapas ou reciclar recibos',
                       'Economia efetiva precisa ser medida'):
            self.assertIn(phrase, section)

    def test_new_session_after_substantial_setup_is_not_a_new_gate(self):
        setup = (SKILLS / 'sdd-setup/SKILL.md').read_text()
        self.assertIn('Após setup substancial, recomende começar a demanda em sessão nova', setup)
        self.assertIn('não reimporte transcript nem repita setup válido', setup)
        self.assertIn('registre se houve reinício real', setup)
        self.assertIn('Não interrompa tarefa em curso por rotina', setup)


if __name__ == '__main__':
    unittest.main()
