"""A06: contract, real structural-checker fixtures and core-only distribution."""
import subprocess
import sys
import unittest
import test_distribution as distribution
import test_task_decomposition_0722 as decomposition

ROOT = decomposition.ROOT
SKILLS = decomposition.SKILLS
PLAN = SKILLS / "sdd-plan-task"


class PlanningPolicy(unittest.TestCase):
    def setUp(self):
        self.plan = (PLAN / "SKILL.md").read_text()
        self.create = (PLAN / "references/planejar.md").read_text()
        self.update = (PLAN / "references/revisar-atualizar.md").read_text()
        self.template = (PLAN / "templates/plan.md").read_text()
        self.workflow = (SKILLS / "sdd-workflow/SKILL.md").read_text()
        self.structure = (SKILLS / "sdd-workflow/references/validacao-estrutural.md").read_text()
        self.implement = (SKILLS / "sdd-implement/SKILL.md").read_text()
        self.evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))

    def check(self, content, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.casefold(), content.casefold())

    def test_ca01_direct_entry_and_selected_identity(self):
        self.check(self.plan, "pedido direto", "retome sdd-workflow", "somente leitura",
                   "mesmo ID da tarefa selecionada", "fonte canônica")
        self.check(self.create, "título, link e caminho", "tarefa selecionada")

    def test_ca02_only_eligible_after_current_dependencies(self):
        self.check(self.plan, "predecessoras concluídas com evidências",
                   "bloqueios externos resolvidos", "condição de entrega",
                   "decomposição aprovada")
        self.check(self.create, "não crie plano nem altere status", "rascunho condicional")

    def test_ca03_individual_plan_on_demand(self):
        self.check(self.plan, "Planeje somente a tarefa escolhida e elegível",
                   "tasks/<id>-<slug>/plan.md", "não crie planos vazios",
                   "reutilize plano aprovado vigente")
        self.check(self.update, "mesma localização do plano")

    def test_ca04_current_references_and_traceability(self):
        self.check(self.plan, "fonte dona dos CA", "revisões ou referências de aprovação",
                   "Preserve IDs dos critérios locais", "Não copie o texto canônico")
        self.check(self.create, "confira cada critério", "contratos afetados")
        self.check(self.template, "revisões ou referências de aprovação",
                   "Uma linha por ID da tarefa")

    def test_ca05_structure_before_g3_even_direct(self):
        self.check(self.create, "check-structure.py", "--requirements", "--tasks", "--plan",
                   "antes de pedir G3", "exit 1", "exit 2", "após gravar")
        self.check(self.structure, "somente a tabela", "ID da tarefa selecionada",
                   "exit 0 não confirma", "invocação direta de sdd-plan-task")
        self.check(self.template, "sem parágrafos", "sem pipes internos")

    def test_ca06_execution_preflight_respects_approval(self):
        self.check(self.evidence, "Antes da primeira escrita", "mesmo ID da tarefa",
                   "revisão vigente aprovada", "G1", "G2", "G3",
                   "não inicialize journal", "não trate commit como aprovação")
        self.check(self.implement, "pedido direto", "retome sdd-workflow",
                   "Pare antes de escrever")

    def test_ca07_tdd_during_implementation_and_real_baseline(self):
        self.check(self.create, "teste falhando quando aplicável", "teste passando",
                   "comandos reais", "README.md", "linha de base")
        self.check(self.evidence, "antes de alterar código ou testes de produto",
                   "bootstrap autorizado", "não fabrique falha")
        self.check(self.implement, "Red natural", "Em cada fatia, teste antes do código")

    def test_ca08_docker_and_no_forced_runtime_in_host(self):
        self.check(self.plan, "exclusivamente via containers Docker Compose", "sem fallback nativo")
        self.check(self.implement, "Não use runtimes nem gerenciadores de pacotes da aplicação no host",
                   "Sem Docker funcional, bloqueie")
        self.check(self.create, "sem executar comandos de aplicação no planejamento")

    def test_ca09_resume_reuse_and_invalidate_only_affected_approval(self):
        self.check(self.update, "reutilize a revisão aprovada", "mesma localização do plano",
                   "incremente revisão", "nem remova evidências", "repita a conferência estrutural",
                   "não reabra etapas sem impacto")
        self.check(self.evidence, "reaproveite a confirmação estrutural válida",
                   "mudança material", "pare a execução afetada")

    def test_ca10_handoff_without_advancing_or_commit(self):
        self.check(self.workflow, "A07", "não a implemente antes de G3", "G4 e entrega exigida")
        self.check(self.plan, "Uma aprovação não autoriza outras tarefas", "Não faça commit automaticamente")
        self.check(self.evidence, "não transfira os testes de implementação para a revisão final",
                   "não autoriza commit", "Ponytail", "untangle-codebase")


