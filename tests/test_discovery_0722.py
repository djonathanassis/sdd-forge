"""A01: offline contract checks, not evidence of agent/EGM execution."""
from pathlib import Path
import unittest
import test_distribution as baseline

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "skills/sdd-workflow"


class DiscoveryPolicy(unittest.TestCase):
    def setUp(self):
        self.workflow = (WORKFLOW / "SKILL.md").read_text()

    def reference(self):
        path = WORKFLOW / "references/descoberta.md"
        self.assertTrue(path.is_file(), "Missing discovery routing contract")
        return path.read_text()

    def test_product_scope_cannot_skip_discovery(self):
        self.assertIn("produto novo ainda sem brief aprovado", self.workflow)
        self.assertIn("references/descoberta.md", self.workflow)
        contract = self.reference()
        for phrase in ("antes de arquitetura, roadmap ou primeira spec", "não confunda abrangência com risco", "aprovação explícita"):
            self.assertIn(phrase, contract)

    def test_existing_document_and_local_change(self):
        contract = self.reference()
        for phrase in ("brief equivalente já aprovado", "não crie outro brief", "descoberta local no PRD/spec", "correção localizada"):
            self.assertIn(phrase, contract)

    def test_fallback_priority_and_selection(self):
        contract = self.reference()
        positions = [contract.index(heading) for heading in (
            "### 1. EGM", "### 2. Product Brief", "### 3. Procedimento nativo")]
        self.assertEqual(positions, sorted(positions))
        for phrase in ("EGM indisponível, incompatível", "origem não comprovada", "core-only", "não repita a entrevista", "falha ou interrupção"):
            self.assertIn(phrase, contract)

    def test_fullcycle_pin_path_and_license(self):
        contract = self.reference()
        self.assertIn("1475bd57f52884400bacea90a7ac8b3d5b75171a", contract)
        self.assertIn("dee3f8574047b02d2410d94d9432afb1a2069c2d", contract)
        self.assertIn("66b7cdd585778b534c6c97cfb6f95df543057090", contract)
        self.assertIn("docs/concepts_brief.md", contract)
        self.assertIn("licença MIT", contract)

    def test_matt_invocation_is_complementary(self):
        contract = self.reference()
        for phrase in ("grill-me", "grill-with-docs", "grilling", "domain-modeling",
                       "manual-only", "não invoque ambos por rotina", "autorização para escrita", "não altere o upstream"):
            self.assertIn(phrase, contract)

    def test_native_template_available_without_external_skill(self):
        contract = self.reference()
        self.assertIn("templates/concepts_brief.md", contract)
        template = (WORKFLOW / "templates/concepts_brief.md").read_text()
        for heading in ("Visão e problema", "Público-alvo", "Objetivos e métricas", "Escopo do MVP",
                        "Fora de escopo", "Requisitos não funcionais", "Alternativas", "Riscos",
                        "Fases do produto", "Questões em aberto", "Glossário"):
            self.assertIn(heading, template)
        self.assertIn("Rascunho", template)

    def test_setup_selects_optional_integration_without_installing(self):
        setup = ROOT / "skills/sdd-setup"
        contract = (setup / "references/integracoes.md").read_text()
        template = (setup / "templates/agents-section.md").read_text()
        for phrase in ("Product Brief opcional", "diff aprovado", "Não instale automaticamente",
                       "não é pendência bloqueante", "Em core-only"):
            self.assertIn(phrase, contract)
        self.assertIn("Product Brief da Full Cycle: fallback externo", template)

    def test_approval_and_runtime_limits(self):
        contract = self.reference()
        for phrase in ("não aprova G1 nem G2", "não crie novo gate", "não autoriza implementação",
                       "não simule invocação", "sem aprovar por silêncio", "questões bloqueantes"):
            self.assertIn(phrase, contract)
        self.assertIn("sem instalar automaticamente", contract)


class CoreOnlyDiscoveryDistribution(unittest.TestCase):
    """Real file installer, stubbed agent CLI; no discovery session is executed."""

    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed

    def test_reference_and_template_installed_in_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                self.assertFalse((dest / "product-brief").exists())
                for name in ("references/descoberta.md", "templates/concepts_brief.md"):
                    self.assertEqual((dest / "sdd-workflow" / name).read_bytes(),
                                     (WORKFLOW / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
