"""MEL-123: a resumed session finds the one open journal of the project, or is told why it cannot."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_inventory_baseline_0721 import ORIGIN, SCRIPT, JournalFlow, committed_repo, signed


class Active(JournalFlow, unittest.TestCase):
    def setUp(self):
        super().setUp()
        env = patch.dict(os.environ, {"XDG_STATE_HOME": str(self.state / "xdg")})
        env.start()
        self.addCleanup(env.stop)
        self.dir = self.state / "xdg/sdd-forge/journals"

    def open(self, name, *extra, criterion="CA1"):
        self.journal = self.dir / name / "journal.jsonl"
        self.journal.parent.mkdir(parents=True, mode=0o700)
        return self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations",
                         "core-only", "--profile", "light", "--criterion", criterion + ":manual", "--ref", "plan", *extra)

    def active(self, expected, *args, script=SCRIPT):
        before = {p: p.read_bytes() for p in self.dir.rglob("*") if p.is_file() and os.access(p, os.R_OK)}
        p = subprocess.run([sys.executable, str(script), "active", "--root", str(self.root), *args],
                           cwd=self.state, text=True, capture_output=True)
        self.assertEqual(expected, p.returncode, p.stdout + p.stderr)
        self.assertEqual("", p.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        return p.stdout

    def test_none_then_one_then_closed(self):
        self.assertIn("NENHUM JOURNAL ATIVO", self.active(1))
        self.open("a")
        out = self.active(0)
        self.assertIn(str(self.journal), out)
        self.assertIn("PRÓXIMA AÇÃO", out)
        self.review()
        self.assertIn("verify", self.active(0))
        self.finish()
        self.assertIn("NENHUM JOURNAL ATIVO", self.active(1))

    def test_several_are_listed_never_chosen(self):
        self.open("a", "--no-task", "x", criterion="F001-T001-CA01")
        first = self.journal
        self.open("b", "--no-task", "x", criterion="F001-T002-CA01")
        out = self.active(2)
        self.assertIn(str(first), out)
        self.assertIn(str(self.journal), out)
        self.assertIn(str(first), self.active(0, "--task", "F001-T001"))
        out = self.active(1, "--task", "F001-T009")
        self.assertIn("para a tarefa F001-T009", out)
        self.assertIn(str(first), out)  # still open: a mistyped ID must not lead to a duplicate
        for wrong in ("T001", "f001-t001", "F001-T001-CA01", " F001-T001"):
            self.assertIn("ID inválido", self.active(2, "--task", wrong))
        self.open("c")
        self.assertIn(str(self.journal), self.active(0, "--task", "F001-T001"))  # unlinked: said, not hidden
        self.assertIn(str(self.journal), self.active(2, "--task", "F001-T009"))

    def test_other_work_is_shown_not_assumed(self):
        self.open("a", "--no-task", "x", criterion="F001-T001-CA01")
        first, before = self.journal, self.journal.read_bytes()
        out = self.active(3)
        self.assertIn("F001-T001", out)
        self.assertIn("--use " + str(first), out)
        self.open("b", "--demand", "corrigir rodapé")
        second = self.journal
        out = self.active(2)
        self.assertIn("corrigir rodapé", out)
        self.assertIn("--use CAMINHO", out)
        self.assertIn("corrigir rodapé", self.active(0, "--use", str(second)))
        self.assertIn("rode active --root . --use", self.active(0, "--task", "F001-T001"))  # the other one is chosen
        self.assertNotIn("AVISO", self.active(0, "--use", str(first)))
        self.assertEqual(before, first.read_bytes())

    def test_other_identified_works_offer_a_way_for_documents(self):
        self.open("a", "--demand", "frete grátis")
        for journals in ("one", "two"):
            with self.subTest(journals):
                if journals == "two":
                    self.open("b", "--demand", "quantidade no resumo")
                out = self.active(3 if journals == "one" else 2)
                self.assertIn("só documentos", out)
                self.assertIn("--demand", out)
                self.assertNotIn("RETOMADA RECUSADA", out)

    def test_real_ambiguity_is_still_a_refusal(self):
        self.open("a", "--demand", "frete grátis")
        with self.journal.open("rb") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.open("b", "--demand", "outra")
            out = self.active(2)
        self.assertIn("RETOMADA RECUSADA", out)
        self.assertNotIn("só documentos", out)

    def test_only_an_open_journal_of_the_project_can_be_chosen(self):
        self.open("a", "--demand", "corrigir rodapé")
        for wrong in (self.state / "nada.jsonl", self.dir / "b/journal.jsonl"):
            self.assertIn("--use exige", self.active(2, "--use", str(wrong)))
        self.call("abandon", "--ref", "x")
        self.assertIn("--use exige", self.active(2, "--use", str(self.journal)))

    def test_recorded_decisions_are_shown_with_their_validity(self):
        self.open("a", "--demand", "corrigir rodapé")
        self.mark("waiver-decision", "--waiver", "unlinked", "--answer", "sem tarefa, sim")
        out = self.active(0, "--use", str(self.journal))
        self.assertIn('PLANO REGISTRADO NO INIT: "plan"', out)
        self.assertIn('"sem tarefa, sim" (vale para o alvo atual)', out)
        self.assertIn('"sem tarefa, sim" (vale para o alvo atual)', self.active(3))
        (self.root / "a.txt").write_text("mudou")
        self.assertIn("alvo antigo", self.active(0, "--use", str(self.journal)))

    def test_other_project_is_ignored(self):
        self.open("a")
        self.root = self.state / "outro"
        committed_repo(self.root)
        self.assertIn("NENHUM JOURNAL ATIVO", self.active(1))

    def test_unreadable_or_corrupt_journal_is_refused_and_named(self):
        self.open("a")
        self.journal.write_text(self.journal.read_text() + "{quebrado\n")
        self.assertIn(str(self.journal), self.active(2))
        self.journal.write_text("lixo\n")
        self.assertIn(str(self.journal), self.active(2))
        self.journal.unlink()
        self.journal.symlink_to(self.state / "journal.jsonl")
        self.assertIn(str(self.journal), self.active(2))

    def test_folder_without_permission_is_not_reported_as_none(self):
        self.open("a")
        for folder in (self.journal.parent, self.dir, self.dir.parent):
            with self.subTest(folder=folder.name):
                folder.chmod(0)
                try:
                    p = subprocess.run([sys.executable, str(SCRIPT), "active", "--root", str(self.root)],
                                       text=True, capture_output=True)
                finally:
                    folder.chmod(0o700)
                self.assertEqual(2, p.returncode, p.stdout + p.stderr)
                self.assertIn(str(folder), p.stdout)

    def test_other_files_beside_a_journal_are_ignored(self):
        self.open("a")
        (self.journal.parent / "transcricao.jsonl").write_text("{}\n")
        (self.dir / "solto.txt").write_text("x")
        self.active(0)

    def next(self, **kwargs):
        return self.active(0, **kwargs).split("PRÓXIMA AÇÃO: ")[1]

    def review_open(self):
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        return self.mark("review-start")

    def blocked(self):
        started = self.review_open()
        a, b = self.state / "standards.txt", self.state / "spec.txt"
        a.write_text(signed(started, "Standards\nSDD-REVIEW: BLOCKED\n"))
        b.write_text(signed(started, "Spec\nSDD-REVIEW: PASS\n"))
        self.call("review-result", "--standards", "a", "--spec", "b",
                  "--standards-file", str(a), "--spec-file", str(b), "--ref", "review", *ORIGIN, expected=1)

    def test_blocked_review_asks_for_the_fix_then_for_a_new_round(self):
        self.open("a")
        self.blocked()
        self.assertIn("BLOQUEADA", self.next())
        (self.root / "a.txt").write_text("corrigido\n")
        self.assertIn("registre change", self.next())
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.assertNotIn("registre change", self.next())
        self.mark("manual", "--ca", "CA1")
        self.assertIn("review-start", self.next())
        self.mark("review-start")
        self.assertIn("review-result", self.next())  # open round: not the fix of the previous one again
        self.mark("review-interrupted", "--reason", "other", expected=1)
        self.assertIn("review-start", self.next())

    def test_recorded_change_after_a_passed_review_goes_to_a_new_round(self):
        self.open("a")
        self.review()
        self.call("verify", "--ref", "v", "--", sys.executable, "-c", "raise SystemExit(1)", expected=1)
        self.assertIn("repita a tentativa", self.next())
        (self.root / "a.txt").write_text("corrigido\n")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.assertIn("evidência dos critérios", self.next())
        self.mark("manual", "--ca", "CA1")
        self.assertIn("review-start", self.next())
        self.mark("review-start")

    def test_failed_clean_sequence_restarts_from_the_first_step(self):
        self.open("a")
        self.review()
        copy = self.state / "copia"
        copy.mkdir()
        shutil.copy2(self.root / "a.txt", copy)
        for ref, code, expected in (("prep", "pass", 0), ("up", "raise SystemExit(1)", 1)):
            self.call("bootstrap", "--clean-copy", str(copy), "--copy-path", "a.txt", "--ref", ref, "--",
                      sys.executable, "-c", code, expected=expected)
        self.assertIn("desde o primeiro passo", self.next())

    def test_file_changed_during_a_round_interrupts_it_first(self):
        self.open("a")
        self.review_open()
        (self.root / "a.txt").write_text("x\n")
        self.assertIn("review-interrupted", self.next())
        self.mark("review-interrupted", "--reason", "other", expected=1)
        self.assertIn("registre change", self.next())

    def test_file_changed_after_handoff_reopens_first(self):
        self.open("a")
        self.review()
        self.finish(close=False)
        self.assertIn("close", self.next())
        (self.root / "a.txt").write_text("x\n")
        self.assertIn("reopen", self.next())
        self.call("reopen", "x")
        self.assertIn("registre change", self.next())

    def test_changed_skill_with_an_open_round_or_receipt_cannot_be_updated(self):
        tool = self.state / "skill"
        shutil.copytree(SCRIPT.parents[1], tool)
        self.open("a", "--reference-evidence", "--tool-evidence")
        (tool / "references/revisao.md").write_text("outra versão")
        script = tool / "scripts/check-execution.py"
        self.assertIn("tool-update", self.next(script=script))
        self.review_open()
        out = self.next(script=script)
        self.assertNotIn("tool-update", out)
        self.assertIn("abandon", out)

    def test_journal_in_use_is_not_resumed(self):
        self.open("a")
        with self.journal.open("r+b") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.assertIn("em uso", self.active(2))
        self.active(0)

    def test_init_warns_when_the_journal_will_not_be_found(self):
        self.assertNotIn("AVISO: journal fora", self.open("a", "--demand", "outro trabalho"))
        self.journal = self.state / "solto.jsonl"
        self.assertIn("active não o encontra", self.call(
            "init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
            "--profile", "light", "--criterion", "CA1:manual", "--ref", "plan"))

    def test_abandon_ends_a_stuck_journal_without_approving(self):
        self.open("a")
        self.mark("manual", "--ca", "CA1")
        row = {"type": "start", "seq": 1, "argv": ["x"], "cwd": str(self.root)}
        with self.journal.open("a") as stream:  # the process died during the command
            stream.write(json.dumps(row) + "\n")
        self.assertIn("abandon", self.active(0))
        self.mark("tdd", expected=2)
        self.call("abandon", "--ref", " ", expected=2)
        self.assertIn("não aprova", self.call("abandon", "--ref", "sessão interrompida"))
        self.assertIn("NENHUM JOURNAL ATIVO", self.active(1))
        self.assertIn("ABANDONADO", self.call("check", expected=1))
        self.assertEqual("ABANDONADO", json.loads(self.call("report", expected=1))["g4"])
        self.assertEqual("ABANDONADO", json.loads(self.call("report", "--resume", expected=1))["g4"])
        self.assertIn("ATENDIDO", self.call("check", "--historical", expected=1))
        self.call("close", "ATENDIDO", "x", expected=2)
        self.call("record-delivery", "--ref", "x", expected=2)


if __name__ == "__main__":
    unittest.main()
