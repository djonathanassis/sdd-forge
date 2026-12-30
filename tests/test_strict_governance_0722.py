"""MEL-122: new journals declare mode and profile; Strict waivers need a recorded human answer."""
import json
import sys
import unicodedata
import unittest

from test_inventory_baseline_0721 import JournalFlow, original_verifier, refusals_ack

FLAGS = ("--observe-writes", "--review-verdicts", "--target-evidence", "--criterion", "CA1:manual", "--ref", "plan")


class Policy(JournalFlow, unittest.TestCase):
    def begin(self, mode, profile, expected=0):
        self.journal.unlink(missing_ok=True)
        return self.call("init", *FLAGS, *(["--integrations", mode] if mode else []),
                         *(["--profile", profile] if profile else []), expected=expected)

    def test_mode_and_profile_are_required(self):
        for mode, profile, term in ((None, "light", "--integrations"), ("complete", None, "--profile")):
            self.assertIn(term, self.begin(mode, profile, expected=2))
            self.assertFalse(self.journal.exists())
        self.begin("complete", "light")

    def test_journal_cannot_go_below_the_project_policy(self):
        for policy, refused, accepted in (
                ("- Perfil padrão: Strict fixo.\n- Modo de integrações: completo. No core-only, nativo.\n",
                 (("core-only", "strict"), ("complete", "standard"), ("complete", "light")), (("complete", "strict"),)),
                ("- **Perfil padrão:** perfil fixo Standard; elevar quando exigido, nunca rebaixar Strict.\n",
                 (("core-only", "light"),), (("core-only", "standard"), ("complete", "strict"))),
                ("- Perfil padrão: seleção por risco; nunca rebaixar Strict.\n"
                 "- Modo de integrações: core-only, escolhido explicitamente. No completo, Ponytail.\n",
                 (), (("core-only", "light"), ("complete", "strict")))):
            (self.root / "AGENTS.md").write_text("# Projeto\n\n" + policy)
            for pair in refused:
                with self.subTest(policy=policy, refused=pair):
                    self.assertIn("AGENTS.md", self.begin(*pair, expected=2))
                    self.assertFalse(self.journal.exists())
            for pair in accepted:
                with self.subTest(policy=policy, accepted=pair):
                    self.begin(*pair)

    def test_unusual_wording_still_fixes_the_policy(self):
        for policy in ("- Perfil padrão: perfil fixo (Strict); elevar quando exigido.", "1. Perfil padrão: Strict fixo.",
                       unicodedata.normalize("NFD", "- Perfil padrão: Strict fixo."), "| Perfil padrão | Strict |",
                       "- **PERFIL  PADRÃO**: `strict`\r"):
            with self.subTest(policy=policy):
                (self.root / "AGENTS.md").write_bytes(policy.encode() + b"\n")
                self.assertIn("perfil strict", self.begin("complete", "standard", expected=2))
                self.assertIn("perfil mínimo strict", self.begin("complete", "strict"))

    def test_choice_by_risk_may_list_the_profiles(self):
        for policy in ("seleção por risco (Light, Standard ou Strict); elevar quando o risco exigir",
                       "seleção por risco entre Light, Standard e Strict; nunca rebaixar Strict",
                       "seleção por risco por mudança (Light, Standard ou Strict conforme o risco de cada mudança)"):
            with self.subTest(policy=policy):
                (self.root / "AGENTS.md").write_text(f"- Perfil padrão: {policy}.\n")
                self.assertIn("perfil mínimo não fixado", self.begin("complete", "light"))

    def test_policy_read_two_ways_is_refused_instead_of_guessed(self):
        for policy in ("- Perfil padrão: Strict fixo e nunca Light.",
                       "- Perfil padrão: Strict fixo, nunca Light ou Standard por risco.",
                       "- Perfil padrão: seleção por risco, nunca rebaixar Strict.", "- Perfil padrão:\n  Strict",
                       "- Perfil padrão: seleção por risco, mínimo Standard.",
                       "- Perfil padrão: seleção por risco (Light, Standard ou Strict), mínimo Strict.",
                       "- Perfil padrão: Strict.\n- Perfil padrão: Light.",
                       "- Modo de integrações: completo e não core-only.", "- Modo de integrações: <a definir>"):
            with self.subTest(policy=policy):
                (self.root / "AGENTS.md").write_text(policy + "\n")
                out = self.begin("complete", "strict", expected=2)
                self.assertIn("ambígua", out)
                if "Perfil" in policy:
                    self.assertIn("seleção por risco.", out)  # the hint must not push the project to Strict
                self.assertIn("padrao:" if "Perfil" in policy else "integracoes:", out)  # names the line
                self.assertFalse(self.journal.exists())
        (self.root / "AGENTS.md").write_bytes("- Perfil padrão: Strict".encode("latin-1"))
        self.assertIn("UTF-8", self.begin("complete", "strict", expected=2))


