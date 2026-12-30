"""A08: contractual delivery checks and unchanged checker boundaries, not agent proof."""
import json
import subprocess
import unittest

import test_distribution as distribution
from test_inventory_baseline_0721 import JournalFlow, git

SKILLS = distribution.SKILLS


class DeliveryPolicy(unittest.TestCase):
    def setUp(self):
        self.implementation = (SKILLS / "sdd-implement/SKILL.md").read_text()
        self.evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.workflow = (SKILLS / "sdd-workflow/SKILL.md").read_text()
        self.resume = (SKILLS / "sdd-workflow/references/retomada.md").read_text()

    def has(self, body, *terms):
        for term in terms:
            with self.subTest(term=term):
                self.assertIn(term.casefold(), body.casefold())

    def test_ca01_snapshot_before_close(self):
        self.has(self.workflow, "antes do close", "registro de entrega e histórico")
        self.has(self.evidence, "antes de selar", "exatamente uma fonte canônica da tarefa",
                 "confira o formato aceito", "snapshot prévio",
                 "close simples somente quando não houver atualização",
                 "não use close simples para contornar")

    def test_ca02_delivery_snapshot_canonical_delta(self):
        self.has(self.evidence, "confirme a tarefa vinculada no report",
                 "record-delivery", "confirme o alvo de entrega no check atual",
                 "sem modificar plan.md aprovado", "não altere critérios",
                 "não mude o status de outra tarefa")

    def test_ca03_delivery_condition_and_no_roadmap(self):
        self.has(self.evidence, "G4 atendido não equivale a entrega concluída",
                 "merge ainda pendente", "após a confirmação real da entrega",
                 "sem inventar status global", "sem criar roadmap só para fechar")
        self.has(self.implementation, "tarefas necessárias concluídas", "política de entrega atendida")

    def test_ca04_exact_git_scope_and_content(self):
        self.has(self.implementation, "git diff --cached --name-only --no-renames",
                 "caminho a mais ou a menos", "Push, publicação de PR e merge sempre exigem autorização específica",
                 "conteúdo staged conforme evidencias-casos.md")
        self.has(self.evidence, "antes do stage", "bytes e bit executável",
                 "conteúdo staged", "omissão parcial", "deleções e renomeações",
                 "check do worktree não valida o índice",
                 "preflight experimental permanece opcional",
                 "não inclua alterações alheias")

    def test_ca05_postcommit_mismatch_stops_advance(self):
        self.has(self.evidence, "após o commit autorizado", "conteúdo realmente commitado",
                 "check atual antes de qualquer nova tarefa", "não faça amend, reset ou revert",
                 "preserve o commit e o journal")

    def test_ca06_resume_without_reconstructing(self):
        self.has(self.resume, "G4 selado sem snapshot", "não tente reopen de close selado",
                 "diferença entre worktree e commit", "sem repetir gates válidos")
        self.has(self.evidence, "não reconstrua snapshot", "sem fabricar Red")

    def test_ca07_next_eligible_only(self):
        self.has(self.workflow, "entrega efetiva confirmada", "prepare o plano da próxima tarefa elegível",
                 "não a implemente antes de G3", "dependências e prioridade aprovadas",
                 "se restarem tarefas e nenhuma estiver elegível", "valide a funcionalidade")
        self.has(self.evidence, "se a entrega exigida estiver pendente, não avance",
                 "não crie planos futuros")

    def test_ca08_light_and_legacy_not_new_gate(self):
        self.has(self.evidence, "Light sem registro em arquivo", "alternativa autorizada",
                 "não crie documento só para o journal", "não é novo gate",
                 "não autoriza Git", "check --historical")
        self.has(self.workflow, "Não transforme permissão de implementação em permissão Git")


