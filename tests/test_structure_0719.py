"""Structural checker fixtures; not agent or application behavior tests."""
import importlib.util
import subprocess
import sys

# Direct imports of distributed scripts must not pollute the install source.
sys.dont_write_bytecode = True
from pathlib import Path
import tempfile
import unittest

PATH = Path(__file__).resolve().parents[1] / "skills/sdd-workflow/scripts/check-structure.py"
spec = importlib.util.spec_from_file_location("check_structure", PATH)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class Structure(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.req = self.write("spec.md", """### Critérios de aceitação
| ID | História/requisito/regra | Condição e resultado esperado |
| --- | --- | --- |
| CA-001 | RF-001 | Um |
| CA-002 | RF-002 | Dois |
""")
        self.index = self.write("tasks.md", """## Índice e ordem
| ID | Título | Link (quando individualizada) | Ordem / onda estrutural |
| --- | --- | --- | --- |
| F001-T001 | Um | [Um](tasks/001/task.md) | 1 |
| F001-T002 | Dois | — | 2 |

## Tarefas não individualizadas
### F001-T002 — Dois
- Bloqueada por: F001-T001
#### Critérios de aceite
- [ ] CA1 — Dois (Origem: CA-002)
#### Evidências e bloqueios
Pendente
""")
        self.task = self.write("tasks/001/task.md", """# F001-T001 — Um
- Bloqueada por: Nenhuma
## Critérios de aceite
- [ ] F001-T001-CA01 — Um (Origem: CA-001)
## Evidências e bloqueios
Pendente
""")
        self.plan = self.write("plan.md", """# Plano — F001-T001: Um
## 2. Critérios e verificação
| Critério local | Método e cenário (Dado/Quando/Então) | Seam | Teste / evidência prevista |
| --- | --- | --- | --- |
| F001-T001-CA01 | Cenário | API | Teste |
""")

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def replace(self, path, old, new):
        path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def check(self, plan=None):
        return checker.check(self.req, self.index, plan)

    def test_requirements_only_before_tasks_exist(self):
        self.index.unlink()
        self.task.unlink()
        self.plan.unlink()
        result = subprocess.run([sys.executable, str(PATH), "--requirements", str(self.req)],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("não verifica cobertura por tarefa", result.stdout)

    def test_requirements_only_rejects_bad_header_and_duplicates(self):
        self.replace(self.req, "| CA-002 |", "| CA-001 |")
        command = [sys.executable, str(PATH), "--requirements", str(self.req)]
        result = subprocess.run(command, text=True, capture_output=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("CA duplicado: CA-001", result.stderr)
        self.replace(self.req, "História/requisito/regra", "Origem")
        result = subprocess.run(command, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("cabeçalho/tabela ausente", result.stderr)

    def test_requirements_only_cannot_claim_plan_validation(self):
        result = subprocess.run([sys.executable, str(PATH), "--requirements", str(self.req),
                                 "--plan", str(self.plan)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("plano exige índice de tarefas", result.stderr)

    def test_valid_mixed_and_plan(self):
        self.assertEqual(self.check(self.plan), ([], [["F001-T001"], ["F001-T002"]]))

    def test_missing_coverage_and_unknown_origin(self):
        self.replace(self.task, "Origem: CA-001", "Origem: CA-999")
        errors, _ = self.check()
        self.assertIn("CA sem cobertura: CA-001", errors)
        self.assertTrue(any("origem desconhecida CA-999" in e for e in errors))

    def test_cycle(self):
        self.replace(self.task, "Nenhuma", "F001-T002")
        self.assertTrue(any("ciclo" in e for e in self.check()[0]))

    def test_unknown_dependency(self):
        self.replace(self.task, "Nenhuma", "F001-T999")
        self.assertTrue(any("dependência inexistente" in e for e in self.check()[0]))

    def test_duplicate_ca(self):
        self.replace(self.req, "| CA-002 |", "| CA-001 |")
        self.assertIn("CA duplicado: CA-001", self.check()[0])

    def test_plan_mismatch(self):
        self.replace(self.plan, "F001-T001-CA01", "F001-T001-CA99")
        errors, _ = self.check(self.plan)
        self.assertTrue(any("critério ausente" in e for e in errors))
        self.assertTrue(any("critério desconhecido" in e for e in errors))

    def test_legacy_not_verified(self):
        self.replace(self.task, "(Origem: CA-001)", "CA-001")
        with self.assertRaises(checker.Unsupported):
            self.check()

    def test_link_outside_rejected(self):
        self.replace(self.index, "tasks/001/task.md", "tasks/../task.md")
        with self.assertRaises(checker.Unsupported):
            self.check()

    def test_duplicate_task_sources(self):
        self.replace(self.index, "## Tarefas não individualizadas",
                     "## Tarefas não individualizadas\n### F001-T001 — Duplicada")
        self.assertIn("tarefa em duas fontes: F001-T001", self.check()[0])

    def test_foreign_local_id(self):
        self.replace(self.task, "F001-T001-CA01", "F001-T002-CA01")
        self.assertTrue(any("critério local de outra tarefa" in e for e in self.check()[0]))

    def test_missing_evidence_section_rejected(self):
        for path, heading in ((self.index, "#### Evidências e bloqueios"),
                              (self.task, "## Evidências e bloqueios")):
            with self.subTest(path=path.name):
                original = path.read_text(encoding="utf-8")
                self.replace(path, heading, heading + " extras")
                with self.assertRaisesRegex(checker.Unsupported, "F001-T00.: .*Evidências"):
                    self.check()
                path.write_text(original, encoding="utf-8")

    def test_evidence_heading_agrees_with_close(self):
        """check-structure must accept exactly what delivery_normalized accepts at close."""
        spec = importlib.util.spec_from_file_location(
            "check_execution", PATH.parents[2] / "sdd-implement/scripts/check-execution.py")
        execution = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(execution)
        h = "#### Evidências e bloqueios"
        block = ("### F001-T002 — Dois\n- Status: A fazer\n- Bloqueada por: F001-T001\n"
                 "#### Critérios de aceite\n- [ ] CA1 — Dois (Origem: CA-002)\n")
        index = self.index.read_text(encoding="utf-8").split("### F001-T002")[0]
        for name, tail in (("canonical", h + "\nok\n"), ("trailing space", h + " \nok\n"),
                           ("indented", " " + h + "\nok\n"), ("missing", "ok\n"),
                           ("duplicated in code block", h + "\n```\n" + h + "\n```\n"),
                           ("duplicated in comment", h + "\n<!--\n" + h + "\n-->\n"),
                           ("after code heading", "```\n# shell\n```\n" + h + "\n")):
            with self.subTest(name):
                self.index.write_text(index + block + tail, encoding="utf-8")
                try:
                    execution.delivery_normalized(self.index.read_bytes(), "F001-T002", "tasks.md")
                    closes = True
                except execution.JournalError:
                    closes = False
                try:
                    self.check()
                    structured = True
                except checker.Unsupported:
                    structured = False
                self.assertEqual(structured, closes)

    def test_divergent_document_id_reports_actual_cause(self):
        self.replace(self.task, "# F001-T001 — Um", "# F001-T999 — Um")
        errors, waves = self.check()
        self.assertEqual(waves, [])
        self.assertEqual(errors, ["F001-T001: ID do documento diverge do índice: tasks/001/task.md (encontrado F001-T999)"])
        result = subprocess.run([sys.executable, str(PATH), "--requirements", str(self.req),
                                 "--tasks", str(self.index)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(errors[0], result.stderr)
        self.assertNotIn("Evidências e bloqueios", result.stderr)

    def test_comments_not_counted(self):
        self.replace(self.task, "## Critérios de aceite", "## Critérios de aceite\n<!-- - [ ] CA99 — Exemplo (Origem: CA-999) -->")
        self.assertEqual(self.check()[0], [])


if __name__ == "__main__":
    unittest.main()
