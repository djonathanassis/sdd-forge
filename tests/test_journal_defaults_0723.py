"""v0.7.23 I4: evidence modes on by default, repeated --ca, handoff refusal that shows its hash, evidence per CA."""
import json
import sys
import unittest

from test_distribution import SKILLS
from test_inventory_baseline_0721 import JournalFlow

sys.path.insert(0, str(SKILLS / "sdd-implement/scripts"))
checker = __import__("check-execution")
OLD_FLAGS = ("--observe-writes", "--review-verdicts", "--red-evidence", "--criterion-evidence", "--reference-evidence",
             "--target-evidence", "--attempt-evidence", "--tool-evidence")


class Defaults(JournalFlow, unittest.TestCase):
    def begin(self, *flags, criteria=("CA1:new", "CA2:new")):
        self.journal.unlink()
        self.call("init", *flags, "--integrations", "core-only", "--profile", "light", "--ref", "plan",
                  *[x for c in criteria for x in ("--criterion", c)])
        return json.loads(self.journal.read_text().splitlines()[0])

    def last(self):
        return json.loads(self.journal.read_text().splitlines()[-1])["event"]

    def test_short_init_equals_the_full_command(self):
        full, short = self.begin(*OLD_FLAGS), self.begin()
        for mode in ("target_evidence", "review_verdicts", "red_evidence", "criterion_evidence", "attempt_evidence",
                     "reference_evidence"):
            self.assertIs(short[mode], True, mode)
        self.assertTrue(short["tool_manifest"])
        for header in (full, short):
            header.pop("at", None)
        self.assertEqual(full, short)

    def test_short_init_refuses_a_red_that_only_fails(self):
        self.begin()
        self.mark("tdd")
        (self.root / "t.py").write_text("x")
        self.mark("test-write", "--ca", "CA1", "--path", "t.py")
        self.assertIn("--failure-kind", self.call("red", "--ca", "CA1", "--ref", "r", "--", "false", expected=2))

    def test_repeated_ca_keeps_every_id(self):
        self.begin()
        self.mark("tdd")
        (self.root / "t.py").write_text("x")
        self.mark("test-write", "--ca", "CA1", "--ca", "CA2", "--path", "t.py")
        self.assertEqual(self.last()["ids"], ["CA1", "CA2"])
        (self.root / "t.py").write_text("y")
        self.assertIn("duplicados", self.mark("test-write", "--ca", "CA1", "--ca", "CA1", "--path", "t.py", expected=2))

    def test_handoff_refusal_shows_the_hash_that_works(self):
        self.begin(criteria=("CA1:manual",))
        self.mark("review-start", expected=2)
        self.review()
        self.call("verify", "--ref", "v", "--", sys.executable, "-c", "pass")
        before = (self.journal.parent / "rejections.jsonl").read_bytes()
        out = self.mark("handoff", expected=2)
        self.assertIn("review-start", out)
        self.assertIn("rejections.jsonl", out)
        self.assertEqual(before, (self.journal.parent / "rejections.jsonl").read_bytes())
        self.mark("handoff", "--ack-rejections", "0" * 64, expected=2)
        self.mark("handoff", "--ack-rejections", out.split("--ack-rejections ")[1].split()[0])
        self.assertEqual(self.last()["rejection_ack"]["count"], 1)

    def test_handoff_without_refusals_asks_nothing(self):
        self.begin(criteria=("CA1:manual",))
        self.review()
        self.call("verify", "--ref", "v", "--", sys.executable, "-c", "pass")
        self.mark("handoff")


class EvidencePerCriterion(unittest.TestCase):
    TASK = "F001-T001"

    def covered(self, text, kind="new"):
        return [n for n in range(1, 5) if checker.has_evidence(
            {"id": f"{self.TASK}-CA0{n}", "kind": kind}, self.TASK, text)]

    def test_interval_covers_only_what_it_spans(self):
        for text in ("CA01 a CA03: suíte verde", "`CA01` até `CA03`: ok", "CA01–CA03 ok", "F001-T001-CA01 a F001-T001-CA03: ok"):
            with self.subTest(text=text):
                self.assertEqual(self.covered(text), [1, 2, 3])
        self.assertEqual(self.covered("F001-T009-CA01 a F001-T009-CA03: ok"), [])

    def test_pending_is_not_evidence(self):
        for text in ("- CA01: pendente", "- **CA01**: Pendente", "CA01 — pendente de teste", "CA01 a CA03: pendentes"):
            with self.subTest(text=text):
                self.assertEqual(self.covered(text), [])
        self.assertEqual(self.covered("- CA01: pendente\n- CA01: verde no recibo final"), [1])
        self.assertEqual(self.covered("- CA01: verde; nada pendente"), [1])

    def test_manual_criterion_may_wait_for_the_person(self):
        self.assertEqual(self.covered("CA01: pendente da conferência humana", "manual"), [1])


if __name__ == "__main__":
    unittest.main()
