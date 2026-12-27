"""MEL-054 (partial): who reviewed, which target, and whether the archived text is the reviewer's own."""
import json
import unittest

from test_inventory_baseline_0721 import JournalFlow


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

    def transcript(self, axis, *blocks, agent=None, **row):
        path = self.state / (axis + ".jsonl")
        rows = [{"type": "user"}] + [
            {"type": "assistant", "isSidechain": True, "agentId": agent or "agent-" + axis, "message": {
                "id": str(n), "content": [block if isinstance(block, dict) else {"type": "text", "text": block}]}, **row}
            for n, block in enumerate(blocks)]
        path.write_text("\n".join(map(json.dumps, rows)))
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
        self.assertIn("journal anterior", self.call(*options, "--spec-transcript", str(self.state / "spec"), expected=2))
        self.call(*options)
        self.mark("read", "--name", "verificacao")
        self.finish()


if __name__ == "__main__":
    unittest.main()
