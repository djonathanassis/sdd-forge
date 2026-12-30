"""A04 contract and distribution checks, not behavioral proof of agent execution."""
from pathlib import Path
import unittest
import test_distribution as baseline

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class SpecificationPolicy(unittest.TestCase):
    def setUp(self):
        self.prd = (SKILLS / "sdd-prd/SKILL.md").read_text()
        self.spec = (SKILLS / "sdd-spec/SKILL.md").read_text()
        self.contract = (SKILLS / "sdd-spec/references/contratos-e-testes.md").read_text()

    def check(self, source, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), source.lower())

    def test_ca01_selected_feature_before_document_creation(self):
        for skill in (self.prd, self.spec):
            self.check(skill, "pedido direto", "sdd-workflow", "seleção elegível",
                       "não crie nem atualize")

    def test_ca02_trace_requirements_and_feature_identity(self):
        self.check(self.prd, "ID da funcionalidade", "HU/RF/RN/CA", "revisão das fontes")
        self.check(self.spec, "mesmo ID da funcionalidade", "IDs HU/RF/RN/CA")
        prd_template = (SKILLS / "sdd-prd/templates/prd.md").read_text()
        spec_template = (SKILLS / "sdd-spec/templates/spec.md").read_text()
        self.check(prd_template, "ID e nome da funcionalidade", "roadmap", "revisão")
        self.check(spec_template, "Feature: <ID>", "roadmap", "revisão")
        for template in (prd_template, spec_template):
            self.check(template, "| ID | História/requisito/regra | Condição e resultado esperado |")

    def test_ca03_verifiable_ca_and_seams(self):
        self.check(self.prd, "sucesso, falha, limites e permissões")
        self.check(self.spec, "--requirements na fonte dona dos CA", "por ID individual")
        self.check(self.contract, "RF/RN → CA → cenário/teste por ID individual", "seams",
                   "não execute testes nem alegue resultados")

    def test_ca04_architectural_consistency_before_g1(self):
        self.check(self.spec, "arquitetura aprovada", "não rediscuta", "HLD/LLD")
        self.check(self.contract, "conflito com a arquitetura aprovada", "fonte dona", "G1 permanece pendente")

    def test_ca05_brownfield_and_local_proportionality(self):
        for skill in (self.prd, self.spec):
            self.check(skill, "Brownfield", "equivalente", "dispensa justificada em G0", "consulta somente leitura")
        self.check(self.spec, "análise estrutural obrigatória do G0")

    def test_ca06_single_requirements_owner(self):
        self.check(self.prd, "PRD como dono (ou o spec se não houver PRD)",
                   "não crie prd.md separado")
        self.check(self.spec, "não replique histórias ou critérios", "aprovação conjunta e distinta",
                   "nem crie PRD paralelo")
        self.check(self.spec, "fonte dona dos CA")

    def test_ca07_material_questions_and_explicit_revision(self):
        self.check(self.spec, "A definir", "mantenha rascunho", "revisão atual",
                   "não declare G1")
        self.check(self.prd, "revisão atual", "bloqueios de requisitos impedem G1")

    def test_ca08_review_gate_retained(self):
        self.check(self.spec, "não revisão independente G2", "revisão independente compatível ou revisão humana registrada")
        self.check((SKILLS / "sdd-workflow/references/revisao.md").read_text(),
                   "EGM", "review.md", "independente")

    def test_ca09_invalidate_only_affected_decisions(self):
        self.check(self.prd, "alterações materiais invalidam as aprovações afetadas")
        self.check(self.spec, "invalide e sinalize aprovações afetadas", "sem reescrevê-los silenciosamente")
        self.check(self.contract, "reabra só aprovações materialmente afetadas")

    def test_ca10_no_anticipation_and_real_invocation(self):
        self.check(self.spec, "não implemente código, crie tarefas", "não crie pastas vazias")
        self.check(self.prd, "não implemente código", "não crie pastas vazias")


class CoreOnlySpecificationDistribution(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed

    def test_canonical_specification_contract_installed_in_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for path in ("sdd-prd/SKILL.md", "sdd-prd/templates/prd.md",
                             "sdd-spec/SKILL.md", "sdd-spec/templates/spec.md",
                             "sdd-spec/references/contratos-e-testes.md", "sdd-workflow/SKILL.md"):
                    self.assertEqual((dest / path).read_bytes(), (SKILLS / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
