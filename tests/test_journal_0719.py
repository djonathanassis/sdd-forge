"""Journal command capture and closure, not proof of agent compliance."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_distribution import SKILLS

SCRIPT = SKILLS / "sdd-implement/scripts/check-execution.py"


class Journal(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "journal.jsonl"
        self.root = Path(temp.name) / "project"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "app.txt").write_text("initial")
        self.call("init", data={"criteria": [{"id": "CA1", "kind": "new"}], "ref": "plan"})

    def call(self, action, *args, data=None, expected=0):
        p = subprocess.run([sys.executable, str(SCRIPT), action, str(self.path), *args],
                           input=json.dumps(data) if data is not None else None,
                           text=True, capture_output=True, cwd=self.root)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def event(self, kind, expected=0, **kw):
        return self.call("event", data=dict(kind=kind, ref="fixture", **kw), expected=expected)

    def run_command(self, code=0):
        return self.call("run", "--", sys.executable, "-c",
                         f"print('fixture output'); raise SystemExit({code})", expected=code)

    def through_review(self):
        self.event("read", name="scaffolds")
        self.run_command()
        self.event("prepare")
        self.event("scaffold", environment=True)
        self.event("tdd")
        self.run_command(1)
        self.event("red", id="CA1")
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.run_command()
        self.event("green", id="CA1")
        self.event("read", name="revisao")
        self.event("review-start")
        self.review_result()

    def review_result(self, expected=0):
        self.event("review", axes=["Standards", "Spec"],
                   reports={"Standards": "report1", "Spec": "report2"}, blocking=False, expected=expected)

    def finish(self):
        self.event("read", name="verificacao")
        self.run_command()
        self.run_command()
        self.event("bootstrap")
        self.run_command()
        self.event("verify")
        self.event("handoff")

    def test_review_pass_typed(self):
        self.through_review()
        self.event("review-start")
        self.call("review-pass", "--standards", "same", "--spec", "same",
                  "--ref", "duplicate", expected=2)
        self.call("review-pass", "--standards", "standards2", "--spec", "spec2",
                  "--ref", "both checked")
        self.finish()
        self.call("check")
        self.call("close", "ATENDIDO", "workflow checked")

    def test_review_pass_requires_current_target(self):
        self.through_review()
        self.event("review-start")
        (self.root / "app.txt").write_text("changed during review")
        self.call("review-pass", "--standards", "standards2", "--spec", "spec2",
                  "--ref", "both checked", expected=2)

    def test_verify_help_distinguishes_ca(self):
        p = subprocess.run([sys.executable, str(SCRIPT), "verify", "--help"],
                           text=True, capture_output=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn("Sem --ca", p.stdout)
        self.assertIn("--ref", p.stdout)

    def test_capture_and_close(self):
        self.through_review()
        self.finish()
        self.assertIn("JOURNAL CONSISTENTE", self.call("check"))
        self.assertIn("G4 ATENDIDO", self.call("close", "ATENDIDO", "workflow checked"))
        self.call("check")
        self.event("manual", id="CA1", expected=2)
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertEqual([r["exit"] for r in rows if r["type"] == "result"], [0, 1, 0, 0, 0, 0])
        self.assertIn("fixture output", (self.path.parent / "command-0001.log").read_text())

    def delivery_fixture(self, strict=False):
        directory = self.root / "docs/features/F001-categorias"
        directory.mkdir(parents=True)
        task = directory / ("task.md" if strict else "tasks.md")
        heading, section = ("#", "##") if strict else ("###", "####")
        task.write_text(f"{heading} F001-T002 — Edição\n\n"
                        "- Status: Em andamento\n- O que entrega / escopo: editar\n"
                        "- Bloqueada por: F001-T001\n\n"
                        f"{section} Critérios de aceite\n"
                        "- [ ] F001-T002-CA01 — editar (Origem: CA-002)\n\n"
                        f"{section} Evidências e bloqueios\nNenhuma ainda.\n"
                        + ("" if strict else "\n### F001-T003 — Outra\n- Status: A fazer\n"))
        roadmap = self.root / "docs/roadmap.md"
        roadmap.write_text("| ID | Funcionalidade / valor | Prioridade | Dependências | Status | Documentação |\n"
                           "| --- | --- | --- | --- | --- | --- |\n"
                           "| F001 | Categorias | Alta | Nenhuma | Em andamento | spec |\n"
                           "| F002 | Produtos | Alta | F001 | Spec pronta | spec |\n")
        self.through_review()
        self.finish()
        self.call("close", "ATENDIDO", "workflow checked", "--task", "F001-T002",
                  "--delivery-file", task.relative_to(self.root).as_posix(),
                  "--delivery-file", roadmap.relative_to(self.root).as_posix())
        return task, roadmap

    def test_delivery_status_evidence_and_roadmap(self):
        task, roadmap = self.delivery_fixture()
        task.write_text(task.read_text().replace("Em andamento", "Concluída")
                        .replace("- [ ]", "- [x]").replace("Nenhuma ainda.", "18 testes; G4 atendido."))
        roadmap.write_text(roadmap.read_text().replace("Em andamento", "Concluída"))
        self.call("check", expected=1)
        self.assertIn("G4 HISTÓRICO ATENDIDO", self.call("check", "--historical"))
        self.call("record-delivery", "--ref", "workflow conferiu delta de registro")
        self.assertIn("registro de entrega=", self.call("check"))
        before = self.path.read_bytes()
        self.call("record-delivery", "--ref", "mesmo alvo")
        self.assertEqual(before, self.path.read_bytes())
        self.assertIn("G4 HISTÓRICO ATENDIDO", self.call("check", "--historical"))
        (self.root / "app.txt").write_text("next task")
        self.call("check", expected=1)
        self.call("record-delivery", "--ref", "não é metadado", expected=2)
        self.call("check", "--historical")

    def test_delivery_rejects_material_task_changes(self):
        task, roadmap = self.delivery_fixture()
        original = task.read_text()
        for old, new in (("escopo: editar", "escopo: excluir"),
                         ("Origem: CA-002", "Origem: CA-003"),
                         ("Bloqueada por: F001-T001", "Bloqueada por: Nenhuma"),
                         ("Status: A fazer", "Status: Concluída"),
                         ("Nenhuma ainda.", "## Novo contrato\nexcluir"),
                         ("Nenhuma ainda.", "  ## Novo contrato\nexcluir")):
            with self.subTest(new=new):
                task.write_text(original.replace(old, new))
                self.call("record-delivery", "--ref", "delta material", expected=2)
                self.call("check", expected=1)
        task.write_text(original)
        original_roadmap = roadmap.read_text()
        for name in ("Categorias", "Produtos"):
            roadmap.write_text(original_roadmap.replace(name + " | Alta", name + " | Baixa"))
            self.call("record-delivery", "--ref", "mudou prioridade", expected=2)

    def test_delivery_rejects_new_deleted_and_mode_changes(self):
        task, roadmap = self.delivery_fixture()
        original = task.read_bytes()
        task.unlink()
        self.call("record-delivery", "--ref", "removed", expected=2)
        task.write_bytes(original)
        task.chmod(0o755)
        self.call("record-delivery", "--ref", "mode", expected=2)
        task.chmod(0o644)
        (self.root / "new.txt").write_text("unreviewed")
        self.call("record-delivery", "--ref", "new file", expected=2)

    def test_strict_individual_delivery(self):
        task, roadmap = self.delivery_fixture(strict=True)
        task.write_text(task.read_text().replace("Em andamento", "Concluída")
                        .replace("- [ ]", "- [x]").replace("Nenhuma ainda.", "Prova real."))
        self.call("record-delivery", "--ref", "delta conferido")
        self.call("check")

    def test_historical_requires_real_close_and_logs(self):
        self.through_review()
        self.finish()
        self.call("check", "--historical", expected=1)
        self.call("close", "ATENDIDO", "workflow checked")
        self.call("check", "--historical")
        self.call("record-delivery", "--ref", "sem snapshot anterior", expected=2)
        # Historical replay can read a preserved journal without the original worktree.
        moved = self.root.with_name("moved-project")
        self.root.rename(moved)
        self.root = moved
        self.call("check", "--historical")
        (self.path.parent / "command-0001.log").write_text("altered")
        self.call("check", "--historical", expected=2)

    def test_delivery_snapshot_cannot_whitelist_arbitrary_files(self):
        self.through_review()
        self.finish()
        self.call("close", "ATENDIDO", "invalid", "--task", "F001-T002",
                  "--delivery-file", "app.txt", expected=2)
        self.call("check", "--historical", expected=1)
        self.call("close", "ATENDIDO", "workflow checked")

    def test_no_declared_exit_or_missing_receipt(self):
        self.event("tdd")
        self.event("red", id="CA1", exit=1, expected=2)
        self.event("red", id="CA1", expected=2)
        self.call("close", "ATENDIDO", "not done", expected=1)

    def test_failed_group_cannot_be_masked_by_cleanup(self):
        self.through_review()
        self.event("read", name="verificacao")
        self.run_command(7)
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("discard", "failed attempt")
        self.run_command()
        self.event("bootstrap")
        self.call("check", expected=1)

    def test_missing_reference_and_review_reports(self):
        self.event("scaffold", environment=True, expected=2)
        self.event("read", name="revisao")
        self.event("review", axes=["Standards", "Spec"], expected=2)
        self.event("review", axes=["Standards", "Spec"],
                   reports={"Standards": "same", "Spec": "same"}, blocking=False, expected=2)

    def test_log_changed(self):
        self.run_command(1)
        (self.path.parent / "command-0001.log").write_text("altered")
        self.call("check", expected=2)

    def test_interrupted_command(self):
        with self.path.open("a") as f:
            f.write(json.dumps({"type": "start", "seq": 1, "argv": ["test"], "cwd": "/"}) + "\n")
        self.call("check", expected=1)
        self.event("tdd", expected=2)

    def test_reopen_and_pending(self):
        self.through_review()
        self.finish()
        self.assertIn("G4 PENDENTE", self.call("close", "PENDENTE", "missing evidence", expected=1))
        self.call("reopen", "review found issue")
        self.call("check", expected=1)
        self.event("handoff")
        self.call("close", "ATENDIDO", "checked again")

    def test_bootstrap_before_reference_rejected(self):
        self.through_review()
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("check", expected=1)

    def test_launch_error_is_not_red(self):
        self.event("tdd")
        self.call("run", "--", str(self.path.parent / "missing-executable"), expected=127)
        self.event("red", id="CA1", expected=2)
        self.call("discard", "launch error")
        self.run_command(1)
        self.event("red", id="CA1")

    def test_review_target_changed_during_review(self):
        self.through_review()
        self.event("review-start")
        (self.root / "app.txt").write_text("changed after reviewer started")
        self.review_result(expected=2)
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_unreported_change_after_review_blocks_verification(self):
        self.through_review()
        (self.root / "app.txt").write_text("unreviewed")
        self.event("read", name="verificacao")
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("discard", "stale target")
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_untracked_change_after_handoff_blocks_close(self):
        self.through_review()
        self.finish()
        (self.root / "new.txt").write_text("not reviewed")
        self.call("check", expected=1)
        self.call("close", "ATENDIDO", "stale", expected=1)

    def test_change_during_verification_blocks_receipt(self):
        self.through_review()
        self.event("read", name="verificacao")
        self.call("run", "--", sys.executable, "-c",
                  "from pathlib import Path; Path('app.txt').write_text('changed')")
        self.event("bootstrap", expected=2)

    def test_ignored_file_not_part_of_target(self):
        (self.root / ".gitignore").write_text("cache/\n")
        self.through_review()
        (self.root / "cache").mkdir()
        (self.root / "cache" / "tmp").write_text("ignored")
        self.finish()
        self.call("close", "ATENDIDO", "checked")

    def test_regression_after_green(self):
        self.through_review()
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.run_command()
        self.event("green", id="CA1", expected=2)
        self.event("regression", ids=["CA1"])
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_prepare_and_rejection_audit(self):
        self.event("read", name="scaffolds")
        self.run_command()
        self.event("prepare")
        self.event("scaffold", environment=True)
        self.event("tdd")
        self.event("red", id="CA1", expected=2)
        rows = [json.loads(line) for line in (self.path.parent / "rejections.jsonl").read_text().splitlines()]
        self.assertEqual(rows[-1]["action"], "event")
        self.assertIn("evento sem comandos capturados", rows[-1]["reason"])
        self.assertIn("at", rows[-1])
        self.assertIn("at", json.loads(self.path.read_text().splitlines()[0]))

    def test_agent_cannot_supply_fingerprint(self):
        self.through_review()
        self.event("review-start", target="a" * 64, expected=2)
        self.event("review-start")
        self.review_result()

    def test_scaffold_requires_preparation(self):
        self.event("read", name="scaffolds")
        self.event("scaffold", environment=True, expected=2)

    def test_regression_cannot_replace_initial_green(self):
        self.event("tdd")
        self.run_command()
        self.event("regression", ids=["CA1"], expected=2)

    def test_tracked_deletion_after_handoff(self):
        subprocess.run(["git", "add", "app.txt"], cwd=self.root, check=True)
        self.through_review()
        self.finish()
        (self.root / "app.txt").unlink()
        self.call("check", expected=1)

    def test_symlink_fails_closed(self):
        self.through_review()
        (self.root / "link").symlink_to(self.root / "app.txt")
        self.event("review-start", expected=2)

    def test_review_start_requires_regression_after_change(self):
        self.through_review()
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.event("review-start", expected=2)


    def step(self, kind, code=0, ca=None, ref="fixture step", expected=None):
        args = ["--ref", ref]
        if ca is not None:
            args += ["--ca", ca]
        return self.call(kind, *args, "--", sys.executable, "-c",
                         f"print('fixture output'); raise SystemExit({code})",
                         expected=code if expected is None else expected)

    def test_invalid_change_rejected_immediately(self):
        self.event("tdd")
        before = self.path.read_bytes()
        self.event("change", ids=["CA1"], material=True, environment=False, expected=2)
        self.assertEqual(self.path.read_bytes(), before)
        self.event("test-write", ids=["CA1"])
        self.step("red", 1, "CA1")
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.step("green", ca="CA1")

    def test_shared_red_green_and_typed_closure(self):
        self.path.unlink()
        self.call("init", data={"criteria": [{"id": cid, "kind": "new"} for cid in ("CA1", "CA3")],
                                "ref": "plan"})
        self.event("read", name="scaffolds")
        self.step("prepare", ref="scaffold generation")
        self.step("prepare", ref="import and install")
        self.event("scaffold", environment=True)
        self.event("tdd")
        self.event("test-write", ids=["CA1", "CA3"])
        self.step("red", 1, "CA1,CA3")
        self.event("change", ids=["CA1", "CA3"], material=True, environment=False)
        self.step("green", ca="CA1,CA3")
        self.step("preflight")
        self.event("read", name="revisao")
        self.event("review-start")
        self.review_result()
        self.event("read", name="verificacao")
        self.step("bootstrap", ref="clean install")
        self.step("bootstrap", ref="clean HTTP")
        self.step("verify")
        self.event("handoff")
        self.call("close", "ATENDIDO", "workflow checked")
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        for kind in ("red", "green"):
            entries = [r for r in rows if r.get("event", {}).get("kind") == kind]
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["event"]["ids"], ["CA1", "CA3"])

    def test_typed_invalid_transition_does_not_execute(self):
        self.event("tdd")
        before = self.path.read_bytes()
        self.step("green", ca="CA1", expected=2)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse((self.path.parent / "command-0001.log").exists())

    def test_typed_failure_preserves_previous_preparation(self):
        self.event("read", name="scaffolds")
        self.step("prepare", ref="generation")
        self.step("prepare", 7, ref="install")
        self.step("prepare", ref="install")
        self.event("scaffold", environment=True)
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertEqual([r["exit"] for r in rows if r["type"] == "result"], [0, 7, 0])
        self.assertEqual(len([r for r in rows if r.get("event", {}).get("kind") == "prepare"]), 2)

    def test_failed_final_step_blocks_handoff_until_retry(self):
        self.through_review()
        self.event("read", name="verificacao")
        self.step("bootstrap")
        self.step("verify", ref="tests")
        self.step("verify", 1, ref="lint")
        self.event("handoff", expected=2)
        self.step("verify", ref="lint")
        self.event("handoff")
        self.call("close", "ATENDIDO", "workflow checked")

    def test_test_edit_invalidates_red(self):
        self.event("tdd")
        self.event("test-write", ids=["CA1"])
        self.step("red", 1, "CA1")
        self.event("test-write", ids=["CA1"])
        self.event("change", ids=["CA1"], material=True, environment=False, expected=2)
        self.step("red", 1, "CA1")
        self.event("change", ids=["CA1"], material=True, environment=False)

    def test_manual_close_is_not_automatic_consistency(self):
        self.call("close", "PENDENTE", "missing evidence", expected=1)
        self.call("close-manual", "--authorization", "explicit user reference",
                  "--ref", "workflow evidence and limitations")
        self.assertIn("G4 MANUAL", self.call("check", expected=1))
        self.event("tdd", expected=2)

    def test_typed_red_launch_failure_requires_retry(self):
        self.event("tdd")
        self.call("red", "--ref", "expected missing route", "--ca", "CA1", "--",
                  str(self.path.parent / "missing-executable"), expected=127)
        self.event("change", ids=["CA1"], material=True, environment=False, expected=2)
        self.step("red", 1, "CA1", ref="expected missing route")
        self.event("change", ids=["CA1"], material=True, environment=False)

    def test_reject_red_for_wrong_failure_reason(self):
        self.event("tdd")
        self.step("red", 1, "CA1")
        self.event("red-reject", ids=["CA1"])
        self.event("change", ids=["CA1"], material=True, environment=False, expected=2)
        self.step("red", 1, "CA1")
        self.event("change", ids=["CA1"], material=True, environment=False)

    def test_verify_before_required_bootstrap_rejected_immediately(self):
        self.through_review()
        self.event("read", name="verificacao")
        before = self.path.read_bytes()
        self.step("verify", expected=2)
        self.assertEqual(self.path.read_bytes(), before)
        self.step("bootstrap")
        self.step("verify")
        self.event("handoff")
