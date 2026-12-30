"""A07: policy, real checker controls and distribution; not agent-behavior proof."""
import json
import sys
import unittest

import test_distribution as distribution
import test_review_interrupted_0721 as interrupted

SKILLS = distribution.SKILLS


class QualityPolicy(unittest.TestCase):
    def setUp(self):
        self.implementation = (SKILLS / "sdd-implement/SKILL.md").read_text()
        self.review = (SKILLS / "sdd-implement/references/revisao.md").read_text()
        self.verify = (SKILLS / "sdd-implement/references/verificacao.md").read_text()
        self.workflow = (SKILLS / "sdd-workflow/SKILL.md").read_text()

    def has(self, body, *terms):
        for term in terms:
            with self.subTest(term=term):
                self.assertIn(term.casefold(), body.casefold())

    def test_ca01_coverage_and_regression_before_review(self):
        self.has(self.implementation, "pré-checagem de qualidade", "antes de review-start")
        self.has(self.review, "## Pré-checagem de qualidade", "requisito → CA → cenário/prova",
                 "teste previsto não é teste executado", "antes de review-start",
                 "não antecipe a leitura de verificacao", "exigível nesta fase",
                 "provas previstas para bootstrap limpo ou verificação final permanecem pendentes")

    def test_ca02_stack_selection_and_existing_authority(self):
        self.has(self.review, "por aplicação/serviço afetado", "arquivos de dependências",
                 "AGENTS.md", "README", "CI", "plano aprovado",
                 "não invente comandos", "não instale ferramentas", "sem fallback nativo")

    def test_ca03_proportional_standards(self):
        self.has(self.review, "SOLID", "Clean Code", "KISS", "DRY", "YAGNI",
                 "Design Patterns", "quando fizerem sentido", "segurança",
                 "não imponha métrica de cobertura", "não amplie o escopo")

    def test_ca04_evidence_not_just_exit_or_counts(self):
        self.has(self.review, "zero testes", "testes ignorados", "marcador esperado",
                 "exit bruto", "variação da contagem", "não execute novamente apenas para igualar")
        self.has(self.verify, "zero testes", "testes ignorados", "recibo sem prova",
                 "verificação obrigatória sem prova mantém G4 pendente")

    def test_ca05_two_axes_and_barrier_unchanged(self):
        self.has(self.review, "dois subagentes distintos, novos", "entradas neutras",
                 "retornos originais integrais", "aguardar ambos",
                 "nenhuma edição do alvo", "verify, handoff ou G4",
                 "sem reciclar pareceres da rodada interrompida")
        self.has(self.review, "critérios de qualidade e comandos aplicáveis",
                 "o próprio revisor", "não declare aprovação")

    def test_ca06_corrections_and_manual_or_optional_findings(self):
        self.has(self.review, "achado obrigatório não vira sugestão", "sem Red fabricado",
                 "reinvoque os dois eixos", "sugestões opcionais", "sem editar o alvo")

    def test_i6_r8_no_round_or_command_without_a_reason(self):
        evidence = (SKILLS / "sdd-implement/references/evidencias.md").read_text()
        self.has(self.review, "sugestão opcional não abre nova rodada")
        self.has(self.verify, "no bootstrap, rode só o que instala e sobe a aplicação", "uma vez, no verify")
        self.has(evidence, "um `change` por fatia", "`--structural --path ARQUIVO --ref", "não aceita `--ca`")
        cases = (SKILLS / "sdd-implement/references/evidencias-casos.md").read_text()
        example = cases.split('python3 "$S" bootstrap "$J" --clean-copy', 1)[1].split("```", 1)[0]
        self.assertNotIn("suíte", example)
        self.has(evidence, "se o teste também já estava na pasta", "se for só um documento")

    def test_ca07_final_checks_after_review_and_current_target(self):
        self.has(self.verify, "após ambos os eixos", "comandos completos",
                 "mesmo alvo", "eventos verify", "não reutilize preflight como verify",
                 "não repita preflight separado", "sem daemon/Compose")
        self.has(self.implementation, "Após revisão, obtenha `references/verificacao.md`")

    def test_ca08_handoff_and_canonical_evidence(self):
        self.has(self.verify, "task.md", "journal privado", "não crie relatório permanente",
                 "não declare conclusão aqui")
        self.has(self.workflow, "A07", "A08", "não solicite commit nem avance",
                 "lacuna obrigatória não vira sugestão")
        self.has(self.implementation, "Core-only usa procedimento nativo",
                 "Ponytail", "Untangle", "Só o workflow registra G4")


class UnchangedCheckerBoundary(unittest.TestCase):
    # Synthetic commands and reviewer texts: no real test suite or review took place.
    setUp = interrupted.ReviewInterrupted.setUp
    call = interrupted.ReviewInterrupted.call
    result = interrupted.ReviewInterrupted.result

    def test_open_review_refuses_verify_even_with_exit_zero_command(self):
        before = self.journal.read_bytes()
        self.call("verify", "--ref", "unexecuted fixture", "--", sys.executable,
                  "-c", "raise SystemExit(0)", expected=2)
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertIsNotNone(json.loads(self.call("report", expected=1))["review"]["open_target"])

    def test_exit_zero_no_tests_is_not_semantically_checked(self):
        # The current checker verifies causal evidence, not framework output.
        # A07 explicitly forbids treating this result as a passed required suite.
        self.b.write_text("Synthetic Spec report\nSDD-REVIEW: PASS\n")
        self.result()
        self.call("read", "--name", "verificacao", "--ref", "read")
        self.call("verify", "--ref", "synthetic zero tests", "--", sys.executable,
                  "-c", "print('Ran 0 tests'); print('OK')")
        report = json.loads(self.call("report", expected=1))
        self.assertIsNotNone(report["review"]["reviewed_target"])
        self.assertEqual(report["g4"], "PENDENTE")
        self.assertIn("zero testes", (SKILLS / "sdd-implement/references/verificacao.md").read_text())


class CoreOnlyQualityDistribution(unittest.TestCase):
    setUp = distribution.Distribution.setUp
    run_cmd = distribution.Distribution.run_cmd
    install = distribution.Distribution.install
    installed = distribution.Distribution.installed

    def test_both_agents_keep_core_and_exact_quality_references(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for name in ("sdd-implement/SKILL.md", "sdd-implement/references/revisao.md",
                             "sdd-implement/references/verificacao.md",
                             "sdd-workflow/SKILL.md"):
                    self.assertEqual((dest / name).read_bytes(), (SKILLS / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