class DeliveryCheckerBoundary(JournalFlow, unittest.TestCase):
    # All commands, Git commits and review texts below are disposable fixtures.
    # These cases characterize existing behavior. They do not simulate agent compliance.
    def test_unbound_close_cannot_be_repaired_by_delivery_or_reopen(self):
        self.earlier_for_delivery()
        task, _ = self.delivery()
        self.review()
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", expected=2)  # never silent
        self.call("close", "ATENDIDO", "checked", "--no-delivery", "sem registro posterior")
        before = self.journal.read_bytes()
        task.write_text(task.read_text().replace("Em andamento", "Concluída"))
        self.call("record-delivery", "--ref", "no original snapshot", expected=2)
        self.call("reopen", "no original snapshot", expected=2)
        self.assertEqual(self.journal.read_bytes(), before)
        self.call("check", expected=1)
        self.call("check", "--historical")

    def test_delivery_can_record_two_administrative_deltas(self):
        self.earlier_for_delivery()
        task, roadmap = self.delivery()
        self.review()
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002",
                  "--delivery-file", task.relative_to(self.root).as_posix(),
                  "--delivery-file", roadmap.relative_to(self.root).as_posix())
        task.write_text(task.read_text().replace("- [ ]", "- [x]")
                        .replace("Nenhuma ainda.", "Fixture aguardando entrega."))
        self.call("record-delivery", "--ref", "first administrative delta")
        report = json.loads(self.call("report"))
        self.assertEqual(report["task"], "F001-T002")
        self.assertIn("Em andamento", task.read_text())
        self.assertIn("Em andamento", roadmap.read_text())
        first = report["delivery_target"]
        task.write_text(task.read_text().replace("Em andamento", "Concluída")
                        .replace("Fixture aguardando entrega.", "Fixture entregue."))
        roadmap.write_text(roadmap.read_text().replace("Em andamento", "Concluída"))
        self.call("record-delivery", "--ref", "second administrative delta")
        self.assertNotEqual(json.loads(self.call("report"))["delivery_target"], first)
        self.call("check")
        self.call("check", "--historical")

    def test_exact_paths_and_worktree_check_do_not_prove_committed_bytes(self):
        self.earlier_for_delivery()
        task, roadmap = self.delivery()
        self.review()
        self.finish(close=False)
        paths = [p.relative_to(self.root).as_posix() for p in (task, roadmap)]
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002",
                  "--delivery-file", paths[0], "--delivery-file", paths[1])
        git(self.root, "add", "--", *paths)
        task.write_text(task.read_text().replace("Em andamento", "Concluída")
                        .replace("- [ ]", "- [x]"))
        self.call("record-delivery", "--ref", "fixture delivery")
        self.call("check")
        staged = subprocess.check_output(
            ["git", "diff", "--cached", "--name-only", "--no-renames", "-z"], cwd=self.root)
        self.assertEqual(set(staged.decode().strip("\0").split("\0")), set(paths))
        # An identical path list hides the omitted administrative change.
        index = subprocess.check_output(["git", "show", ":" + paths[0]], cwd=self.root)
        self.assertIn(b"Em andamento", index)
        self.assertNotEqual(index, task.read_bytes())
        git(self.root, "commit", "-qm", "fixture with stale staged content")
        self.call("check")
        self.call("check", "--historical")
        committed = subprocess.check_output(["git", "show", "HEAD:" + paths[0]], cwd=self.root)
        self.assertEqual(index, committed)
        self.assertNotEqual(committed, task.read_bytes())


class CoreOnlyDeliveryDistribution(unittest.TestCase):
    setUp = distribution.Distribution.setUp
    run_cmd = distribution.Distribution.run_cmd
    install = distribution.Distribution.install
    installed = distribution.Distribution.installed

    def test_both_agents_keep_exact_delivery_references(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for name in ("sdd-implement/SKILL.md", "sdd-implement/references/evidencias.md",
                             "sdd-workflow/SKILL.md", "sdd-workflow/references/retomada.md"):
                    self.assertEqual((dest / name).read_bytes(), (SKILLS / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
