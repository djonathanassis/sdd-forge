"""I6-R3: a new journal of the same work shows what the abandoned one left open."""
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_inventory_baseline_0721 import ORIGIN, SCRIPT, JournalFlow, signed

CID = "F001-T001-CA01"
CHECK = "import app; assert app.total() == 3, 'total deve ser 3'\n"


class Work(JournalFlow):
    """Journals in the standard folder, for one task whose behavior is app.total()."""

    def setUp(self):
        super().setUp()
        env = patch.dict(os.environ, {"XDG_STATE_HOME": str(self.state / "xdg")})
        env.start()
        self.addCleanup(env.stop)

    def open(self, name, *extra, cid=CID, kind="new", expected=0):
        self.journal = self.state / "xdg/sdd-forge/journals" / name / "journal.jsonl"
        self.journal.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        return self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--red-evidence",
                         "--criterion-evidence", "--attempt-evidence", "--integrations", "core-only", "--profile", "light",
                         "--criterion", f"{cid}:{kind}", "--ref", "plan", *(["--no-task", "x"] if cid.startswith("F0") else []),
                         *extra, expected=expected)

    def python(self, action, *extra, expected=0):
        return self.call(action, "--ca", CID, "--ref", "total", *extra, "--", sys.executable, "-B", "check.py", expected=expected)

    def change(self, name, text, expected=0):
        path = self.root / name
        path.unlink() if text is None else path.write_text(text)
        return self.mark("change", "--ca", CID, "--material", "yes", "--environment", "no", "--path", name, expected=expected)

    def implement(self):
        self.mark("tdd")
        (self.root / "check.py").write_text(CHECK)
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.python("red", "--failure-kind", "functional", "--expect-failure", "No module named 'app'", expected=1)
        self.change("app.py", "def total():\n    return 3\n")
        self.python("green")

    def round(self, verdict="PASS"):
        self.mark("read", "--name", "revisao")
        started = self.mark("review-start")
        for axis in ("standards", "spec"):
            (self.state / axis).write_text(signed(started, f"{axis}\nSDD-REVIEW: {verdict}\n"))
        self.call("review-result", "--standards", "a", "--spec", "b", "--standards-file", str(self.state / "standards"),
                  "--spec-file", str(self.state / "spec"), "--ref", "x", *ORIGIN, expected=int(verdict != "PASS"))
        return started

    def verified(self):
        self.mark("read", "--name", "verificacao")
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")

    def ack(self, expected=1):
        return json.loads(self.call("report", expected=expected))["notices"]["sha256"]


