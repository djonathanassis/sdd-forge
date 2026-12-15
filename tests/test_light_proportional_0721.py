"""Static Light contract checks; behavior and savings need a real agent."""
import unittest
from test_distribution import SKILLS


class LightProportional(unittest.TestCase):
    def test_plan_maps_ids_before_init(self):
        body = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        line = next(l for l in body.splitlines() if l.startswith('- Light: contexto'))
        for phrase in ('G0', 'ID estável', 'new/regression/environment/manual',
                       'evidência prevista', 'antes do init', 'mesmos IDs no journal',
                       'passos/fatias', 'registro no chat'):
            self.assertIn(phrase, line)

    def test_no_formal_artifacts_or_extra_skills_by_routine(self):
        body = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('não exige sdd-tasks ou sdd-plan-task separados', body)
        self.assertIn('quando houver decomposição/plano formal aplicável', body)
        self.assertIn('Não crie README, tracker, spec, roadmap ou configuração só para preencher etapas', body)
        self.assertIn('Não carregue skills opcionais nem consulte serviços externos sem dúvida concreta', body)

    def test_reuse_is_not_permission_to_skip_final_verification(self):
        body = (SKILLS / 'sdd-implement/references/evidencias.md').read_text()
        section = body.split('## Fluxo Light mínimo', 1)[1].split('## Fluxo normal', 1)[0]
        for phrase in ('Não simule scaffold ou read de scaffolds',
                       'Capture build/install iniciais reais com prepare',
                       'Não repita preflight já coberto', 'Não reutilize recibos',
                       'verificação final após revisão', 'bootstrap limpo aplicável',
                       'tdd para CA funcionais automatizáveis', 'code-review conforme contrato',
                       'journal privado, handoff, G4, Docker e autorizações Git'):
            self.assertIn(phrase, section)

    def test_clean_bootstrap_without_mandatory_readme(self):
        body = (SKILLS / 'sdd-implement/references/verificacao.md').read_text()
        self.assertIn('repita a primeira execução limpa completa', body)
        self.assertIn('plano/chat no Light sem README', body)
        self.assertIn('não crie README só para o bootstrap', body)
        self.assertIn('teste focalizado não substitui', body)


if __name__ == '__main__':
    unittest.main()
