"""A02: offline architecture routing and distribution; not agent execution."""
from pathlib import Path
import unittest
import test_distribution as baseline

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "skills/sdd-workflow"
REFERENCE = WORKFLOW / "references/arquitetura.md"


class ArchitecturePolicy(unittest.TestCase):
    def setUp(self):
        self.workflow = (WORKFLOW / "SKILL.md").read_text()

    def contract(self):
        self.assertTrue(REFERENCE.is_file(), "Missing architecture routing contract")
        return REFERENCE.read_text()

    def test_new_product_architecture_precedes_roadmap(self):
        contract = self.contract()
        self.assertIn("references/arquitetura.md", self.workflow)
        self.assertIn("mesmo com um único MVP", contract)
        self.assertIn("brief aprovado → requisitos gerais → HLD → LLD → revisão e aprovação → roadmap", contract)
        self.assertIn("antes de iniciar o roadmap ou a primeira spec", contract)
        for profile in ("Standard", "Strict"):
            route = next(line for line in self.workflow.splitlines() if line.startswith(f"- {profile}:"))
            self.assertIn("arquitetura conforme a referência", route)
            self.assertLess(route.index("arquitetura conforme a referência"), route.index("roadmap"))
            self.assertLess(route.index("roadmap"), route.index("PRD"))

    def test_pending_brief_blocks_product_architecture(self):
        contract = self.contract()
        self.assertIn("brief ausente, insuficiente ou ainda não aprovado", contract)
        self.assertIn("retorne à descoberta", contract)
        self.assertIn("não avance à arquitetura do produto", contract)

    def test_hld_approval_before_lld_and_distinct_ownership(self):
        contract = self.contract()
        self.assertIn("HLD aprovado ou equivalente suficiente e vigente", contract)
        self.assertIn("não aprove o LLD", contract)
        for phrase in ("sdd-hld", "sdd-lld", "contratos transversais", "não antecipe o design específico", "sem PRD global paralelo", "sequência única"):
            self.assertIn(phrase.lower(), contract.lower())

    def test_brownfield_uses_existing_sources(self):
        contract = self.contract()
        for phrase in ("arquitetura observada", "reutilize documentos equivalentes", "somente decisões compartilhadas afetadas", "justifique separadamente HLD, LLD e ADR"):
            self.assertIn(phrase.lower(), contract.lower())

    def test_local_changes_do_not_create_global_files(self):
        contract = self.contract()
        self.assertIn("correção localizada", contract)
        self.assertIn("não crie HLD, LLD ou roadmap", contract)
        self.assertIn("perfil e aprovações continuam regidos pelo workflow", contract)

    def test_conflicting_sources_remain_pending(self):
        contract = self.contract()
        for phrase in ("divergência entre código e documento", "registre evidência", "não escolha silenciosamente", "reabra somente as aprovações afetadas"):
            self.assertIn(phrase.lower(), contract.lower())

    def test_optional_tools_and_native_route(self):
        contract = self.contract()
        for phrase in ("grilling", "domain-modeling", "Untangle", "Context7", "Ponytail",
                       "core-only", "procedimento nativo", "não instale nem habilite"):
            self.assertIn(phrase.lower(), contract.lower())

    def test_approval_does_not_replace_existing_gates(self):
        contract = self.contract()
        for phrase in ("aprovação explícita", "não avance ao roadmap", "não substitui G1, G2 ou G3",
                       "não autoriza implementação", "não crie novo gate", "G4"):
            self.assertIn(phrase.lower(), contract.lower())
        self.assertIn("G2 obrigatório e vigente antes da decomposição Strict", self.workflow)
        self.assertIn("plano na revisão atual explicitamente aprovado antes de codificar", self.workflow)

    def test_owner_documents_and_discovery_preserved(self):
        contract = self.contract()
        self.assertIn("referência descoberta.md", contract)
        self.assertIn("references/descoberta.md", self.workflow)
        self.assertIn("templates/concepts_brief.md", (WORKFLOW / "references/descoberta.md").read_text())
        for name in ("sdd-hld", "sdd-lld"):
            skill = ROOT / "skills" / name / "SKILL.md"
            self.assertIn("aprovação explícita", skill.read_text())
        artifacts = (WORKFLOW / "references/artefatos.md").read_text()
        self.assertIn("arquitetura compartilhada aprovada", artifacts)
        self.assertIn("docs/hld.md", artifacts)
        self.assertIn("docs/lld.md", artifacts)


class CoreOnlyArchitectureDistribution(unittest.TestCase):
    """Install actual files with stubbed agent CLIs; no reviews are performed."""
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed

    def test_architecture_reference_installed_in_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                self.assertEqual((dest / "sdd-workflow/references/arquitetura.md").read_bytes(),
                                 REFERENCE.read_bytes())
                for name in ("sdd-hld", "sdd-lld", "sdd-roadmap"):
                    self.assertEqual((dest / name / "SKILL.md").read_bytes(),
                                     (ROOT / "skills" / name / "SKILL.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
