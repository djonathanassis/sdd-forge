"""MEL-127 (I6-R5.2): a refusal names the rule, what was found and the next valid command."""
import json
import unittest

from test_journal_continuity_0722 import CHECK, CID, Work

RED = ("--failure-kind", "functional", "--expect-failure", "total deve ser 3")


class Messages(Work, unittest.TestCase):
    def red(self):
        return self.python("red", *RED, expected=2)

    def test_red_says_which_condition_failed(self):
        self.open("a")
        out = self.red()
        self.assertIn("Red deve preceder implementação nova e seguir TDD", out)
        self.assertIn("falta o evento tdd", out)
        self.assertNotIn("é regression", out)
        self.call("abandon", "--ref", "x")
        self.open("b")
        self.mark("tdd")
        self.implement_without_red()
        out = self.red()
        self.assertIn("já foi alterado neste journal", out)
        self.assertIn("test-write", out)
        self.assertNotIn("falta o evento tdd", out)

    def test_red_after_changing_an_inherited_green_points_to_a_command_that_works(self):
        self.open("a")
        self.implement()
        self.call("abandon", "--ref", "x")
        self.open("b")
        self.mark("tdd")
        self.change("app.py", "def total():\n    return 1 + 2\n")
        self.assertIn("conclua com regression", self.red())
        self.python("regression")

    def implement_without_red(self):
        (self.root / "check.py").write_text(CHECK)
        self.mark("test-write", "--ca", CID, "--path", "check.py")
        self.python("red", "--failure-kind", "functional", "--expect-failure", "No module named 'app'", expected=1)
        self.change("app.py", "def total():\n    return 4\n")

    def test_red_of_a_criterion_that_is_not_new(self):
        self.open("a", kind="regression")
        self.mark("tdd")
        out = self.red()
        self.assertIn(f"{CID} é regression", out)
        self.assertIn("abandon", out)

    def test_environment_check_names_the_criterion_and_the_log_keeps_the_cause(self):
        self.open("a")
        out = self.python("environment-check", expected=2)
        self.assertIn(f"{CID} (new)", out)
        self.assertIn("red e green", out)
        row = json.loads((self.journal.parent / "rejections.jsonl").read_text().splitlines()[-1])
        self.assertIn("CA de ambiente", row["reason"])

    def test_missing_file_is_named_on_screen_and_only_classified_in_the_log(self):
        self.open("a")
        self.implement()
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        out = self.call("review-result", "--standards", "a", "--spec", "b", "--standards-file", "/nada/segredo.txt",
                        "--spec-file", "/nada/y.txt", "--ref", "x", "--standards-origin", "human", "--spec-origin", "human", expected=2)
        self.assertIn("/nada/segredo.txt", out)
        row = json.loads((self.journal.parent / "rejections.jsonl").read_text().splitlines()[-1])
        self.assertIn("arquivo ausente ou inacessível", row["reason"])
        self.assertNotIn("segredo", row["reason"])

    def test_review_start_shows_the_command_that_is_missing(self):
        self.open("a")
        self.implement()
        out = self.mark("review-start", expected=2)
        self.assertIn("leia revisao antes de iniciar revisão", out)
        self.assertIn("read JOURNAL --name revisao", out)
        self.mark("read", "--name", "revisao")
        self.mark("review-start")


if __name__ == "__main__":
    unittest.main()
