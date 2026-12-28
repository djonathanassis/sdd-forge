"""I6-R3: what may exist before the Red, and tests that disappear or change without being seen."""
import json
import sys
import unittest

from test_journal_continuity_0722 import CHECK, CID, Work

STUB = "def total():\n    return 0\n"


class Tdd(Work, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.open("a")
        self.mark("tdd")
        self.put("check.py", CHECK)
        self.mark("test-write", "--ca", CID, "--path", "check.py")

    def put(self, name, text):
        (self.root / name).write_text(text)

    def red(self, expected=1):
        return self.python("red", "--failure-kind", "functional", "--expect-failure", "total deve ser 3", expected=expected)

    def structural(self, *extra, expected=0):
        return self.mark("change", "--structural", "--path", "app.py", *extra, expected=expected)

    def items(self):
        return "\n".join(json.loads(self.call("report", expected=1))["notices"]["items"])

    def test_skeleton_is_recorded_before_the_red(self):
        self.put("app.py", STUB)
        before = self.journal.read_bytes()
        out = self.red(expected=2)
        self.assertIn("--structural", out)
        self.assertIn("app.py", out)
        self.assertEqual(before, self.journal.read_bytes())  # nothing ran
        self.assertIn("--structural", self.mark("change", "--ca", CID, "--material", "yes", "--environment", "no",
                                                "--path", "app.py", expected=2))
        self.structural()
        self.red()
        self.change("app.py", "def total():\n    return 3\n")
        self.python("green")
        self.assertEqual(["app.py"], json.loads(self.call("report", expected=1))["writes"]["structural_files"])
        self.assertEqual("", self.items())

    def test_skeleton_with_the_behavior_does_not_prove_a_red(self):
        self.put("app.py", "def total():\n    return 3\n")
        self.structural()
        self.assertIn("NÃO COMPROVADA", self.red(expected=2))
        self.change("app.py", "def total():\n    return 1 + 2\n", expected=2)

    def test_structural_cannot_name_criteria_or_environment(self):
        self.put("app.py", STUB)
        for extra in (("--ca", CID), ("--material", "no"), ("--environment", "yes")):
            with self.subTest(extra=extra):
                self.structural(*extra, expected=2)
        self.assertIn("--structural", self.mark("change", "--path", "app.py", expected=2))

    def implemented(self):
        self.put("app.py", STUB)
        self.structural()
        self.red()
        self.change("app.py", "def total():\n    return 3\n")

    def test_weaker_test_between_implementation_and_green_is_shown(self):
        self.implemented()
        self.put("check.py", "import app\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.python("green")
        self.assertIn("antes do Green: check.py", self.items())

    def later_slice(self):
        self.implemented()
        self.python("green")

    def new_test(self):
        self.put("check.py", CHECK + "import extra\nassert extra.x() == 1, 'x deve ser 1'\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")

    def new_skeleton(self):
        self.put("extra.py", "def x():\n    return 0\n")
        self.mark("change", "--structural", "--path", "extra.py")

    def slice_closes(self):
        self.call("red", "--ca", CID, "--ref", "extra", "--failure-kind", "functional", "--expect-failure", "x deve ser 1",
                  "--", sys.executable, "-B", "check.py", expected=1)
        self.change("extra.py", "def x():\n    return 1\n")
        self.python("green", "--ref", "extra")

    def test_later_slice_accepts_the_skeleton_after_the_test(self):
        self.later_slice()
        self.new_test()
        self.new_skeleton()
        self.slice_closes()

    def test_later_slice_accepts_the_skeleton_before_the_test(self):
        self.later_slice()
        self.new_skeleton()
        self.new_test()
        self.slice_closes()

    def test_missing_module_then_skeleton_then_the_same_red(self):
        red = lambda expected: self.python("red", "--failure-kind", "functional", "--expect-failure",
                                           "AssertionError: total deve ser 3", expected=expected)
        self.assertIn("NÃO COMPROVADA", red(2))  # app.py does not exist
        self.put("app.py", STUB)
        self.change("app.py", STUB + "\n", expected=2)  # behavior still waits for a proven Red
        self.put("app.py", STUB)
        self.structural()
        red(1)
        self.change("app.py", "def total():\n    return 3\n")
        self.python("green")

    def test_test_changed_under_another_criterion_is_shown(self):
        other = "F001-T001-CA02"
        self.call("abandon", "--ref", "x")
        self.open("b", "--criterion", other + ":new")
        self.mark("tdd")
        self.put("check.py", CHECK + "# outra\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.implemented()
        self.put("check.py", CHECK)
        self.mark("test-write", "--ca", other, "--path", "check.py")
        self.assertIn("antes do Green: check.py", self.items())

    def test_test_changed_by_scaffold_is_shown(self):
        self.mark("read", "--name", "scaffolds")
        self.put("check.py", "pass\n")
        self.mark("scaffold", "--environment", "no", "--path", "check.py")
        self.assertIn("alterado por scaffold, fora de test-write: check.py", self.items())
        (self.root / "check.py").unlink()
        (self.root / "a.txt").unlink()
        self.mark("scaffold", "--environment", "no", "--path", "check.py", "--path", "a.txt")
        self.assertIn("teste excluído: check.py", self.items())
        self.assertIn("arquivo excluído: a.txt", self.items())

    def test_test_that_git_starts_to_ignore_is_shown(self):
        self.put(".gitignore", "check.py\n")
        self.mark("change", "--structural", "--path", ".gitignore")
        self.mark("ignored", "--path", "check.py")
        self.assertIn("passou a ignorar: check.py", self.items())

    def test_abandoning_does_not_hide_a_removed_test(self):
        self.implemented()
        self.python("green")
        (self.root / "check.py").unlink()
        self.mark("change", "--structural", "--path", "check.py")
        self.call("abandon", "--ref", "recomeçar")
        self.assertIn("teste excluído: check.py", self.open("b"))
        self.assertIn("teste excluído: check.py", self.items())
        self.mark("tdd")
        self.call("regression", "--ca", CID, "--ref", "total", "--", sys.executable, "-B", "-c", "import app")
        self.round()
        self.verified()
        self.assertIn("teste excluído", self.mark("handoff", expected=2))

    def test_test_of_an_abandoned_journal_is_still_a_test(self):
        self.call("abandon", "--ref", "recomeçar")
        self.open("b")
        self.put("check.py", "pass\n")
        self.mark("change", "--structural", "--path", "check.py")
        self.assertIn("fora de test-write: check.py", self.items())

    def test_abandoning_does_not_hide_an_implementation_without_green(self):
        self.implemented()
        for name in "bc":  # an unused journal in between keeps it too
            self.call("abandon", "--ref", "recomeçar")
            self.open(name, kind="regression", expected=2)  # the Red is still owed (I6-R5)
            self.open(name)
        self.mark("tdd")
        self.put("check.py", "import app\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.assertIn("antes do Green: check.py", self.items())

    def test_document_and_dependency_do_not_wait_for_the_red(self):
        plain = lambda name, environment: self.mark("change", "--material", "no", "--environment", environment, "--path", name)
        red = lambda expected: self.python("red", "--failure-kind", "functional", "--expect-failure",
                                           "AssertionError: total deve ser 3", expected=expected)
        red(2)
        (self.root / "docs").mkdir()
        self.put("docs/nota.md", "x\n")
        plain("docs/nota.md", "no")
        self.put("requirements.txt", "x\n")
        plain("requirements.txt", "yes")
        self.put("app.py", STUB)
        self.structural()
        red(1)
        self.change("app.py", "def total():\n    return 3\n")
        self.python("green")
        self.new_test()  # later slice: same freedom after the test
        self.put("requirements.txt", "y\n")
        plain("requirements.txt", "yes")
        self.new_skeleton()
        self.slice_closes()

    def test_skeleton_is_accepted_between_two_reds_of_a_later_slice(self):
        self.implemented()
        self.python("green")
        self.put("check.py", CHECK + "import extra, sys\n"
                 "assert 'b' not in sys.argv or extra.y() == 2, 'y deve ser 2'\nassert extra.x() == 1, 'x deve ser 1'\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.new_skeleton()
        red = lambda ref, text, expected: self.call(
            "red", "--ca", CID, "--ref", ref, "--failure-kind", "functional", "--expect-failure", "AssertionError: " + text,
            "--", sys.executable, "-B", "check.py", ref, expected=expected)
        red("a", "x deve ser 1", 1)
        red("b", "y deve ser 2", 2)  # extra.y does not exist
        self.put("extra.py", "def x():\n    return 0\ndef y():\n    return 0\n")
        self.mark("change", "--structural", "--path", "extra.py")
        red("b", "y deve ser 2", 1)
        self.change("extra.py", "def x():\n    return 1\ndef y():\n    return 2\n")
        self.call("green", "--ca", CID, "--ref", "ab", "--", sys.executable, "-B", "check.py", "b")

    def test_weaker_test_is_shown_whatever_recorded_the_implementation(self):
        ways = {"material": ("--material", "yes", "--environment", "no"), "environment": ("--material", "no", "--environment", "yes"),
                "structural": ("--structural",), "nothing": None, "abandon": ("--material", "yes", "--environment", "no")}
        self.implemented()
        self.python("green")
        for value, (way, flags) in enumerate(ways.items(), 90):
            with self.subTest(way):
                before = self.items().count("sem novo Red: check.py")
                self.put("check.py", f"import app  # {value}\n")
                if flags:
                    self.put("app.py", f"def total():\n    return {value}\n")
                    self.mark("change", *flags, "--path", "app.py")
                self.mark("test-write", "--ca", CID, "--path", "check.py")
                if way == "abandon":
                    self.call("abandon", "--ref", "recomeçar")
                    self.open("b", kind="regression", expected=2)  # that code still owes its Red (I6-R5)
                    self.open("b")
                    self.mark("tdd")
                else:
                    self.python("regression")
                self.assertEqual(before + 1, self.items().count("sem novo Red: check.py"))

    def weakened_beside_another(self, *writes):
        """CID is green; its assertion leaves check.py while CA02, in the same file, goes through a proven Red."""
        other = "F001-T001-CA02"
        self.call("abandon", "--ref", "x")
        self.open("b", "--criterion", other + ":new")
        self.mark("tdd")
        self.put("check.py", CHECK + "# b\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.implemented()
        self.python("green")
        for number, ids in enumerate(writes):
            self.put("check.py", f"import app, extra  # {number}\nassert extra.x() == 1, 'x deve ser 1'\n")
            self.mark("test-write", "--ca", ids, "--path", "check.py")
        self.new_skeleton()
        self.call("red", "--ca", other, "--ref", "x", "--failure-kind", "functional", "--expect-failure", "AssertionError: x deve ser 1",
                  "--", sys.executable, "-B", "check.py", expected=1)
        self.put("extra.py", "def x():\n    return 1\n")
        self.mark("change", "--ca", other, "--material", "yes", "--environment", "no", "--path", "extra.py")
        self.call("green", "--ca", other, "--ref", "x", "--", sys.executable, "-B", "check.py")
        self.assertNotIn("sem novo Red", self.items())
        self.python("regression")
        self.assertIn("sem novo Red: check.py", self.items())

    def test_weaker_test_is_shown_when_the_next_journal_names_other_criteria(self):
        self.implemented()
        self.python("green")
        self.put("check.py", "import app\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", cid="F001-T001-CA02", kind="regression")
        self.assertIn("sem novo Red: check.py", self.items())

    def rejected_reds(self, reds):
        """A weaker test that fails only for lack of preparation; the newest of its Reds is rejected."""
        self.implemented()
        self.python("green")
        (self.root / ".git/info").mkdir(exist_ok=True)
        (self.root / ".git/info/exclude").write_text(".pronto\n")
        self.put("check.py", "import app, os\nassert os.path.exists('.pronto'), 'preparo ausente'\n")
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        for number in range(reds):
            self.call("red", "--ca", CID, "--ref", f"r{number}", "--failure-kind", "functional", "--expect-failure", "preparo ausente",
                      "--", sys.executable, "-B", "check.py", expected=1)
        self.mark("red-reject", "--ca", CID)

    def test_rejected_red_does_not_vouch_for_a_changed_test(self):
        self.rejected_reds(1)
        self.put(".pronto", "")
        journal = self.journal.read_bytes()
        self.python("regression")
        self.assertIn("sem novo Red: check.py", self.items())
        self.journal.write_bytes(journal)  # the same without the regression, through another journal
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", kind="regression")
        self.assertIn("sem novo Red: check.py", self.items())

    def test_changed_test_keeps_the_red_that_was_not_rejected(self):
        self.rejected_reds(2)
        self.call("abandon", "--ref", "recomeçar")
        self.open("b", kind="regression", expected=2)  # the accepted Red is still owed (I6-R5)
        self.open("b")
        self.assertNotIn("sem novo Red", self.items())

    def test_red_of_another_criterion_does_not_vouch_for_this_one(self):
        self.weakened_beside_another(CID, "F001-T001-CA02")

    def test_red_of_one_criterion_does_not_vouch_for_all_declared_together(self):
        self.weakened_beside_another(CID + ",F001-T001-CA02")

    def test_changed_test_seen_failing_again_is_not_shown(self):
        self.later_slice()
        self.new_test()
        self.new_skeleton()
        self.slice_closes()
        self.python("regression")
        self.assertEqual("", self.items())

    def test_dependency_between_two_reds_of_the_first_slice(self):
        self.put("app.py", STUB)
        self.structural()
        self.red()
        again = ("red", "--ca", CID, "--ref", "b", "--failure-kind", "functional", "--expect-failure", "total deve ser 3")
        self.call(*again, "--", "/bin/sh", "-c", "exit 127", expected=2)  # the tool is missing
        self.put("requirements.txt", "x\n")
        self.mark("change", "--ca", CID, "--material", "no", "--environment", "yes", "--path", "requirements.txt")
        self.call(*again, "--changed-reason", "ferramenta instalada", "--", sys.executable, "-B", "check.py", expected=1)
        self.change("app.py", "def total():\n    return 3\n")
        self.python("green")

    def test_dependency_between_two_reds_of_a_later_slice(self):
        self.later_slice()
        self.new_test()
        self.new_skeleton()
        red = lambda ref, expected, *command: self.call(
            "red", "--ca", CID, "--ref", ref, "--failure-kind", "functional", "--expect-failure", "AssertionError: x deve ser 1",
            "--", *(command or (sys.executable, "-B", "check.py")), expected=expected)
        red("a", 1)
        red("b", 2, "/bin/sh", "-c", "exit 127")  # the tool is missing
        self.put("requirements.txt", "x\n")
        self.mark("change", "--ca", CID, "--material", "no", "--environment", "yes", "--path", "requirements.txt")
        self.call("red", "--ca", CID, "--ref", "b", "--changed-reason", "ferramenta instalada", "--failure-kind", "functional",
                  "--expect-failure", "AssertionError: x deve ser 1", "--", sys.executable, "-B", "check.py", expected=1)
        self.change("extra.py", "def x():\n    return 1\n")
        self.python("green", "--ref", "ab")

    def test_removed_or_changed_test_is_shown_and_acknowledged(self):
        self.implemented()
        self.python("green")
        self.change("check.py", CHECK + "# comentário\n")
        self.assertIn("fora de test-write: check.py", self.items())
        self.python("regression")
        self.change("check.py", None)
        self.change("a.txt", None)
        self.assertIn("teste excluído: check.py", self.items())
        self.assertIn("arquivo excluído: a.txt", self.items())
        self.assertIn("motivo", self.items())
        self.call("regression", "--ca", CID, "--ref", "total", "--", sys.executable, "-B", "-c", "import app; assert app.total() == 3")
        self.round()
        self.verified()
        self.assertIn("teste excluído", self.mark("handoff", expected=2))
        self.mark("handoff", "--ack-notices", self.ack(), "--ack-rejections",
                  json.loads(self.call("report", expected=1))["rejections"]["snapshot"]["sha256"])


if __name__ == "__main__":
    unittest.main()
