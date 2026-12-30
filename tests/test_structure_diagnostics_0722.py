"""MEL-095: every deviation reported at once, with location; the accepted format is unchanged."""
import subprocess
import sys
import unittest

import test_structure_0719 as base


class Diagnostics(unittest.TestCase):
    setUp, write, replace = base.Structure.setUp, base.Structure.write, base.Structure.replace

    def run_cli(self, *args, code):
        p = subprocess.run([sys.executable, str(base.PATH), "--requirements", str(self.req), *map(str, args)],
                           text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stderr

    def test_header_with_spaces_is_still_refused_and_explained(self):
        self.replace(self.req, "História/requisito/regra", "História / requisito / regra")
        err = self.run_cli(code=2)
        self.assertIn(f"{self.req}:2: cabeçalho/tabela ausente", err)
        self.assertIn("esperado | ID | História/requisito/regra |", err)
        self.assertIn("encontrado | ID | História / requisito / regra |", err)

    def test_all_format_deviations_in_one_run(self):
        self.replace(self.req, "História/requisito/regra", "Origem")
        self.replace(self.index, "Ordem / onda estrutural", "Onda")
        err = self.run_cli("--tasks", self.index, code=2)
        self.assertIn(f"{self.req}:2:", err)
        self.assertIn(f"{self.index}:2:", err)

    def test_every_bad_task_line_is_listed(self):
        self.replace(self.task, "- [ ] F001-T001-CA01 — Um (Origem: CA-001)",
                     "- [ ] F001-T001-CA01 - Um (Origem: CA-001)\n- [ ] F001-T001-CA02 — Dois")
        self.replace(self.task, "Bloqueada por: Nenhuma", "Bloqueada por: F001-T002 e F001-T003")
        self.replace(self.index, "(Origem: CA-002)", "(Origem: CA-001 a CA-002)")
        err = self.run_cli("--tasks", self.index, code=2)
        task = self.task.resolve()
        for line in (2, 4, 5):
            self.assertIn(f"{task}:{line}: F001-T001:", err)
        self.assertIn(f"{self.index}:11: F001-T002:", err)

    def test_line_numbers_survive_comments_and_code_blocks(self):
        self.replace(self.req, "### Critérios", "<!-- a\nb\nc -->\n```\nx\n```\n### Critérios")
        self.replace(self.req, "| CA-002 | RF-002 | Dois |", "| CA-002 | RF-002 |")
        self.assertIn(f"{self.req}:11:", self.run_cli(code=2))

    def test_annotated_plan_id_has_one_clear_error_each(self):
        self.replace(self.plan, "| F001-T001-CA01 |", "| F001-T001-CA01 (novo; ambiente) |")
        err = self.run_cli("--tasks", self.index, "--plan", self.plan, code=1)
        self.assertIn(f"{self.plan}:5: plano: use somente o ID na primeira coluna; "
                      "esperado F001-T001-CA01; encontrado F001-T001-CA01 (novo; ambiente)", err)
        self.assertNotIn("critério ausente", err)
        self.assertNotIn("critério desconhecido", err)

    def test_missing_task_file_does_not_hide_the_rest(self):
        self.task.unlink()
        self.replace(self.index, "(Origem: CA-002)", "(Origem: CA-001 a CA-002)")
        err = self.run_cli("--tasks", self.index, code=2)
        self.assertIn("tasks/001/task.md", err)
        self.assertIn(f"{self.index}:11: F001-T002:", err)

    def test_format_failure_keeps_inconsistencies_already_found(self):
        self.replace(self.req, "| CA-002 |", "| CA-001 |")
        self.replace(self.task, "(Origem: CA-001)", "CA-001")
        self.assertIn("CA duplicado: CA-001", self.run_cli("--tasks", self.index, code=2))

    def test_format_failure_does_not_invent_coverage_errors(self):
        self.replace(self.task, "(Origem: CA-001)", "CA-001")
        self.assertNotIn("sem cobertura", self.run_cli("--tasks", self.index, code=2))


if __name__ == "__main__":
    unittest.main()
