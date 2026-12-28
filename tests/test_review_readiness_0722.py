"""MEL-119 readiness before reviewers are spent; MEL-112 Ponytail declared before writing."""
import json
import re
import shutil
import unittest

from test_distribution import SKILLS
from test_inventory_baseline_0721 import JournalFlow

CID = "F001-T001-CA01"


class Readiness(JournalFlow, unittest.TestCase):
    def begin(self, status="Em andamento", evidence="- CA01: aprovado no comando 1.", *init):
        self.journal.unlink()
        self.earlier("--observe-writes", "--review-verdicts", "--target-evidence",
                     "--criterion", CID + ":manual", "--ref", "plan", *init)
        self.task = self.root / "docs/features/F001-x/tasks/F001-T001-y/task.md"
        self.task.parent.mkdir(parents=True)
        self.write(status, evidence)

    def write(self, status, evidence):
        self.task.write_text(f"# F001-T001 — Y\n\n- Status: {status}\n\n## Critérios de aceite\n"
                             f"- [ ] {CID} — y (Origem: técnica)\n\n## Evidências e bloqueios\n{evidence}\n")
        self.mark("change", "--ca", CID, "--material", "no", "--environment", "no",
                  "--path", self.task.relative_to(self.root).as_posix())
        self.mark("manual", "--ca", CID)
        self.mark("read", "--name", "revisao")

    def test_e4_t001_round_5_noncanonical_status_is_caught_before_review(self):
        self.begin(status="Em andamento, revisão 4")
        before = self.journal.read_bytes()
        self.assertIn("status de tarefa fora do formato canônico", self.mark("review-start", expected=2))
        self.assertEqual(before, self.journal.read_bytes())
        self.write("Em andamento", "- CA01: ok no comando 1.")
        self.mark("review-start")

    def test_e4_t002_round_1_missing_evidence_is_caught_before_review(self):
        self.begin(evidence="<!-- CA01 -->\nJournal privado: x.")
        out = self.mark("review-start", expected=2)
        self.assertIn("sem evidência registrada em", out)
        self.assertIn(CID, out)
        self.write("Em andamento", f"- {CID}: ok no comando 1.")
        self.mark("review-start")

    def test_crlf_record_is_read_like_lf(self):
        self.begin()
        self.task.write_bytes(self.task.read_bytes().replace(b"\n", b"\r\n"))
        self.mark("change", "--ca", CID, "--material", "no", "--environment", "no",
                  "--path", self.task.relative_to(self.root).as_posix())
        self.mark("manual", "--ca", CID)
        self.mark("review-start")

    def test_section_only_inside_comment_has_a_clear_refusal(self):
        self.begin(evidence="CA01 ok")
        self.task.write_text(self.task.read_text().replace("## Evidências", "<!--\n## Evidências") + "-->\n")
        self.assertIn("comentário ou bloco de código", self.mark("review-start", expected=2))

    def test_earlier_journal_with_several_ids(self):
        """Mixed with a short ID: still bound. Two tasks: unbound, and check/report say so."""
        for extra, term in (("CA2", "status de tarefa"), ("F001-T009-CA01", None)):
            with self.subTest(extra=extra):
                shutil.rmtree(self.root / "docs", ignore_errors=True)
                self.begin(status="Em revisão")
                rows = self.journal.read_text().splitlines()
                header = json.loads(rows[0])
                header["criteria"].append({"id": extra, "kind": "manual"})
                self.journal.write_text("\n".join([json.dumps(header), *rows[1:]]) + "\n")
                self.mark("manual", "--ca", extra)
                out = self.mark("review-start", expected=2 if term else 0)
                self.assertIn(term or "sem vínculo com a tarefa", out)
                if not term:
                    self.assertIn("vínculo", " ".join(json.loads(self.call("report", expected=1))["waivers"]))

    def test_unbound_task_is_refused_before_any_work(self):
        self.journal.unlink()
        args = ("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                "--profile", "light", "--criterion", CID + ":manual", "--ref", "plan")
        self.assertIn("F001-T001", self.call(*args, expected=2))
        self.assertFalse(self.journal.exists())
        self.call(*args, "--no-task", "tarefa em tracker externo")

    def test_unbound_journal(self):
        """Declared integrations: refused. Earlier journals: allowed, but said out loud."""
        for init, code in ((("--integrations", "core-only", "--profile", "light"), 2), ((), 0)):
            with self.subTest(init=init):
                self.journal.unlink()
                shutil.rmtree(self.root / "docs", ignore_errors=True)
                flags = ("--observe-writes", "--review-verdicts", "--target-evidence",
                         "--criterion", "CA1:manual", "--ref", "plan")
                if init:
                    self.call("init", *flags, *init)
                else:
                    self.earlier(*flags)
                self.task = self.root / "docs/features/F001-x/tasks/F001-T001-y/task.md"
                self.task.parent.mkdir(parents=True)
                self.task.write_text("# F001-T001 — Y\n")
                self.mark("change", "--ca", "CA1", "--material", "no", "--environment", "no",
                          "--path", self.task.relative_to(self.root).as_posix())
                self.mark("manual", "--ca", "CA1")
                self.mark("read", "--name", "revisao")
                self.assertIn("sem vínculo com a tarefa", self.mark("review-start", expected=code))

    def test_evidence_under_subheadings_counts(self):
        self.begin(evidence="### CA01\n```sh\n# comando 1\n```\nAprovado.")
        self.mark("review-start")

    def test_evidence_outside_the_section_does_not_count(self):
        self.begin(evidence="Pendente\n\n## Notas\nCA01 ok.")
        self.assertIn("sem evidência registrada em", self.mark("review-start", expected=2))

    def test_missing_section_is_caught(self):
        self.begin()
        self.task.write_text(self.task.read_text().replace("## Evidências e bloqueios", "## Notas"))
        self.assertIn("seção canônica ausente", self.mark("review-start", expected=2))

    def test_task_without_document_is_not_blocked(self):
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.mark("review-start")


class Ponytail(JournalFlow, unittest.TestCase):
    def begin(self, mode, kind="manual"):
        self.journal.unlink()
        flags = ("--observe-writes", "--review-verdicts", "--target-evidence", "--criterion", f"CA1:{kind}",
                 "--ref", "plan")
        if mode:
            self.call("init", *flags, "--integrations", mode, "--profile", "light")
        else:
            self.earlier(*flags)

    def code(self, *args, expected=0):
        return self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "yes",
                         "--path", "a.txt", expected=expected)

    def test_complete_mode_blocks_first_write(self):
        self.begin("complete")
        (self.root / "a.txt").write_text("compose")
        before = self.journal.read_bytes()
        self.assertIn("ponytail", self.code(expected=2))
        self.assertEqual(before, self.journal.read_bytes())
        self.mark("ponytail")
        self.code()

    def test_complete_mode_blocks_first_test(self):
        self.begin("complete", "new")
        self.mark("tdd")
        (self.root / "b.txt").write_text("test")
        self.assertIn("ponytail", self.mark("test-write", "--ca", "CA1", "--path", "b.txt", expected=2))

    def admin(self, name, expected=0):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
        return self.mark("change", "--material", "no", "--environment", "no", "--path", name, expected=expected)

    def test_administrative_change_is_only_documentation(self):
        for mode in ("complete", "core-only"):
            with self.subTest(mode=mode):
                self.begin(mode)
                self.admin(f"docs/{mode}.md")
                for name in (f"{mode}.py", f"docs/{mode}.py", f"{mode}.md"):
                    before = self.journal.read_bytes()
                    self.assertIn("docs/**/*.md", self.admin(name, expected=2))
                    self.assertEqual(before, self.journal.read_bytes())
        self.begin("complete")
        self.mark("ponytail")
        self.admin("late.py", expected=2)  # declaring the skill does not make code administrative

    def test_mode_requires_the_check_of_undeclared_writes(self):
        self.journal.unlink()
        for flags in ((), ("--observe-writes",), ("--observe-writes", "--review-verdicts")):
            self.assertIn("--target-evidence", self.call("init", *flags, "--integrations", "complete", "--profile", "light",
                                                         "--criterion", "CA1:manual", "--ref", "plan", expected=2))

    def test_undeclared_write_cannot_reach_review(self):
        self.begin("complete")
        (self.root / "hidden.py").write_text("x = 1")
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.mark("review-start", expected=2)

    def test_check_names_missing_declaration(self):
        for mode, term in (("complete", "sem evento ponytail"), (None, "integrações não declaradas")):
            self.begin(mode)
            self.assertIn(term, " ".join(json.loads(self.call("report", expected=1))["waivers"]))

    def test_core_only_and_previous_journals_are_exempt(self):
        for mode in ("core-only", None):
            with self.subTest(mode=mode):
                self.begin(mode)
                (self.root / "a.txt").write_text(str(mode))
                self.code()

    def test_report_shows_mode_as_declaration(self):
        self.begin("complete")
        self.mark("ponytail")
        got = json.loads(self.call("report", expected=1))["integrations"]
        self.assertEqual((got["mode"], got["ponytail"]), ("complete", "declared"))
        self.assertIn("não prova", got["limit"])


class Contract(unittest.TestCase):
    def test_order_and_verdict_are_in_the_loaded_skill(self):
        skill = (SKILLS / "sdd-implement/SKILL.md").read_text()
        for term in ("read revisao → review-start → disparar os dois eixos", "`SDD-REVIEW: PASS` ou `SDD-REVIEW: BLOCKED`"):
            self.assertIn(term, skill)
        evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.assertIn("--integrations complete", evidence)
        self.assertIn("check-skill-trace.py", evidence)
        example = evidence.split("--integrations complete --profile standard --criterion", 1)[1].split("~~~\n", 1)[0]
        self.assertIn('python3 "$S" ponytail "$J"', example)
        self.assertIsNone(re.search(r"(?:--ca|--criterion) CA\d", evidence), "exemplo com ID curto")


if __name__ == "__main__":
    unittest.main()
