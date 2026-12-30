"""MEL-117/115: textual contracts only; agents need the real-session matrix."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_distribution import SKILLS


class Contracts(unittest.TestCase):
    def has(self, name, *terms):
        body = (SKILLS / name).read_text()
        for term in terms:
            with self.subTest(file=name, term=term):
                self.assertIn(term, body)

    def test_architecture_approval_has_a_home(self):
        self.has("sdd-workflow/references/arquitetura.md", "no próprio documento", "seção `Aprovação`",
                 "hash da versão revisada", "quem aprovou", "não é revisão independente")

    def test_approved_revision_hash_can_be_recomputed(self):
        text = (SKILLS / "sdd-workflow/references/arquitetura.md").read_text()
        command = re.search(r"`(git hash-object \S+)`", text)[1].split()
        with tempfile.TemporaryDirectory() as folder:
            document = Path(folder) / command[-1]
            document.parent.mkdir()
            document.write_text("# HLD\n")
            digest = lambda: subprocess.run(command, cwd=folder, text=True, capture_output=True, check=True).stdout.strip()
            reviewed = digest()
            self.assertRegex(reviewed, "^[0-9a-f]{40}$")
            document.write_text("# HLD\n\n## Aprovação\n")
            self.assertNotEqual(reviewed, digest())  # why the text says to run it before adding the section

    def test_mcpdoc_only_when_configured(self):
        body = (SKILLS / "sdd-setup/templates/agents-section.md").read_text()
        guard, line = body.split("- MCPDoc:", 1)[0], body.split("- MCPDoc:", 1)[1].splitlines()[0]
        self.assertIn("somente se `docs/agents/mcpdoc.json`", guard.splitlines()[-1])
        self.assertIn("list_doc_sources", line)
        context7 = next(x for x in body.splitlines() if x.startswith("- Documentação técnica:"))
        self.assertNotIn("mcpdoc", context7.casefold())
        self.has("sdd-setup/references/integracoes.md", "`MCPDoc: adiado até <condição>`")


if __name__ == "__main__":
    unittest.main()
