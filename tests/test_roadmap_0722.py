"""A03: offline routing, template and delivery compatibility; no agent invocation."""
from pathlib import Path
import runpy
import unittest
import test_distribution as baseline

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "skills/sdd-workflow"
ROADMAP = ROOT / "skills/sdd-roadmap"


class RoadmapPolicy(unittest.TestCase):
    def setUp(self):
        self.workflow = (WORKFLOW / "SKILL.md").read_text()
        self.roadmap = (ROADMAP / "SKILL.md").read_text()
        self.template = (ROADMAP / "templates/roadmap.md").read_text()

    def check(self, document, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), document.lower())

    def test_ca01_new_product_including_single_mvp(self):
        row = next(line for line in self.workflow.splitlines() if line.startswith("| Roadmap |"))
        self.check(row, "produto novo, inclusive MVP único", "evolução relevante em Brownfield")
        self.check(self.workflow, "roadmap aprovado antes do PRD/spec")
        self.check(self.roadmap, "produto novo, inclusive MVP único", "obrigatório")

    def test_ca02_approved_sources_even_direct_request(self):
        self.check(self.roadmap, "pedido direto", "brief suficiente e aprovado",
                   "HLD e LLD aprovados", "não inicie a criação do roadmap")
        self.check(self.workflow, "retorne à descoberta ou arquitetura", "não avance ao PRD/spec")

    def test_ca03_every_mvp_capability_has_a_delivery(self):
        self.check(self.roadmap, "todos os itens do escopo do MVP", "não promova itens fora do MVP",
                   "uma única linha proprietária", "não invente funcionalidades ausentes")

    def test_ca04_validate_dependency_graph(self):
        self.check(self.roadmap, "dependência inexistente", "autodependência",
                   "ciclo", "fase posterior", "impeça a aprovação")
        self.check(self.template, "dependências internas por ID", "— para nenhuma")

    def test_ca05_brownfield_reuse_and_local_exception(self):
        self.check(self.roadmap, "fonte equivalente", "evolução relevante", "justifique a dispensa em G0",
                   "não recrie um brief global", "nem crie um concorrente")
        self.check(self.workflow, "reutilize o roadmap/backlog", "correção localizada")

    def test_ca06_preserve_ids_and_approved_decisions(self):
        self.check(self.roadmap, "sem renumerar entregas", "mudanças de escopo",
                   "prioridades ou decisões materiais", "aprovação explícita da revisão atual")

    def test_ca07_eligible_next_feature(self):
        self.check(self.roadmap, "### Seleção da próxima funcionalidade", "dependências satisfeitas",
                   "ordem e prioridade aprovadas", "não escolha automaticamente outra",
                   "não autoriza implementação", "a definir")
        self.check(self.workflow, "funcionalidade elegível", "bloqueios")

    def test_ca08_status_has_evidence_and_canonical_owner(self):
        self.check(self.roadmap, "validação integrada", "tarefas necessárias concluídas",
                   "política de entrega", "snapshot", "record-delivery",
                   "não declare entrega registrada")
        self.check(self.roadmap, "status global da funcionalidade", "registro local")
        self.check(self.template, "status da tarefa", "validação integrada")
        self.check(self.workflow, "não marque a funcionalidade como concluída por contagem de tarefas")

    def test_ca09_separation_of_artifacts(self):
        self.check(self.roadmap, "não crie pastas de features vazias", "não gere specs, tarefas ou planos futuros")
        self.check(self.roadmap, "arquitetura, telas, contratos técnicos, PRDs, specs e tarefas",
                   "não prescreva mecanismos técnicos")

    def test_ca10_gates_and_existing_phases_preserved(self):
        self.check(self.workflow, "references/descoberta.md", "references/arquitetura.md",
                   "G2 obrigatório e vigente antes da decomposição Strict")
        self.check(self.roadmap, "gates de avanço do produto não substituem",
                   "não cria novo gate", "não instale nem habilite")


class DeliveryTemplate(unittest.TestCase):
    def test_canonical_row_remains_compatible_with_journal(self):
        template = (ROADMAP / "templates/roadmap.md").read_text()
        header = "| ID | Funcionalidade / valor | Prioridade | Dependências | Status | Documentação |"
        self.assertIn(header, template)
        row, = [line for line in template.splitlines() if line.startswith("| F001 |")]
        data = (row + "\n").encode()
        ce = runpy.run_path(str(ROOT / "skills/sdd-implement/scripts/check-execution.py"))
        normalize = ce["delivery_normalized"]
        normalized = normalize(data, "F001-T001", "roadmap.md")
        self.assertEqual(normalized, normalize(data.replace(b"Planejada", "Concluída".encode()), "F001-T001", "roadmap.md"))
        self.assertNotEqual(normalized, normalize(data.replace(b"A definir", b"Mutated", 1), "F001-T001", "roadmap.md"))
        with self.assertRaises(ce["JournalError"]):
            normalize(data + data, "F001-T001", "roadmap.md")


class CoreOnlyRoadmapDistribution(unittest.TestCase):
    """Real installer with stubbed CLIs."""
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed

    def test_roadmap_skill_and_template_installed_in_both_agents(self):
        for agent in ("claude-code", "opencode"):
            with self.subTest(agent=agent):
                self.install(agent)
                dest = self.installed(agent)
                self.assertEqual(len(list(dest.glob("sdd-*/SKILL.md"))), 11)
                for path in ("sdd-roadmap/SKILL.md", "sdd-roadmap/templates/roadmap.md",
                             "sdd-workflow/SKILL.md", "sdd-workflow/references/artefatos.md"):
                    self.assertEqual((dest / path).read_bytes(), (ROOT / "skills" / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
