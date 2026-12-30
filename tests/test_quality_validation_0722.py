"""A07: policy, real checker controls and distribution; not agent-behavior proof."""
import json
import sys
import unittest

import test_distribution as distribution
import test_review_interrupted_0721 as interrupted

SKILLS = distribution.SKILLS


class QualityPolicy(unittest.TestCase):
    def test_i6_r8_no_round_or_command_without_a_reason(self):
        cases = (SKILLS / "sdd-implement/references/evidencias-casos.md").read_text()
        example = cases.split('python3 "$S" bootstrap "$J" --clean-copy', 1)[1].split("```", 1)[0]
        self.assertNotIn("suíte", example)


class UnchangedCheckerBoundary(unittest.TestCase):
    # Synthetic commands and reviewer texts: no real test suite or review took place.
    setUp = interrupted.ReviewInterrupted.setUp
    call = interrupted.ReviewInterrupted.call
    result = interrupted.ReviewInterrupted.result

    def test_open_review_refuses_verify_even_with_exit_zero_command(self):
        before = self.journal.read_bytes()
        self.call("verify", "--ref", "unexecuted fixture", "--", sys.executable,
                  "-c", "raise SystemExit(0)", expected=2)
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertIsNotNone(json.loads(self.call("report", expected=1))["review"]["open_target"])

    def test_exit_zero_no_tests_is_not_semantically_checked(self):
        # The current checker verifies causal evidence, not framework output.
        # A07 explicitly forbids treating this result as a passed required suite.
        self.b.write_text("Synthetic Spec report\nSDD-REVIEW: PASS\n")
        self.result()
        self.call("read", "--name", "verificacao", "--ref", "read")
        self.call("verify", "--ref", "synthetic zero tests", "--", sys.executable,
                  "-c", "print('Ran 0 tests'); print('OK')")
        report = json.loads(self.call("report", expected=1))
        self.assertIsNotNone(report["review"]["reviewed_target"])
        self.assertEqual(report["g4"], "PENDENTE")
        self.assertIn("Zero testes", (SKILLS / "sdd-implement/references/verificacao.md").read_text())


class CoreOnlyQualityDistribution(unittest.TestCase):
    setUp = distribution.Distribution.setUp
    run_cmd = distribution.Distribution.run_cmd
    install = distribution.Distribution.install
    installed = distribution.Distribution.installed

    def test_both_agents_keep_core_and_exact_quality_references(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for name in ("sdd-implement/SKILL.md", "sdd-implement/references/revisao.md",
                             "sdd-implement/references/verificacao.md",
                             "sdd-workflow/SKILL.md"):
                    self.assertEqual((dest / name).read_bytes(), (SKILLS / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
