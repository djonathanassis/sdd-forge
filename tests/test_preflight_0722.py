"""O preflight das skills aponta para comandos e arquivos que existem."""
import re
import subprocess
import sys
import unittest
from test_distribution import SKILLS

IMPLEMENT = SKILLS / "sdd-implement"


class Preflight(unittest.TestCase):
    def section(self):
        text = (IMPLEMENT / "SKILL.md").read_text()
        self.assertLess(text.index("## 0. Preflight"), text.index("## 1. "))
        return text.split("## 0. Preflight")[1].split("\n## ")[0]

    def test_opens_with_the_steps_in_order_for_every_profile(self):
        text = self.section()
        steps = [text.index(step) for step in ('"$S" active', "`init`", '"$S" ponytail', '"$S" tdd', "Só então escreva")]
        self.assertEqual(steps, sorted(steps))
        self.assertIn("inclusive Light", text)

    def test_commands_and_files_exist(self):
        text = self.section()
        for name in re.findall(r"`((?:scripts|references)/[^`]+)`", text):
            self.assertTrue((IMPLEMENT / name).is_file(), name)
        commands = re.findall(r'"\$S" (\S+)([^`]*)`', text)
        self.assertEqual([action for action, _ in commands], ["active", "ponytail", "tdd"])
        for action, rest in commands + [("init", "--integrations --profile"), ("active", "--task")]:
            result = subprocess.run([sys.executable, "-B", str(IMPLEMENT / "scripts/check-execution.py"), action, "--help"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for option in re.findall(r"--[a-z]+", rest):
                self.assertIn(option, result.stdout)

    def test_workflow_does_not_exempt_light(self):
        text = (SKILLS / "sdd-workflow/SKILL.md").read_text()
        self.assertIn("não dispensa a skill, o journal", text)
        self.assertIn("`active --root .`", text)


if __name__ == "__main__":
    unittest.main()