class CanonicalPlanning(unittest.TestCase):
    # Reuse the existing three-task, PRD-owned, real-checker fixture from A05.
    setUp = decomposition.CanonicalDecomposition.setUp
    replace = decomposition.CanonicalDecomposition.replace

    def make_plan(self, index=0):
        tid = f"F001-T{index+1:03}"
        plan = self.task_paths[index].with_name("plan.md")
        body = (PLAN / "templates/plan.md").read_text()
        body = body.replace("<ID da tarefa>", tid).replace("<Título>", "Tarefa")
        body = body.replace("<link para task.md ou entrada de tasks.md>", "[Tarefa](task.md)")
        body = body.replace("<link ou equivalente>", "[SPEC](../../spec.md)").replace("<perfil>", "Strict")
        row = f"| {tid}-CA01 | Dado o contexto, quando agir, então resultado | HTTP | teste previsto |"
        # Keep the actual canonical table header and delimiter from the template.
        marker = "## 3. Contrato"
        body = body.replace(marker, row + "\n\n" + marker, 1)
        plan.write_text(body, encoding="utf-8")
        return plan

    def run_checker(self, plan):
        return subprocess.run([sys.executable, "-B", str(decomposition.CHECKER),
            "--requirements", str(self.req), "--tasks", str(self.index), "--plan", str(plan)],
            text=True, capture_output=True)

    def test_only_selected_plan_passes_and_other_tasks_stay_without_plan(self):
        plan = self.make_plan()
        result = self.run_checker(plan)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(self.root.rglob("plan.md")), [plan])
        self.assertEqual(plan.parent, self.task_paths[0].parent)

    def test_prose_before_table_is_not_canonical(self):
        plan = self.make_plan()
        self.replace(plan, "## 2. Critérios e verificação\n", "## 2. Critérios e verificação\nIntrodução.\n")
        result = self.run_checker(plan)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("tabela não canônica", result.stderr)

    def test_missing_or_mismatched_criterion_is_refused(self):
        plan = self.make_plan()
        self.replace(plan, "| F001-T001-CA01 |", "| F001-T002-CA01 |")
        result = self.run_checker(plan)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("plano: critério ausente F001-T001-CA01", result.stderr)
        self.assertIn("plano: critério desconhecido F001-T002-CA01", result.stderr)

    def test_checker_does_not_prove_eligibility_or_selected_identity(self):
        # Deliberately plan a blocked successor. This documents a limitation,
        # not permission to implement or a successful behavioral validation.
        plan = self.make_plan(1)
        result = self.run_checker(plan)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Bloqueada por: F001-T001", self.task_paths[1].read_text())
        self.assertIn("F001-T002", plan.read_text().splitlines()[0])
        self.assertNotEqual(plan.parent, self.task_paths[0].parent)


class CoreOnlyPlanningDistribution(unittest.TestCase):
    setUp = distribution.Distribution.setUp
    run_cmd = distribution.Distribution.run_cmd
    install = distribution.Distribution.install
    installed = distribution.Distribution.installed

    def test_distribution_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for path in ("sdd-plan-task/SKILL.md", "sdd-plan-task/references/planejar.md",
                             "sdd-plan-task/references/revisar-atualizar.md",
                             "sdd-plan-task/templates/plan.md",
                             "sdd-workflow/references/validacao-estrutural.md",
                             "sdd-implement/SKILL.md", "sdd-implement/references/evidencias.md"):
                    self.assertEqual((dest / path).read_bytes(), (SKILLS / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
