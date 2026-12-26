"""MEL-117/115: textual contracts only; agents need the real-session matrix."""
import unittest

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
