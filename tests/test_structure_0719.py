"""Structural checker fixtures; not agent or application behavior tests."""
import importlib.util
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

    def test_comments_not_counted(self):
        self.replace(self.task, "## Critérios de aceite", "## Critérios de aceite\n<!-- - [ ] CA99 — Exemplo (Origem: CA-999) -->")
        self.assertEqual(self.check()[0], [])


if __name__ == "__main__":
    unittest.main()
