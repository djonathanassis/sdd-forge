"""I6-R3: interface checks and a second application enter the journal without loosening any gate."""
import json
from pathlib import Path
import re
import sys
import unittest

from test_journal_continuity_0722 import CID, Work

ENV = "F001-T001-CA02"


class Interface(Work, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.open("a", "--criterion", ENV + ":environment")

    def look(self, cid=CID, *extra, expected=0):
        return self.mark("manual", "--ca", cid, *extra, expected=expected)

    def environment(self, name, expected=0):
        (self.root / name).write_text("FROM x\n")
        self.mark("change", "--ca", ENV, "--material", "yes", "--environment", "yes", "--path", name)
        self.check(expected)

    def check(self, expected=0):
        return self.call("environment-check", "--ca", ENV, "--ref", "sobe", "--", sys.executable, "-c", "pass", expected=expected)

    def prepare(self, expected=0):
        return self.call("prepare", "--ref", "build", "--", sys.executable, "-c", "pass", expected=expected)

    def test_visual_check_adds_to_the_automated_evidence(self):
        full = ("--by", "agente, navegador", "--how", "abriu a página e conferiu o total")
        self.mark("tdd")
        self.look(CID, *full, expected=2)  # before the Green it would replace it
        self.implement()
        self.assertIn("--by e --how", self.look(expected=2))
        self.look(CID, *full)
        criteria = {c["id"]: c for c in json.loads(self.call("report", expected=1))["criteria"]}
        self.assertEqual("green", criteria[CID]["evidence"])
        self.assertEqual("agente, navegador", criteria[CID]["complementary"][0]["by"])
        self.environment("Dockerfile")
        self.look(ENV, *full)

    def test_visual_check_does_not_renew_evidence_after_a_change(self):
        self.implement()
        self.environment("Dockerfile")
        self.round("BLOCKED")
        self.change("app.py", "def total():\n    return 1 + 2\n")
        self.look(CID, "--by", "a", "--how", "b", expected=2)
        self.python("regression")
        self.check()
        self.round()

    def test_second_application_is_prepared_after_the_first_evidence(self):
        self.implement()
        self.assertIn("change --environment yes", self.prepare(expected=2))
        (self.root / "web.Dockerfile").write_text("FROM y\n")
        self.mark("change", "--ca", ENV, "--material", "yes", "--environment", "yes", "--path", "web.Dockerfile")
        self.prepare()
        self.prepare()
        self.mark("read", "--name", "revisao")
        self.assertIn("evidência", self.mark("review-start", expected=2))  # the environment must be proven again
        self.check()
        self.prepare(expected=2)
        self.mark("review-start")
        self.assertIn("review-interrupted", self.prepare(expected=2))


class References(unittest.TestCase):
    skills = Path(__file__).parents[1] / "skills"

    def headings(self, name):
        text = (self.skills / "sdd-implement/references" / name).read_text()
        return text, [re.sub(r" \(.*?\)|: casos$|,.*", "", line[3:]) for line in text.splitlines() if line.startswith("## ")]

    def test_index_reaches_every_section_of_the_rare_cases(self):
        normal, _ = self.headings("evidencias.md")
        rare, sections = self.headings("evidencias-casos.md")
        index = normal.split("|---|---|\n")[1].split("\n\n")[0]
        named = [name.strip().removesuffix(": casos") for row in index.splitlines() for name in row.split("|")[-2].split(";")]
        for name in named:
            with self.subTest(index=name):
                self.assertRegex(rare, rf"(?m)^(#+ |\*\*){name}")
        for section in sections:
            with self.subTest(section=section):
                self.assertTrue([name for name in named if section.startswith(name)])

    def test_other_files_point_to_the_file_that_has_the_section(self):
        _, moved = self.headings("evidencias-casos.md")
        moved = set(moved) - set(self.headings("evidencias.md")[1])
        for path in sorted(self.skills.rglob("*.md")):
            for name in re.findall(r"([^.;:]*)\bevidencias\.md", path.read_text()):
                with self.subTest(file=path.name):
                    self.assertFalse([s for s in moved if s in name] or re.search("record-delivery|review-interrupted|--clean-copy", name))


if __name__ == "__main__":
    unittest.main()