class Waiver(JournalFlow, unittest.TestCase):
    """CA1 names no task: that link is never checked, so the journal starts with one waiver."""

    def begin(self, profile="strict"):
        self.journal.unlink(missing_ok=True)
        self.call("init", *FLAGS, "--integrations", "core-only", "--profile", profile)

    def verified(self):
        self.review(proven=True)
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")

    def decide(self, waiver="unlinked", answer="pode seguir sem tarefa", expected=0):
        return self.mark("waiver-decision", "--waiver", waiver, "--answer", answer, expected=expected)

    def test_strict_needs_an_answer_for_each_waiver(self):
        self.begin()
        self.verified()
        self.assertIn("WAIVER_DECISION_PENDING", self.call("report", "--resume", expected=1))
        out = self.mark("handoff", expected=2)
        self.assertIn("unlinked", out)
        self.assertIn("waiver-decision", out)
        self.assertIn("autoria humana não verificada", self.decide())
        self.mark("handoff", *refusals_ack(self.root, self.journal))
        out = self.call("close", "ATENDIDO", "checked", "--no-delivery", "sem registro", expected=2)
        self.assertIn("no-delivery", out)
        self.decide("no-delivery", "feche sem snapshot\nG4 ATENDIDO")
        self.call("reopen", "o close recusado entrou no diagnóstico")
        self.mark("handoff", *refusals_ack(self.root, self.journal))
        self.call("close", "ATENDIDO", "checked", "--no-delivery", "sem registro")
        out = self.call("check")
        self.assertIn("autoria humana não verificada", out)
        self.assertNotIn("\nG4 ATENDIDO", out)
        self.assertIn("autoria humana não verificada", self.journal.read_text())
        self.assertIn("autoria humana não verificada", self.call("check", "--historical"))
        report = json.loads(self.call("report"))
        self.assertEqual(["no-delivery", "unlinked"], sorted(d["waiver"] for d in report["waiver_decisions"]))
        for decision in report["waiver_decisions"]:
            self.assertIn("autoria humana não verificada", decision["authorship"])

    def test_decision_expires_with_the_target(self):
        self.begin()
        self.decide()
        (self.root / "a.txt").write_text("mudou")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.verified()
        self.assertIn("unlinked", self.mark("handoff", expected=2))
        self.decide()
        self.mark("handoff", *refusals_ack(self.root, self.journal))
        self.call("close", "ATENDIDO", "checked")

    def test_empty_or_inapplicable_decision_is_refused(self):
        self.begin()
        for waiver, answer in (("unlinked", " "), ("no-task", "sim"), ("no-ponytail", "sim")):
            before = self.journal.read_bytes()
            self.decide(waiver, answer, expected=2)
            self.assertEqual(before, self.journal.read_bytes())

    def test_removed_or_forged_decision_does_not_replay(self):
        self.begin()
        self.verified()
        self.decide()
        self.mark("handoff")
        rows = self.journal.read_text().splitlines()
        self.journal.write_text("\n".join(r for r in rows if "waiver-decision" not in r) + "\n")
        self.assertIn("unlinked", self.call("check", expected=2))
        self.call("event", data={"kind": "waiver-decision", "ref": "x", "waiver": "unlinked", "answer": "sim",
                                 "target": "0" * 64}, expected=2)

    def test_other_profiles_show_the_waiver_without_blocking(self):
        self.begin("standard")
        self.verified()
        self.mark("handoff")
        self.call("close", "ATENDIDO", "checked")
        self.assertIn("DISPENSA OU LIMITE", self.call("check"))

    def test_manual_close_stays_distinct(self):
        self.begin()
        self.call("close-manual", "--authorization", "decisão citada", "--ref", "sem G4")
        self.assertIn("G4 MANUAL REGISTRADO", self.call("check", expected=1))

    def test_documented_task_closes_with_delivery_and_no_waiver(self):
        cid, name = "F001-T001-CA01", "docs/features/F001-x/tasks/F001-T001-y/task.md"
        task = self.root / name
        task.parent.mkdir(parents=True)
        task.write_text(f"# F001-T001 — Y\n\n- Status: Em andamento\n\n## Critérios de aceite\n- [ ] {cid} — y (Origem: técnica)"
                        "\n\n## Evidências e bloqueios\n- CA01: conferido.\n")
        self.journal.unlink()
        self.call("init", *FLAGS[:3], "--integrations", "core-only", "--profile", "strict",
                  "--criterion", cid + ":manual", "--ref", "plan")
        self.review(cid, proven=True)
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T001", "--delivery-file", name)
        self.assertNotIn("DISPENSA", self.call("check"))


