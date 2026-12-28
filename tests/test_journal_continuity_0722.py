"""I6-R3: a new journal of the same work shows what the abandoned one left open."""
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

from test_inventory_baseline_0721 import ORIGIN, JournalFlow, signed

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
        self.assertIn("menor que o strict", self.open("c", "--demand", "corrigir rodapé", cid="CA1", expected=2))
        self.open("c", "--demand", "corrigir topo", cid="CA1")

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
        self.ended("b", "strict", "--demand", "outra", **other)
        self.ended("c", "light", "--demand", "outra", "--authorization", "sim, para a outra", **other)
        self.assertIn("strict de " + journal("a"), self.open("d", "--replaces", journal("c"), expected=2))
        self.ended("e", "strict", "--demand", "terceira", **other)
        self.ended("f", "light", "--authorization", "sim")
        self.assertIn("strict de " + journal("e"), self.open("g", "--replaces", journal("e"), expected=2))
        self.ended("g", "light", "--replaces", journal("e"), "--authorization", "sim, para as duas")
        self.open("h")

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


if __name__ == "__main__":
    unittest.main()