class Continuity(Work, unittest.TestCase):
    def test_blocked_review_and_removed_test_follow_the_task(self):
        self.open("a")
        self.implement()
        self.round("BLOCKED")
        self.call("abandon", "--ref", "recomeçar")
        first = self.journal
        (self.root / "check.py").unlink()
        (self.root / "app.py").unlink()
        out = self.open("b")
        for text in (str(first), "revisão bloqueada", "app.py (removido), check.py (removido)", "recomeçar"):
            self.assertIn(text, out)
        self.implement()
        self.assertIn("check.py (removido)", self.round())
        self.verified()
        self.assertIn("--ack-notices", self.mark("handoff", expected=2))
        self.assertIn("--ack-notices", self.mark("handoff", "--ack-notices", "0" * 64, expected=2))
        sha = json.loads(self.call("report", expected=1))["rejections"]["snapshot"]["sha256"]
        self.mark("handoff", "--ack-notices", self.ack(), "--ack-rejections", sha)
        self.call("close", "ATENDIDO", "checked", "--no-delivery", "x")
        self.open("c")  # an approved journal settles the earlier ones
        self.assertEqual([], json.loads(self.call("report", expected=1))["notices"]["previous"])

    def test_unchanged_green_needs_only_a_new_regression_run(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn("basta regression", self.open("b"))
        self.mark("tdd")
        self.mark("read", "--name", "revisao")
        self.assertIn("evidência", self.mark("review-start", expected=2))
        self.python("regression")
        self.round()
        self.verified()
        self.mark("handoff", "--ack-rejections",
                  json.loads(self.call("report", expected=1))["rejections"]["snapshot"]["sha256"])

    def test_new_slice_after_an_inherited_green_has_its_own_red(self):
        self.open("a")
        self.implement()
        self.round("BLOCKED")
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn("basta regression", self.open("b"))
        self.mark("tdd")
        red = ("red", "--failure-kind", "functional", "--expect-failure", "total aceita desconto")
        self.python(*red, expected=2)  # the unchanged test proves nothing new
        (self.root / "check.py").write_text(CHECK + "assert app.total(1) == 2, 'total aceita desconto'\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.call("red", "--ca", CID, "--ref", "desconto", "--failure-kind", "functional", "--expect-failure",
                  "takes 0 positional arguments", "--", sys.executable, "-B", "check.py", expected=1)
        self.change("app.py", "def total(discount=0):\n    return 3 - discount\n")
        self.call("green", "--ca", CID, "--ref", "desconto", "--", sys.executable, "-B", "check.py")
        self.round()
        items = json.loads(self.call("report", expected=1))["notices"]["items"]
        self.assertFalse([item for item in items if "sem novo Red" in item or "sem um novo Red" in item], items)

    def test_code_changed_before_the_test_still_refuses_the_red(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        self.open("b")
        self.mark("tdd")
        self.change("app.py", "def total(discount=0):\n    return 3 - discount\n")
        (self.root / "check.py").write_text(CHECK + "assert app.total(1) == 9, 'desconto'\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.assertIn("Red deve preceder", self.python("red", "--failure-kind", "functional", "--expect-failure", "desconto'", expected=2))

    def test_success_that_never_needed_a_red_is_not_inherited(self):
        for action in ("regression", "green"):
            with self.subTest(action=action):
                self.open(action, kind="regression")
                self.mark("tdd")
                (self.root / "check.py").write_text(CHECK)
                self.mark("test-write", "--ca", CID, "--path", "check.py")
                self.change("app.py", "def total():\n    return 3\n")
                self.python(action)
                for name in "bc":
                    self.call("abandon", "--ref", "recomeçar")
                    self.assertNotIn("basta regression", self.open(action + name))
                    self.mark("tdd")
                    self.assertIn("não substitui primeiro Red/Green", self.python("regression", expected=2))
                self.call("abandon", "--ref", "fim")
                (self.root / "check.py").unlink()
                (self.root / "app.py").unlink()
                shutil.rmtree(self.state / "xdg")  # the next case is another project history

    def test_regression_after_a_green_keeps_the_inheritance(self):
        self.open("a")
        self.implement()
        self.python("regression")
        for name in "bc":
            self.call("abandon", "--ref", "recomeçar")
            self.assertIn("basta regression", self.open(name))
            self.mark("tdd")
            self.python("regression")

    def test_unused_restart_keeps_the_inherited_green(self):
        self.open("a")
        self.implement()
        for name in "bc":
            self.call("abandon", "--ref", "recomeçar")
            self.assertIn("basta regression", self.open(name))
        self.mark("tdd")
        self.python("regression")

    def test_green_is_not_inherited_when_files_changed(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        (self.root / "app.py").write_text("def total():\n    return 1 + 2\n")
        self.assertIn("app.py (alterado)", self.open("b"))
        self.mark("tdd")
        self.assertIn("não substitui primeiro Red/Green", self.python("regression", expected=2))

    def test_chain_keeps_every_attempt(self):
        self.open("a")
        self.implement()
        self.round("BLOCKED")
        for name in "bc":
            self.call("abandon", "--ref", "fim de " + str(self.journal.parent.name))
            self.open(name)
        report = json.loads(self.call("report", expected=1))["notices"]
        self.assertEqual(["a", "b"], [Path(item["path"]).parent.name for item in report["previous"]])
        self.assertIn("revisão bloqueada", report["items"][0])

    def test_edited_earlier_journal_blocks_and_missing_one_is_shown(self):
        self.open("a")
        self.call("abandon", "--ref", "x")
        first = self.journal
        self.open("b")
        with first.open("a") as stream:
            stream.write("\n")
        self.assertIn("foi alterado", self.call("check", expected=1))
        first.unlink()
        self.assertNotIn("foi alterado", self.call("check", expected=1))
        self.assertEqual("indisponível", json.loads(self.call("report", expected=1))["notices"]["previous"][0]["status"])

    def test_same_work_cannot_have_two_open_journals(self):
        self.open("a")
        self.assertIn("continue nele", self.open("b", expected=2))
        self.open("b", cid="F001-T002-CA01")
        self.open("c", "--demand", "corrigir rodapé", cid="CA1")
        self.assertIn("continue nele", self.open("d", "--demand", "corrigir rodapé", cid="CA1", expected=2))
        self.open("d", "--demand", "corrigir topo", cid="CA1")
        self.assertIn("--demand", self.open("e", "--demand", "x\ny", cid="CA1", expected=2))

    def test_other_demand_in_use_or_unreadable_does_not_block(self):
        self.open("a", "--demand", "corrigir rodapé", cid="CA1")
        first = self.journal
        with first.open("r+b") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.assertIn("mesmo trabalho", self.open("b", "--demand", "corrigir rodapé", cid="CA1", expected=2))
            self.assertIn("em uso", self.open("b", "--demand", "corrigir topo", cid="CA1"))
        first.write_text(first.read_text() + "{quebrado\n")
        self.open("c", "--demand", "corrigir menu", cid="CA1")

    def test_identified_work_stays_where_the_next_init_looks(self):
        folder = self.state / "xdg/sdd-forge/journals/a"
        folder.mkdir(parents=True, mode=0o700)
        folder.parents[1].chmod(0o700)
        for self.journal in (folder / "journal-1.jsonl", self.state / "journal.jsonl", folder.parent / "../journal.jsonl"):
            for work in (("--criterion", CID + ":new", "--no-task", "x"), ("--criterion", "CA1:manual", "--demand", "corrigir rodapé")):
                with self.subTest(journal=self.journal, work=work):
                    self.assertIn("XDG_STATE_HOME", self.call(
                        "init", "--observe-writes", "--review-verdicts", "--target-evidence", "--red-evidence", "--criterion-evidence",
                        "--integrations", "core-only", "--profile", "light", *work, "--ref", "plan", expected=2))
                    self.assertFalse(self.journal.exists())

    def test_edited_journal_stays_altered_in_the_chain(self):
        self.open("a")
        first = self.journal
        self.call("abandon", "--ref", "motivo original")
        self.open("b")
        self.call("abandon", "--ref", "x")
        rows = [json.loads(line) for line in first.read_text().splitlines()]
        rows[0]["at"] = "2099-01-01T00:00:00+00:00"
        first.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.open("c")
        status = {item["path"]: item["status"] for item in json.loads(self.call("report", expected=1))["notices"]["previous"]}
        self.assertEqual("alterado", status[str(first)])

    def test_replaces_takes_only_the_named_journal_and_only_once(self):
        paths = []
        for name in "ab":
            self.open(name, "--demand", name, cid="CA1", kind="manual")
            self.call("abandon", "--ref", "x")
            paths.append(str(self.journal))
        self.open("c", "--replaces", paths[0], cid="CA1", kind="manual")
        self.assertEqual([paths[0]], [item["path"] for item in json.loads(self.call("report", expected=1))["notices"]["previous"]])
        self.mark("manual", "--ca", "CA1")
        self.review()
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.mark("handoff")
        self.call("close", "ATENDIDO", "checked")
        self.assertIn("retire a opção", self.open("d", "--replaces", paths[0], "--demand", "d", cid="CA1", expected=2))

    def test_work_without_task_names_what_it_replaces(self):
        self.open("a", cid="CA1")
        first = str(self.journal)
        self.assertIn("abandon", self.open("b", "--replaces", first, cid="CA1", expected=2))
        self.journal = Path(first)
        self.call("abandon", "--ref", "x")
        self.assertIn("--replaces", self.open("b", cid="CA1", expected=2))
        same = str(Path(first).parent / "../a/journal.jsonl")
        self.open("b", "--replaces", same, cid="CA1")
        self.assertEqual([first], [item["path"] for item in json.loads(self.call("report", expected=1))["notices"]["previous"]])
        self.open("c", "--demand", "outro trabalho", cid="CA1")
        self.assertNotIn(first, self.call("report", expected=1))


class Profile(Work, unittest.TestCase):
    """MEL-122: replacing the journal does not lower the profile of the same work without a recorded human answer."""

    def ended(self, name, profile, *extra, **work):
        out = self.open(name, "--profile", profile, *extra, **work)
        self.call("abandon", "--ref", "recomeçar")
        return out

    def test_lower_profile_is_refused_after_abandoning(self):
        self.ended("a", "strict")
        first = str(self.journal)
        for lower in ("light", "standard"):
            out = self.open("b", "--profile", lower, expected=2)
            for text in ("menor que o strict", first, "--authorization"):
                self.assertIn(text, out)
            self.assertFalse(self.journal.exists())

    def test_same_or_higher_profile_needs_no_answer(self):
        for number, (before, after) in enumerate((("strict", "strict"), ("light", "light"), ("light", "strict"))):
            with self.subTest(before=before, after=after):
                cid = f"F001-T01{number}-CA01"
                self.ended(f"{number}a", before, cid=cid)
                self.open(f"{number}b", "--profile", after, cid=cid)

    def test_recorded_answer_allows_the_reduction_and_stays_visible(self):
        self.ended("a", "strict")
        first = str(self.journal)
        self.assertIn("menor que o strict", self.open("b", "--authorization", " ", expected=2))
        self.open("b", "--authorization", "pode seguir\nem Light")
        for action, code in (("check", 1), ("report", 1)):
            out = self.call(action, expected=code)
            for text in ("reduzido de strict para light", first, "autoria humana não verificada"):
                self.assertIn(text, out)
            self.assertNotIn("\nem Light", out)
        rows = self.journal.read_text().splitlines()
        header = json.loads(rows[0])
        for broken in ({"from": "light"}, {"authorization": " "}, {"paths": []}, {"paths": [None]}, {"extra": "x"}):
            with self.subTest(broken=broken):
                self.journal.write_text(json.dumps(header | {"lowered": header["lowered"] | broken}) + "\n")
                self.assertIn("redução de perfil inválida", self.call("check", expected=2))

    def test_answer_without_a_reduction_is_refused(self):
        self.assertIn("só para reduzir", self.open("a", "--authorization", "sim", expected=2))
        self.ended("a", "light")
        self.assertIn("só para reduzir", self.open("b", "--authorization", "sim", expected=2))

    def test_answer_does_not_go_below_agents_md(self):
        self.ended("a", "strict")
        (self.root / "AGENTS.md").write_text("- Perfil padrão: Strict fixo.\n")
        self.assertIn("AGENTS.md fixa o perfil strict", self.open("b", "--authorization", "sim", expected=2))

    def forget_reduction(self):
        """As a journal opened in a lower profile before the reduction had to be recorded."""
        header, *rows = self.journal.read_text().splitlines()
        header = json.loads(header)
        del header["lowered"]
        self.journal.write_text("\n".join([json.dumps(header), *rows]) + "\n")

    def test_recorded_reduction_becomes_the_new_floor(self):
        self.ended("a", "strict")
        self.ended("b", "strict")
        self.assertIn("menor que o strict", self.open("c", expected=2))
        self.ended("c", "light", "--authorization", "sim")
        self.ended("d", "light")
        self.ended("e", "standard")
        self.assertIn("menor que o standard", self.open("f", expected=2))

    def test_reduction_without_an_answer_does_not_become_the_floor(self):
        self.ended("a", "strict")
        first = str(self.journal)
        self.ended("b", "light", "--authorization", "sim")
        self.forget_reduction()
        self.assertIn("strict de " + first, self.open("c", expected=2))

    def test_replaced_journal_brings_the_profile_of_its_own_chain(self):
        self.ended("a", "strict", cid="CA1")
        first = str(self.journal)
        self.ended("b", "light", "--replaces", first, "--authorization", "sim", cid="CA1")
        self.forget_reduction()
        for work in ([], ["--demand", "corrigir rodapé"]):
            with self.subTest(work=work):
                out = self.open("c", "--replaces", str(self.journal.parents[1] / "b/journal.jsonl"), *work, cid="CA1", expected=2)
                self.assertIn("strict de " + first, out)
        self.open("c", "--replaces", str(self.journal.parents[1] / "b/journal.jsonl"), "--authorization", "sim", cid="CA1")
        self.assertIn("reduzido de strict para light em relação a " + first, self.call("report", expected=1))
        self.open("d", "--demand", "outro trabalho", cid="CA1")

    def test_approved_journal_keeps_the_profile_too(self):
        work = ("--demand", "corrigir rodapé")
        self.approved_strict("a", *work)
        self.assertIn("menor que o strict", self.open("b", *work, cid="CA1", expected=2))

    def approved_strict(self, name, *work):
        self.open(name, "--profile", "strict", *work, cid="CA1", kind="manual")
        self.mark("manual", "--ca", "CA1")
        self.review()
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        for waiver in ("unlinked", "unproven-review"):
            self.mark("waiver-decision", "--waiver", waiver, "--answer", "sim")
        self.mark("handoff")
        self.call("close", "ATENDIDO", "checked")

    def test_one_answer_releases_the_whole_chain(self):
        self.ended("a", "strict", "--demand", "rodapé", cid="CA1", kind="manual")
        paths, work = [str(self.journal)], ("--demand", "rodapé novo")
        self.approved_strict("b", *work, "--replaces", paths[0])
        paths.append(str(self.journal))
        refusal = self.open("c", *work, cid="CA1", expected=2)
        self.ended("c", "light", *work, "--authorization", "sim", cid="CA1")
        self.open("d", *work, cid="CA1")
        for path in paths:  # the person sees everything the answer covers
            self.assertIn("strict de " + path, refusal)

    def test_parallel_demands_keep_their_own_profile(self):
        self.open("a", "--profile", "strict", "--demand", "corrigir rodapé", cid="CA1")
        self.open("b", "--demand", "corrigir topo", cid="CA1")
        for name in "ab":
            self.journal = self.journal.parents[1] / name / "journal.jsonl"
            self.call("abandon", "--ref", "x")
        self.assertIn("menor que o strict", self.open("c", "--demand", "corrigir rodapé", "--independent", "não é o topo", cid="CA1", expected=2))
        self.open("c", "--demand", "corrigir topo", "--independent", "não é o rodapé", cid="CA1")

    def test_regularizing_does_not_declare_a_lower_profile(self):
        self.ended("a", "strict")
        first = str(self.journal)
        self.journal = self.journal.parents[1] / "b/journal.jsonl"
        self.journal.parent.mkdir(mode=0o700)
        self.earlier("--observe-writes", "--review-verdicts", "--target-evidence", "--criterion", CID + ":manual", "--ref", "plan")
        before = self.journal.read_bytes()
        declare = ("--integrations", "core-only", "--authorization", "sim")
        with Path(first).open("r+b") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.assertIn("mesmo trabalho", self.mark("regularize", "--profile", "light", *declare, expected=2))
        self.assertIn("menor que o strict de " + first, self.mark("regularize", "--profile", "light", *declare, expected=2))
        self.assertEqual(before, self.journal.read_bytes())
        self.mark("regularize", "--profile", "strict", *declare)

    def test_answer_for_one_work_does_not_release_another(self):
        journal = lambda name: str(self.journal.parents[1] / name / "journal.jsonl")
        other = {"cid": "CA1"}
        self.ended("a", "strict")
        self.ended("b", "strict", "--demand", "outra", "--independent", "não", **other)
        self.ended("c", "light", "--demand", "outra", "--authorization", "sim, para a outra", "--independent", "não", **other)
        self.assertIn("strict de " + journal("a"), self.open("d", "--replaces", journal("c"), expected=2))
        self.ended("e", "strict", "--demand", "terceira", "--independent", "não", **other)
        self.ended("f", "light", "--authorization", "sim", "--independent", "não")
        self.assertIn("strict de " + journal("e"), self.open("g", "--replaces", journal("e"), "--independent", "não", expected=2))
        self.ended("g", "light", "--replaces", journal("e"), "--authorization", "sim, para as duas", "--independent", "não")
        self.open("h", "--independent", "não")

    def test_close_shows_the_reduction(self):
        work = ("--demand", "corrigir rodapé")
        self.ended("a", "strict", *work, cid="CA1", kind="manual")
        first = str(self.journal)
        self.open("b", *work, "--authorization", "sim", cid="CA1", kind="manual")
        self.mark("manual", "--ca", "CA1")
        self.review()
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.mark("handoff")
        out = self.call("close", "ATENDIDO", "checked")
        self.assertIn("G4 ATENDIDO", out)
        self.assertIn("reduzido de strict para light em relação a " + first, out)


class CriterionKind(Work, unittest.TestCase):
    """I6-R5.1: restarting must not turn a criterion that still owes its Red into something that needs none."""

    def owing(self):
        """Green CA whose code grew afterwards, without a new proof."""
        self.open("a")
        self.implement()
        self.change("app.py", "def total():\n    return 3\n\n\ndef page():\n    return 'no ar'\n")
        self.call("abandon", "--ref", "recomeçar")

    def notices(self):
        return json.loads(self.call("report", expected=1))["notices"]["items"]

    def test_owed_red_does_not_become_regression(self):
        self.owing()
        out = self.open("b", kind="regression", expected=2)
        self.assertIn(CID, out)
        self.assertIn("reclassify", out)
        self.assertFalse(self.journal.exists())
        self.open("b")

    def test_never_started_criterion_still_owes_its_red(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn("reclassify", self.open("b", kind="regression", expected=2))

    def test_debt_crosses_an_intermediate_journal(self):
        self.owing()
        self.open("b")
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))

    def test_debt_crosses_a_journal_of_the_earlier_verifier(self):
        """It accepted the silent change and recorded its predecessor without the kinds."""
        self.owing()
        self.open("b")
        self.call("abandon", "--ref", "recomeçar")
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        rows[0]["criteria"][0]["kind"] = "regression"
        for item in rows[0]["previous"]:
            item.pop("kinds", None), item.pop("discharged", None), item.pop("owing", None)
        self.journal.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.call("check", "--historical", expected=1)
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))

    def test_proven_red_and_green_allow_regression_and_say_so(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        (self.root / "notas.md").write_text("só documento\n")
        self.assertIn("deixou de ser new", self.open("b", kind="regression"))
        self.assertTrue(any(CID in item and "deixou de ser new" in item for item in self.notices()))
        self.assertIn("deixou de ser new", self.call("check", expected=1))
        self.mark("tdd")
        self.python("regression")
        self.call("abandon", "--ref", "recomeçar")
        self.open("c", kind="regression")

    def test_way_out_with_existing_behavior(self):
        self.owing()
        self.open("b")
        self.mark("tdd")
        self.python("red", "--failure-kind", "functional", "--expect-failure", "total deve ser 3", expected=2)
        self.mark("red-reject", "--ca", CID)
        self.mark("reclassify", "--ca", CID, "--authorization", "sim, já existia")
        self.python("regression")
        self.call("abandon", "--ref", "recomeçar")
        self.open("c", kind="regression")

    def test_other_kinds_need_a_recorded_answer(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        for kind in ("environment", "manual"):
            self.assertIn("--kind-authorization", self.open("b", kind=kind, expected=2))
            self.assertIn("--kind-authorization", self.open("b", "--kind-authorization", " ", kind=kind, expected=2))
        self.open("b", "--kind-authorization", "é só documentação", kind="environment")
        self.assertIn("deixa de exigir Red", self.call("check", expected=1))
        self.call("abandon", "--ref", "recomeçar")
        # the answer held for that kind in that journal: it neither expires unseen nor covers regression
        self.assertIn("--kind-authorization", self.open("c", kind="environment", expected=2))
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))
        self.open("c", "--kind-authorization", "é só documentação", kind="environment")
        self.assertIn("deixa de exigir Red", self.call("check", expected=1))

    def test_proven_criterion_needs_an_answer_to_leave_the_tests(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        for kind in ("environment", "manual"):
            self.assertIn("--kind-authorization", self.open("b", kind=kind, expected=2))
        self.open("b", "--kind-authorization", "é conferência", kind="manual")
        self.assertIn("deixa de exigir Red", self.call("check", expected=1))

    def test_registered_document_after_the_green_owes_nothing(self):
        self.open("a")
        self.implement()
        (self.root / "docs").mkdir()
        (self.root / "docs/task.md").write_text("evidência\n")
        self.mark("change", "--ca", CID, "--material", "no", "--environment", "no", "--path", "docs/task.md")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", kind="regression")

    def test_code_registered_without_a_criterion_after_the_green_is_owed(self):
        for environment, code in (("no", 2), ("yes", 0)):
            with self.subTest(environment=environment):
                self.open("a")
                self.implement()
                (self.root / "app.py").write_text("def total():\n    return 3\n\n\ndef page():\n    return 'no ar'\n")
                self.mark("change", "--material", "yes", "--environment", environment, "--path", "app.py")
                self.call("abandon", "--ref", "recomeçar")
                self.open("b", kind="regression", expected=code)
                shutil.rmtree(self.state / "xdg")
                (self.root / "check.py").unlink()
                (self.root / "app.py").unlink()

    def two(self, name, second, kind="new", expected=0):
        return self.open(name, "--criterion", f"{second[0]}:{second[1]}", kind=kind, expected=expected)

    def test_code_without_a_criterion_in_the_second_journal_is_owed(self):
        other = "F001-T001-CA02"
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        (self.root / "notas.md").write_text("x\n")  # nothing is inherited any more
        self.two("b", (other, "new"))
        self.mark("tdd")
        (self.root / "other.py").write_text("import page\n")
        self.mark("test-write", "--ca", other, "--path", "other.py")
        self.call("red", "--ca", other, "--ref", "page", "--failure-kind", "functional", "--expect-failure",
                  "No module named 'page'", "--", sys.executable, "-B", "other.py", expected=1)
        (self.root / "app.py").write_text("def total():\n    return 3\n\n\ndef page():\n    return 'no ar'\n")
        self.mark("change", "--material", "yes", "--environment", "no", "--path", "app.py")
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn(CID, self.two("c", (other, "new"), kind="regression", expected=2))

    def test_code_of_another_criterion_reopens_nothing(self):
        other = "F001-T001-CA02"
        self.two("a", (other, "regression"))
        self.implement()
        (self.root / "outro.py").write_text("x = 1\n")
        self.mark("change", "--ca", other, "--material", "yes", "--environment", "no", "--path", "outro.py")
        self.call("abandon", "--ref", "recomeçar")
        self.two("b", (other, "regression"), kind="regression")

    def test_proof_after_the_approved_journal_pays_what_it_left_out(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", cid="F001-T001-CA09", kind="manual")
        self.close_without("F001-T001-CA09")
        self.open("c")
        self.implement()
        self.call("abandon", "--ref", "recomeçar")
        self.open("d", kind="regression")

    def close_without(self, cid):
        """An approved journal that does not take the owed criterion."""
        self.mark("manual", "--ca", cid)
        self.round()
        self.verified()
        items = json.loads(self.call("report", expected=1))["notices"]["items"]
        self.mark("handoff", *(("--ack-notices", self.ack()) if items else ()))
        self.call("close", "ATENDIDO", "x")

    def test_debt_survives_an_approved_journal_of_another_demand(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", "--demand", "dois", "--replaces", str(self.journal), cid="CA9", kind="manual")
        self.close_without("CA9")
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))
        self.assertIn("continua pendente: " + CID, self.open("c", cid="F001-T001-CA08", kind="manual"))

    def test_answer_for_manual_does_not_release_regression_after_approval(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", "--kind-authorization", "é conferência", kind="manual")
        self.close_without(CID)
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))

    def test_older_proof_does_not_pay_a_newer_debt(self):
        self.open("um", "--demand", "um", cid="CA1")
        first = self.journal
        self.call("abandon", "--ref", "recomeçar")
        self.open("dois", "--demand", "dois", "--independent", "não", cid="CA1")
        self.call("abandon", "--ref", "recomeçar")
        self.open("tres", "--demand", "dois", "--replaces", str(first), cid="CA1")
        previous = json.loads(self.journal.read_text().splitlines()[0])["previous"]
        self.assertEqual(["um", "dois"], [item["path"].split("/")[-2] for item in previous])

    def test_accepted_red_of_a_new_slice_is_owed(self):
        for rejected in (True, False):
            with self.subTest(rejected=rejected):
                self.open("a")
                self.implement()
                (self.root / "check.py").write_text(CHECK + "assert app.total(1) == 2, 'total aceita desconto'\n")
                self.mark("test-write", "--ca", CID, "--path", "check.py")
                self.call("red", "--ca", CID, "--ref", "desconto", "--failure-kind", "functional", "--expect-failure",
                          "takes 0 positional arguments", "--", sys.executable, "-B", "check.py", expected=1)
                if rejected:
                    self.mark("red-reject", "--ca", CID)
                self.call("abandon", "--ref", "recomeçar")
                self.open("b", kind="regression", expected=0 if rejected else 2)
                shutil.rmtree(self.state / "xdg")
                (self.root / "check.py").unlink()
                (self.root / "app.py").unlink()

    def test_debt_crosses_a_replaced_demand_of_the_earlier_verifier(self):
        self.open("a", "--demand", "um", cid="CA1")
        self.call("abandon", "--ref", "recomeçar")
        first = self.journal
        self.open("b", "--demand", "dois", "--replaces", str(first), cid="CA1")
        self.call("abandon", "--ref", "recomeçar")
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        rows[0]["criteria"][0]["kind"] = "regression"
        for item in rows[0]["previous"]:
            item.pop("kinds"), item.pop("discharged"), item.pop("owing")
        self.journal.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.assertIn("reclassify", self.open("c", "--demand", "dois", cid="CA1", kind="regression", expected=2))

    def test_debt_survives_an_approved_journal_that_left_it_out(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", cid="F001-T001-CA09", kind="manual")
        self.close_without("F001-T001-CA09")
        self.assertIn("reclassify", self.open("c", kind="regression", expected=2))
        self.open("c")

    def test_answer_does_not_replace_the_red_of_a_regression(self):
        self.owing()
        self.assertIn("reclassify", self.open("b", "--kind-authorization", "pode", kind="regression", expected=2))
        self.assertIn("retire a opção", self.open("b", "--kind-authorization", "pode", expected=2))

    def test_strict_asks_for_a_decision_on_the_changed_kind(self):
        self.open("a", "--profile", "strict")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", "--profile", "strict", "--kind-authorization", "é só conferência", kind="manual")
        self.mark("manual", "--ca", CID)
        self.round()
        self.verified()
        self.mark("waiver-decision", "--waiver", "no-task", "--answer", "sim")
        self.mark("waiver-decision", "--waiver", "unproven-review", "--answer", "sim")
        self.assertIn("changed-kind", self.mark("handoff", expected=2))
        self.mark("waiver-decision", "--waiver", "changed-kind", "--answer", "sim")

    def test_dropped_criterion_is_shown(self):
        self.owing()
        self.assertIn("não retomado", self.open("b", cid="F001-T001-CA09", kind="manual"))
        self.assertTrue(any(CID in item and "não retomado" in item for item in self.notices()))

    def test_edited_kind_record_is_refused(self):
        self.open("a")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", "--kind-authorization", "é só documentação", kind="environment")
        rows = self.journal.read_text().splitlines()
        header = json.loads(rows[0])
        header["changed_kind"]["ids"] = ["outro"]
        self.journal.write_text("\n".join([json.dumps(header), *rows[1:]]) + "\n")
        self.assertIn("mudança de tipo", self.call("check", expected=2))


class OtherDescription(Work, unittest.TestCase):
    """MEL-131: the description is a label; what an abandoned journal owes does not vanish with another one."""

    def ended(self, name, *extra, cid="CA1", **work):
        self.open(name, *extra, cid=cid, **work)
        self.call("abandon", "--ref", "recomeçar")
        return str(self.journal)

    def test_new_description_does_not_drop_what_is_owed(self):
        for number, (before, after, kind) in enumerate((("standard", "standard", "regression"), ("standard", "light", "new"),
                                                        ("light", "light", "manual"))):
            with self.subTest(after=after, kind=kind):
                first = self.ended(f"{number}a", "--profile", before, "--demand", f"frete grátis {number}")
                out = self.open(f"{number}b", "--profile", after, "--demand", f"entrega sem custo {number}", cid="CA1", kind=kind, expected=2)
                for text in (first, f"frete grátis {number}", before, "CA1", "--replaces", "--independent"):
                    self.assertIn(text, out)
                self.assertFalse(self.journal.exists())
                shutil.rmtree(self.state / "xdg")

    def test_person_may_say_that_the_works_are_independent(self):
        first = self.ended("a", "--profile", "standard", "--demand", "frete")
        other = ("--demand", "rodapé", "--independent")
        self.assertIn("resposta citada", self.open("b", *other, " ", cid="CA1", expected=2))
        self.open("b", *other, "não, são duas coisas", cid="CA1", kind="manual")
        report = json.loads(self.call("report", expected=1))
        self.assertEqual([], report["notices"]["previous"])
        self.assertEqual([], report["notices"]["items"])
        waiver, = [text for text in report["waivers"] if "independente" in text]
        for text in (first, "não, são duas coisas", "não verificada"):
            self.assertIn(text, waiver)
        self.call("abandon", "--ref", "x")
        self.assertIn("retire a opção", self.open("c", "--demand", "frete", "--independent", "não", cid="CA1", expected=2))

    def test_the_chain_is_the_work_whatever_the_description(self):
        first = self.ended("a", "--profile", "standard", "--demand", "um")
        second = self.ended("b", "--profile", "standard", "--demand", "dois", "--replaces", first)
        for name, text in (("c", "um"), ("c", "dois")):
            self.assertIn("menor que o standard", self.open(name, "--demand", text, cid="CA1", expected=2))
        third = self.ended("c", "--profile", "standard", "--demand", "três", "--replaces", second)
        self.open("d", "--profile", "standard", "--demand", "um", cid="CA1")
        self.assertEqual([first, second, third],
                         [item["path"] for item in json.loads(self.call("report", expected=1))["notices"]["previous"]])
        self.assertIn("já há journal aberto", self.open("e", "--profile", "standard", "--demand", "dois", cid="CA1", expected=2))

    def test_active_and_init_show_the_other_works(self):
        first = self.ended("a", "--demand", "frete")
        done = self.ended("b", "--demand", "nota", "--independent", "não", kind="manual")
        active = lambda *task: subprocess.run([sys.executable, "-B", str(SCRIPT), "active", "--root", str(self.root), *task],
                                              text=True, capture_output=True)
        for task in ((), ("--task", "F001-T009")):
            p = active(*task)
            self.assertEqual(1, p.returncode, p.stderr)
            for text in ("NENHUM JOURNAL ATIVO", first, "frete", "--replaces", "--independent"):
                self.assertIn(text, p.stdout)
            self.assertNotIn(done, p.stdout)
        own = self.ended("e", "--independent", "não", cid=CID)
        self.assertIn(own, active("--task", "F001-T001").stdout)
        self.assertNotIn(own, active("--task", "F001-T009").stdout)
        self.open("c", "--demand", "frete", "--independent", "não", cid="CA1")
        self.assertNotIn(first, active().stdout.replace(str(self.journal), ""))
        self.assertIn(str(self.journal), self.open("d", "--demand", "rodapé", "--independent", "não", cid="CA1"))

    def test_empty_restart_does_not_hide_what_is_owed(self):
        def blocked():
            self.implement()
            self.python("regression")
            self.round("BLOCKED")

        def weakened():
            self.implement()
            (self.root / "check.py").write_text("import app\n")
            self.mark("test-write", "--ca", CID, "--path", "check.py")
        for owed, text in ((blocked, "última revisão bloqueada"), (weakened, "teste alterado")):
            with self.subTest(owed=text):
                self.open("a")
                owed()
                self.call("abandon", "--ref", "recomeçar")
                self.assertIn(text, self.open("c", "--demand", "outra", cid="CA1", kind="manual", expected=2))
                second = self.ended("b", cid=CID)
                out = self.open("c", "--demand", "outra", cid="CA1", kind="manual", expected=2)
                self.assertIn(text, out)
                self.assertIn(second, out)
                shutil.rmtree(self.state / "xdg")
                (self.root / "app.py").unlink(), (self.root / "check.py").unlink()

    def test_code_without_green_crosses_other_criteria_and_kinds(self):
        for later in (("CA2", "regression"), ("CA1", "manual")):
            with self.subTest(later=later):
                self.open("a", "--demand", "frete", cid="CA1", kind="regression")
                self.mark("tdd")
                (self.root / "check.py").write_text(CHECK)
                self.mark("test-write", "--ca", "CA1", "--path", "check.py")
                (self.root / "app.py").write_text("x = 1\n")
                self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "app.py")
                self.call("abandon", "--ref", "x")
                self.ended("b", "--demand", "frete", cid=later[0], kind=later[1])
                self.assertIn("código sem Green: CA1", self.open("c", "--demand", "outra", cid="CA1", kind="manual", expected=2))
                shutil.rmtree(self.state / "xdg")
                (self.root / "app.py").unlink(), (self.root / "check.py").unlink()

    def test_later_approval_settles_the_blocked_review(self):
        self.open("a")
        self.implement()
        self.python("regression")
        self.round("BLOCKED")
        self.call("abandon", "--ref", "x")
        self.open("b")
        self.mark("tdd")
        self.python("regression")
        self.round()
        self.call("abandon", "--ref", "x")
        self.ended("c", cid=CID)
        self.open("d", "--demand", "outra", cid="CA1", kind="manual")

    def test_approval_of_another_branch_settles_nothing(self):
        """Its reviewers never saw the blocked work, even when a later journal takes both over."""
        self.open("a")
        self.implement()
        self.python("regression")
        self.round("BLOCKED")
        self.call("abandon", "--ref", "x")
        blocked = str(self.journal)
        self.open("b", "--demand", "dois", "--independent", "não", cid="CA1", kind="manual")
        self.mark("manual", "--ca", "CA1")
        self.round()
        self.call("abandon", "--ref", "x")
        self.ended("c", "--demand", "dois", "--replaces", blocked, cid="CA1", kind="manual")
        self.assertIn("última revisão bloqueada", self.open("d", "--demand", "outra", cid="CA1", kind="manual", expected=2))

    def test_only_a_doubtful_relation_is_asked(self):
        task = self.ended("a", cid=CID)
        self.open("b", cid="F001-T002-CA01")
        self.call("abandon", "--ref", "x")
        self.assertIn(task, self.open("c", "--demand", "sem ID", cid="CA1", expected=2))
        shutil.rmtree(self.state / "xdg")
        self.ended("a", "--demand", "nada feito", kind="manual")
        self.open("b", "--demand", "outro", cid="CA1")

    def test_strict_asks_for_a_decision_on_the_independence(self):
        self.ended("a", "--demand", "frete")
        self.open("b", "--profile", "strict", "--demand", "rodapé", "--independent", "não", cid="CA1", kind="manual")
        self.mark("waiver-decision", "--waiver", "independent", "--answer", "sim, outro trabalho")
        self.assertIn("sim, outro trabalho", self.call("report", expected=1))


if __name__ == "__main__":
    unittest.main()