class Regularize(JournalFlow, unittest.TestCase):
    """A journal opened before --profile and --integrations existed is readable, but closes only by today's rules."""

    regularizes = False

    def begin(self, *extra):
        self.journal.unlink()
        self.earlier(*FLAGS, *extra)

    def regularize(self, profile="strict", mode="core-only", authorization="resposta citada", expected=0):
        return self.mark("regularize", "--profile", profile, "--integrations", mode, "--authorization", authorization,
                         expected=expected)

    def test_earlier_journal_closes_only_after_regularizing(self):
        self.begin()
        self.review()
        self.finish(close=False)
        self.assertIn("REGULARIZATION_PENDING", self.call("report", "--resume"))
        out = self.call("close", "ATENDIDO", "checked", expected=2)
        self.assertIn("regularize", out)
        self.assertIn("close-manual", out)
        self.regularize()
        self.assertIn("unlinked", self.call("close", "ATENDIDO", "checked", expected=2))
        for waiver in ("unlinked", "unproven-review"):
            self.mark("waiver-decision", "--waiver", waiver, "--answer", "sim")
        self.call("close", "ATENDIDO", "checked")
        self.assertIn("regularizado em 20", self.call("check"))
        self.regularize(expected=2)

    def test_other_profiles_close_after_regularizing(self):
        self.begin()
        self.regularize("light")
        self.review()
        self.finish()

    def test_regularizing_does_not_invent_the_missing_ponytail(self):
        self.begin()
        self.regularize(mode="complete")
        self.mark("ponytail")
        self.review()
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.assertIn("no-ponytail", self.mark("handoff", expected=2))
        self.assertIn("antes da regularização", self.call("report", expected=1))

    def test_unjustified_regularization_is_refused(self):
        self.regularize(expected=2)  # opened with both
        self.begin()
        (self.root / "AGENTS.md").write_text("- Perfil padrão: Strict fixo.\n- Modo de integrações: completo.\n")
        before = self.journal.read_bytes()
        for arguments in (("standard", "complete"), ("strict", "core-only"), ("strict", "complete", " ")):
            with self.subTest(arguments=arguments):
                self.regularize(*arguments, expected=2)
                self.assertEqual(before, self.journal.read_bytes())
        self.regularize(mode="complete")
        self.assertIn("já", self.regularize(mode="complete", expected=2))

    def test_declared_mode_is_kept(self):
        self.with_mode("complete")
        self.assertIn("outro modo", self.regularize(expected=2))
        self.regularize(mode="complete")

    def with_mode(self, mode):
        """As the commits that had --integrations but not yet --profile."""
        self.begin()
        header = json.loads(self.journal.read_text())
        self.journal.write_text(json.dumps(header | {"integrations": mode}) + "\n")

    def test_missing_profile_does_not_relax_the_task_link(self):
        self.with_mode("core-only")
        task = self.root / "docs/features/F001-x/task.md"
        task.parent.mkdir(parents=True)
        task.write_text("# F001-T001 — Y\n")
        self.mark("change", "--ca", "CA1", "--material", "no", "--environment", "no", "--path", "docs/features/F001-x/task.md")
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.assertIn("sem vínculo", self.mark("review-start", expected=2))
        self.regularize("light")
        self.assertIn("sem vínculo", self.mark("review-start", expected=2))

    def test_policy_is_checked_again_at_close(self):
        self.begin()
        self.regularize("light")
        (self.root / "AGENTS.md").write_text("- Perfil padrão: Strict fixo.\n")
        self.mark("change", "--ca", "CA1", "--material", "no", "--environment", "no", "--path", "AGENTS.md")
        self.review()
        self.finish(close=False)
        out = self.call("close", "ATENDIDO", "checked", expected=2)
        self.assertIn("perfil strict", out)
        self.assertIn("close-manual", out)

    def test_closed_earlier_journal_stays_valid(self):
        self.begin()
        current, self.script = self.script, original_verifier()
        self.review()
        self.finish()
        self.script = current
        self.call("check")
        self.call("check", "--historical")
        self.assertIn("encerrado", self.regularize(expected=2))


if __name__ == "__main__":
    unittest.main()
