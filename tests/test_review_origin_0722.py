"""MEL-054 (partial): who reviewed, which target, and whether the archived text is the reviewer's own."""
import json
import shutil
import sys
import unittest

from test_inventory_baseline_0721 import ORIGIN, JournalFlow, refusals_ack, signed


class Origin(JournalFlow, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.target = self.mark("review-start").split("ALVO SHA-256: ")[1].split()[0]

    def report(self, axis, text=None):
        path = self.state / (axis + ".txt")
        path.write_text(text or f"{axis}: sem achados\nSDD-TARGET: {self.target}\nSDD-REVIEW: PASS\n")
        return path

    def result(self, *extra, expected=0, origin=("--standards-origin", "subagent", "--spec-origin", "human")):
        return self.call("review-result", "--standards", "agente A", "--spec", "pessoa B", "--standards-file",
                         str(self.state / "standards.txt"), "--spec-file", str(self.state / "spec.txt"),
                         "--ref", "x", *origin, *extra, expected=expected)

    def rounds(self):
        return json.loads(self.call("report", expected=1))["review"]["rounds"]

    def test_origin_identity_target_hash_and_verdict_are_kept(self):
        self.report("standards")
        self.report("spec")
        self.assertIn("--standards-origin", self.result(expected=2, origin=()))
        self.result()
        entry = self.rounds()[0]
        self.assertEqual({"id": "agente A", "origin": "subagent", "text": "origem declarada"}, entry["reviewers"]["Standards"])
        self.assertEqual(self.target, entry["target"])
        self.assertEqual({"Standards", "Spec"}, set(entry["report_files"]))

    def test_report_of_another_target_is_refused(self):
        self.report("standards")
        for text in ("x\nSDD-REVIEW: PASS\n", f"x\nSDD-TARGET: {'a' * 64}\nSDD-REVIEW: PASS\n",
                     f"SDD-TARGET: {self.target}\nx\nSDD-REVIEW: PASS\n",
                     f"SDD-TARGET: {'a' * 64}\nSDD-TARGET: {self.target}\nSDD-REVIEW: PASS\n"):
            with self.subTest(text=text):
                self.report("spec", text)
                self.assertIn("SDD-TARGET: " + self.target, self.result(expected=2))

    def test_summary_is_refused_when_the_transcript_is_given(self):
        original = f"parecer longo\nSDD-TARGET: {self.target}\n\nSDD-REVIEW: PASS"
        self.report("standards")
        self.report("spec")
        file = self.transcript("standards", original)
        self.assertIn("não um resumo", self.result("--standards-transcript", str(file), expected=2))
        self.report("standards", original + "\n")
        self.result("--standards-transcript", str(file))
        self.assertEqual("igual ao da transcrição", self.rounds()[0]["reviewers"]["Standards"]["text"])
        self.assertEqual("agent-standards", self.rounds()[0]["reviewers"]["Standards"]["agent"])

    def test_hand_back_call_counts_as_the_return(self):
        text = self.report("standards").read_text()
        self.report("spec")
        file = self.transcript("standards", {"type": "tool_use", "name": "SubagentHandback", "input": {"message": text}},
                               "Entreguei o parecer, com SDD-REVIEW: PASS")
        self.assertIn("origem human", self.result("--standards-transcript", str(file), expected=2,
                                                  origin=("--standards-origin", "human", "--spec-origin", "human")))
        self.result("--standards-transcript", str(file))

    def test_only_the_return_counts_not_a_draft_or_a_prompt(self):
        text = self.report("standards").read_text()
        self.report("spec")
        handback = {"type": "tool_use", "name": "SubagentHandback", "input": {"message": "Retifico: bloqueado."}}
        for case, blocks in (("draft", ({"type": "tool_use", "name": "Write", "input": {"content": text}}, "Retifico: bloqueado.")),
                             ("prompt", ({"type": "tool_use", "name": "Agent", "input": {"prompt": text}}, "não concluí")),
                             ("other tool", ({"type": "tool_use", "name": "SendMessage", "input": {"message": text}}, "Retifico: bloqueado.")),
                             ("earlier text", (text, "Retifico: bloqueado.")),
                             ("earlier hand-back", (text, handback)),
                             ("unfinished", (text, {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}))):
            with self.subTest(case):
                file = self.transcript("standards", *blocks)
                self.assertIn("transcrição", self.result("--standards-transcript", str(file), expected=2))

    def test_edited_origin_is_refused_on_replay(self):
        self.report("standards")
        self.report("spec")
        self.result()
        saved = self.journal.read_text()
        for change in ('"text": "igual ao da transcrição"', '"text": "origem declarada", "independent": true'):
            with self.subTest(change):
                edited = saved.replace('"text": "origem declarada"', change)
                self.assertNotEqual(saved, edited)
                self.journal.write_text(edited)
                self.assertIn("origem", self.call("check", expected=2))

    def test_transcript_must_belong_to_distinct_subagents(self):
        broken = self.transcript("standards", "x")
        broken.write_text('{"type": "assis')
        self.report("standards")
        self.report("spec")
        self.assertIn("transcrição ilegível", self.result("--standards-transcript", str(broken), expected=2))
        a, b = self.report("standards").read_text(), self.report("spec").read_text()
        main = self.transcript("standards", a, isSidechain=False)
        self.assertIn("subagente", self.result("--standards-transcript", str(main), expected=2))
        same = [str(self.transcript(axis, text, agent="um")) for axis, text in (("standards", a), ("spec", b))]
        self.assertIn("distintos", self.result("--standards-transcript", same[0], "--spec-transcript", same[1], expected=2,
                                                origin=("--standards-origin", "subagent", "--spec-origin", "subagent")))
        self.report("spec")
        self.result()  # a refused attempt leaves the round open


    def test_transcript_alone_archives_the_original_text(self):
        text = f"parecer longo\n\nSDD-TARGET: {self.target}\nSDD-REVIEW: PASS\n"
        for axis in ("standards", "spec"):
            self.transcript(axis, axis + " " + text)
        ids = ("--standards-transcript", "standards", "--spec-transcript", "agent-spec")
        self.call("review-result", "--standards", "A", "--spec", "B", "--ref", "x", *ids, "--standards-origin", "subagent",
                  "--spec-origin", "subagent")
        entry = self.rounds()[0]
        self.assertEqual("spec " + text, (self.journal.parent / f"review-{entry['report_files']['Spec']}.txt").read_text())
        self.assertEqual({"igual ao da transcrição"}, {r["text"] for r in entry["reviewers"].values()})
        self.assertEqual(64, len(entry["reviewers"]["Spec"]["transcript_sha256"]))
        self.assertNotIn("sem origem comprovada", self.call("check", expected=1))

    def test_transcript_from_elsewhere_or_earlier_proves_nothing(self):
        text = self.report("standards").read_text()
        self.report("spec")
        for case, row, message in (("other project", {"cwd": str(self.state)}, "outro projeto"),
                                   ("earlier round", {"timestamp": "2026-01-01T00:00:00.000Z"}, "anterior ao review-start"),
                                   ("unknown format", {"timestamp": None}, "formato não reconhecido"),
                                   ("no time zone", {"timestamp": "2999-01-01T00:00:00"}, "formato não reconhecido"),
                                   ("other structure", {"message": {"id": "m", "content": "texto"}}, "formato não reconhecido")):
            with self.subTest(case):
                self.transcript("standards", text, **row)
                self.assertIn(message, self.result("--standards-transcript", "standards", expected=2))
        copy = shutil.copy(self.transcript("standards", text), self.state / "agent-copia.jsonl")
        for value in (str(copy), "inexistente", "../x", "*"):
            with self.subTest(value):
                self.assertIn("-transcript", self.result("--standards-transcript", value, expected=2))
        (self.state / "standards.txt").unlink()
        p = self.call("review-result", "--standards", "A", "--spec", "B", "--ref", "x", "--spec-file",
                      str(self.state / "spec.txt"), "--standards-origin", "subagent", "--spec-origin", "subagent", expected=2)
        self.assertIn("--standards-transcript", p)

    def test_refused_report_says_what_was_found_and_how_to_recover(self):
        target = "SDD-TARGET: " + self.target
        self.report("standards")
        for text, found in (("x\nSDD-REVIEW: PASS\n", "nenhuma linha SDD-TARGET"),
                            (f"{target}\nx\nSDD-REVIEW: PASS\n", "fora da penúltima linha"),
                            (f"{target}\n{target}\nSDD-REVIEW: PASS\n", "2 linhas SDD-TARGET"),
                            (f"x\nSDD-TARGET: {'a' * 64}\nSDD-REVIEW: PASS\n", "outro alvo"),
                            ("x\nSDD-TARGET: senha\nSDD-REVIEW: PASS\n", "outro alvo")):
            with self.subTest(found):
                self.report("spec", text)
                out = self.result(expected=2)
                self.assertIn(found, out)
                self.assertIn("penúltima", out)
                self.assertIn("mesmo revisor", out)
                self.assertNotIn("senha", out)
        self.transcript("standards", f"Tudo certo.\n{target}")
        out = self.result("--standards-transcript", "standards", expected=2)
        self.assertIn("falta a linha SDD-REVIEW", out)
        self.assertIn("mesmo revisor", out)
        self.report("spec")
        self.result()  # following the way out works

    def test_round_opening_gives_the_last_two_lines_ready(self):
        self.report("standards")
        self.report("spec")
        self.result()
        out = self.mark("review-start")
        self.assertIn(f"SDD-TARGET: {self.target}\nSDD-REVIEW: PASS ou BLOCKED", out)
        self.assertIn("Não edite nada", out)

    def test_summary_with_a_real_id_is_compared_without_being_asked(self):
        original = f"parecer longo, com ressalvas\nSDD-TARGET: {self.target}\nSDD-REVIEW: PASS\n"
        self.transcript("a1b2c3d4", original)
        self.report("standards")
        self.report("spec")
        origin = ("--standards-origin", "subagent", "--spec-origin", "human", "--standards", "subagente Standards a1b2c3d4")
        out = self.result(expected=2, origin=origin)
        self.assertIn("não um resumo", out)
        self.assertIn("--standards-transcript a1b2c3d4", out)
        self.transcript("a1b2c3d4", "sem as linhas pedidas")  # the verdict was added by whoever wrote the file
        self.assertIn("falta a linha SDD-REVIEW", self.result(expected=2, origin=origin))
        self.transcript("a1b2c3d4", original)
        self.report("standards", original)
        self.result(origin=origin)
        self.assertEqual("igual ao da transcrição", self.rounds()[0]["reviewers"]["Standards"]["text"])

    def test_id_of_a_subagent_declared_as_human_is_compared_too(self):
        self.transcript("a1b2c3d4", f"ruim\nSDD-TARGET: {self.target}\nSDD-REVIEW: BLOCKED")
        self.report("standards")
        self.report("spec")
        origin = ("--standards-origin", "human", "--spec-origin", "human", "--standards", "pessoa a1b2c3d4")
        self.assertIn("não um resumo", self.result(expected=2, origin=origin))
        self.report("standards", f"ruim\nSDD-TARGET: {self.target}\nSDD-REVIEW: BLOCKED")
        self.assertIn("não combina com origem human", self.result(expected=2, origin=origin))

    def test_transcript_that_cannot_be_compared_stays_unproven(self):
        self.report("spec")
        origin = ("--standards-origin", "subagent", "--spec-origin", "human", "--standards", "a1b2c3d4")
        for row in ({"cwd": str(self.state)}, {"timestamp": None}, {"isSidechain": False}):
            with self.subTest(row):
                text = self.report("standards").read_text()
                self.transcript("a1b2c3d4", text, **row)
                self.result(origin=origin)
                self.assertEqual("origem declarada", self.rounds()[-1]["reviewers"]["Standards"]["text"])
                self.mark("read", "--name", "revisao")
                self.target = self.mark("review-start").split("ALVO SHA-256: ")[1].split()[0]
                self.report("spec")

    def test_waiver_tells_that_a_transcript_was_there(self):
        self.transcript("outro", "x")
        self.report("standards")
        self.report("spec")
        self.result()
        self.assertIn("havia transcrição de subagente", self.call("check", expected=1))
        self.assertEqual([True], [r["transcript_seen"] for r in self.rounds()[0]["reviewers"].values() if "transcript_seen" in r])

    def test_waiver_does_not_mention_what_was_not_there(self):
        self.transcript("outro", "x", cwd=str(self.state))
        self.report("standards")
        self.report("spec")
        self.result()
        self.assertNotIn("havia transcrição", self.call("check", expected=1))

    def test_round_opening_shows_the_command_and_a_declared_text_is_shown_as_such(self):
        self.report("standards")
        self.report("spec")
        self.result()
        self.assertIn("sem origem comprovada", self.call("check", expected=1))
        self.assertIn("--standards-transcript ID", self.mark("review-start"))


class Strict(JournalFlow, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.journal.unlink()
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                  "--profile", "strict", "--criterion", "CA1:manual", "--ref", "plan")

    def ready(self, proven):
        self.review(proven=proven)
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.decide("unlinked")

    def decide(self, waiver):
        self.mark("waiver-decision", "--waiver", waiver, "--answer", "sim")

    def test_unproven_reports_need_a_human_decision(self):
        self.ready(proven=False)
        self.assertIn("unproven-review", self.mark("handoff", expected=2))
        self.decide("unproven-review")
        self.finish_strict()

    def test_manual_review_does_not_inherit_the_proof_of_an_earlier_round(self):
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        started = self.mark("review-start")
        for axis in ("standards", "spec"):
            self.transcript(axis, signed(started, axis + "\nSDD-REVIEW: BLOCKED\n"))
        self.call("review-result", "--standards", "a", "--spec", "b", "--ref", "review", "--standards-transcript", "standards",
                  "--spec-transcript", "spec", *ORIGIN, expected=1)
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        self.call("event", data={"kind": "review-manual", "ref": "x", "authorization": "sim"})
        self.mark("read", "--name", "verificacao")
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.decide("unlinked")
        self.assertIn("unproven-review", self.mark("handoff", expected=2))

    def test_proven_reports_need_none(self):
        self.ready(proven=True)
        self.finish_strict()

    def finish_strict(self):
        self.mark("handoff", *refusals_ack(self.root, self.journal))
        self.call("close", "ATENDIDO", "checked")
        self.call("check")

    def test_journal_closed_before_the_rule_still_replays(self):
        self.ready(proven=False)
        self.decide("unproven-review")
        self.finish_strict()
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        del rows[0]["disclosure"]
        for row in rows:
            row.get("event", {}).pop("notices_ack", None)
        rows = [row for row in rows if row.get("event", {}).get("waiver") != "unproven-review"]
        self.journal.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.call("check")
        self.call("check", "--historical")


class Earlier(JournalFlow, unittest.TestCase):
    def test_earlier_journal_keeps_its_rules(self):
        self.earlier_for_delivery()
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        for axis in ("standards", "spec"):
            (self.state / axis).write_text(axis + "\nSDD-REVIEW: PASS\n")
        options = ("review-result", "--standards", "A", "--spec", "B", "--standards-file", str(self.state / "standards"),
                   "--spec-file", str(self.state / "spec"), "--ref", "x")
        self.assertIn("journal anterior", self.call(*options, "--spec-transcript", "spec", expected=2))
        self.call(*options)
        self.mark("read", "--name", "verificacao")
        self.finish()


if __name__ == "__main__":
    unittest.main()
