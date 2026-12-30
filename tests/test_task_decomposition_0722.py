"""A05: contract, canonical Markdown and installer checks, not agent execution."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import test_distribution as baseline

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
TASKS = SKILLS / "sdd-tasks"
CHECKER = SKILLS / "sdd-workflow/scripts/check-structure.py"


class DecompositionPolicy(unittest.TestCase):
    def setUp(self):
        self.workflow = (SKILLS / "sdd-workflow/SKILL.md").read_text()
        self.route = next(line for line in self.workflow.splitlines()
                          if line.startswith("- Tarefas/plano:"))
        self.tasks = (TASKS / "SKILL.md").read_text()
        self.create = (TASKS / "references/decompor.md").read_text()
        self.update = (TASKS / "references/revisar-atualizar.md").read_text()
        self.template = (TASKS / "templates/tasks.md").read_text()
        self.dependencies = (TASKS / "references/dependencias.md").read_text()

    def check(self, content, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), content.lower())

    def test_ca01_current_approval_and_direct_entry(self):
        self.check(self.tasks, "pedido direto", "retome sdd-workflow", "somente leitura",
                   "revisão vigente", "G1 deve estar atendido", "G2 concluído",
                   "não crie nem atualize tarefas")
        self.check(self.route, "pré-requisitos vigentes")
        self.check(self.create, "mesmo ID da funcionalidade", "revisão aprovada")

    def test_ca02_complete_selected_feature_not_future_features(self):
        self.check(self.route, "conjunto completo de tarefas da funcionalidade selecionada")
        self.check(self.tasks, "todas as tarefas necessárias da funcionalidade selecionada",
                   "não crie tarefas de outras funcionalidades")
        self.check(self.create, "conjunto completo", "não apenas a primeira tarefa")

    def test_ca03_cover_canonical_requirements_without_invention(self):
        self.check(self.tasks, "fonte dona dos CA", "sem inventar requisitos",
                   "exceção explícita aceita")
        self.check(self.create, "cada CA individual", "não conta como cobertura")
        self.check(self.template, "revisão vigente", "fonte dona dos CA")

    def test_ca04_vertical_slices_and_justified_enablers(self):
        self.check(self.tasks, "fatias verticais estreitas", "Não separe automaticamente por banco",
                   "prefactoring necessário e pequeno")
        self.check(self.create, "não por camada", "não transforme melhoria incidental")

    def test_ca05_structural_waves_are_not_eligibility(self):
        self.check(self.dependencies, "ausência de autorreferência e ciclos",
                   "dependência entre features não concluída",
                   "não representa elegibilidade")
        self.check(self.tasks, "predecessoras realmente necessárias", "não crie dependência fictícia")

    def test_ca06_preserve_history_and_only_revalidate_affected_work(self):
        self.check(self.update, "revisão vigente", "reutilize a decomposição válida",
                   "não reescreva evidências ou status de trabalho concluído",
                   "Planos não afetados podem permanecer aprovados")
        self.check(self.tasks, "sem reaproveitar IDs removidos")

    def test_ca07_profiles_and_single_owner(self):
        self.check(self.tasks, "Light: plano curto", "não imponha tasks.md nem pasta tasks/",
                   "Standard: tasks.md é fonte de verdade", "Strict: tasks.md é índice",
                   "task.md é fonte de verdade", "todas as tarefas da decomposição aprovada")
        self.check(self.template, "não copie status/escopo do task.md")

    def test_ca08_structural_check_before_approval_and_after_persistence(self):
        self.check(self.create, "check-structure.py", "--requirements", "--tasks",
                   "antes de pedir aprovação", "depois de gravar", "exit 0 não comprova",
                   "exit 1", "exit 2", "cópia temporária")
        self.check(self.update, "repita a conferência estrutural")

    def test_ca09_separate_approval_and_no_unauthorized_writes(self):
        self.check(self.tasks, "aprovação humana da decomposição", "não equivale a G3",
                   "Grave somente após confirmação da quebra", "Não execute código nem commits")
        self.check(self.create, "não grave no projeto", "aprovação da revisão atual",
                   "aprovações separadamente")

    def test_ca10_plan_only_selected_eligible_task(self):
        self.check(self.tasks, "Não crie plan.md antecipado", "apenas a tarefa selecionada e elegível",
                   "se nenhuma tarefa estiver elegível")
        self.check(self.route, "sdd-plan-task antes", "próxima tarefa elegível",
                   "não planeje tarefas futuras", "aprovações explícitas distintas")
        self.check(self.create, "não inicie implementação", "não crie planos vazios")


class CanonicalDecomposition(unittest.TestCase):
    """Exercise the actual existing checker with all tasks present, zero plans."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.req = self.root / "prd.md"
        self.req.write_text("""### Critérios de aceitação
| ID | História/requisito/regra | Condição e resultado esperado |
| --- | --- | --- |
| CA-001 | RF-001 | Criar produto |
| CA-002 | RF-002 | Dar entrada |
| CA-003 | RF-003 | Consultar saldo |
""", encoding="utf-8")
        (self.root / "spec.md").write_text("# SPEC — Estoque\n\nRequisitos: [PRD](prd.md)\n", encoding="utf-8")
        self.index = self.root / "tasks.md"
        template = (TASKS / "templates/tasks.md").read_text()
        header = template.split("| ID | Título | Link (quando individualizada) | Ordem / onda estrutural |", 1)[1].splitlines()[1]
        rows = ["| ID | Título | Link (quando individualizada) | Ordem / onda estrutural |", header]
        self.task_paths = []
        task_template = (TASKS / "templates/task.md").read_text()
        for i, title in enumerate(("Produto", "Entrada", "Saldo"), start=1):
            tid = f"F001-T{i:03}"
            folder = f"tasks/{tid}-{title.lower()}"
            path = self.root / folder / "task.md"
            path.parent.mkdir(parents=True)
            dependencies = "Nenhuma" if i == 1 else f"F001-T{i-1:03}"
            body = re.sub(r"<!--.*?-->", "", task_template, flags=re.S)
            body = (body.replace("# <ID> — <Título da tarefa>", f"# {tid} — {title}")
                    .replace("- Feature: <ID>", "- Feature: F001")
                    .replace("<link para spec.md>", "../../spec.md")
                    .replace("<IDs separados por vírgula ou Nenhuma>", dependencies)
                    .replace("<ID local estável, ex. F001-T001-CA01>", tid + "-CA01")
                    .replace("<novo/regressão; condição e resultado observável>", "novo; " + title)
                    .replace("<CA da feature>", f"CA-{i:03}"))
            path.write_text(body, encoding="utf-8")
            rows.append(f"| {tid} | {title} | [{title}]({folder}/task.md) | {i} |")
            self.task_paths.append(path)
        self.index.write_text("# Tarefas — Estoque\n\n## Índice e ordem\n\n" +
                              "\n".join(rows) + "\n\n## Validação da decomposição\nRascunho\n",
                              encoding="utf-8")

    def run_checker(self):
        return subprocess.run([sys.executable, "-B", str(CHECKER), "--requirements",
                               str(self.req), "--tasks", str(self.index)],
                              text=True, capture_output=True)

    def replace(self, path, before, after):
        content = path.read_text()
        self.assertIn(before, content)
        path.write_text(content.replace(before, after, 1), encoding="utf-8")

    def test_complete_partition_without_any_plan(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(list(self.root.glob("tasks/*/task.md"))), 3)
        self.assertEqual(list(self.root.rglob("plan.md")), [])

    def test_missing_criterion_and_unknown_origin_refused(self):
        self.replace(self.task_paths[2], "Origem: CA-003", "Origem: CA-999")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("CA sem cobertura: CA-003", result.stderr)
        self.assertIn("origem desconhecida CA-999", result.stderr)

    def test_cycle_refused(self):
        self.replace(self.task_paths[0], "Bloqueada por: Nenhuma", "Bloqueada por: F001-T003")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("ciclo ou dependência não resolvida", result.stderr)

    def test_missing_predecessor_refused(self):
        self.replace(self.task_paths[1], "Bloqueada por: F001-T001", "Bloqueada por: F001-T999")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("dependência inexistente F001-T999", result.stderr)


class CoreOnlyDecompositionDistribution(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed

    def test_distribution_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for path in ("sdd-tasks/SKILL.md", "sdd-tasks/references/decompor.md",
                             "sdd-tasks/references/revisar-atualizar.md",
                             "sdd-tasks/templates/tasks.md", "sdd-tasks/templates/task.md",
                             "sdd-workflow/SKILL.md"):
                    self.assertEqual((dest / path).read_bytes(), (SKILLS / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
