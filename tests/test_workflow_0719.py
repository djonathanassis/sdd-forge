"""Offline policy contracts; not proof of agent execution."""
import unittest
from test_distribution import ROOT, SKILLS
import test_distribution as baseline

class WorkflowPolicy(unittest.TestCase):
    def test_selective_references(self):
        root = SKILLS / 'sdd-workflow'
        core = (root / 'SKILL.md').read_text()
        for name in ('analise-estrutural.md', 'revisao.md', 'artefatos.md'):
            self.assertIn('references/' + name, core)
            self.assertTrue((root / 'references' / name).is_file())
        self.assertLess((root / 'SKILL.md').stat().st_size, (ROOT / 'migration/v0.7.18/sdd-workflow/SKILL.md').stat().st_size)

    def test_ponytail_compatibility(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text() + "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        setup = (SKILLS / 'sdd-setup/references/integracoes.md').read_text()
        for phrase in ('core-only explicitamente escolhido',):
            self.assertIn(phrase, workflow)
        for phrase in ('solicite invocação manual pelo operador', 'pause essa refatoração', 'Core-only usa o procedimento nativo'):
            self.assertIn(phrase, implement)
        self.assertIn('não altere hooks/configuração sem autorização', setup)

    def test_matt_native_setup_route(self):
        root = SKILLS / 'sdd-setup'
        setup = (root / 'SKILL.md').read_text()
        integration = (root / 'references/integracoes.md').read_text()
        native = (root / 'references/matt-nativo.md').read_text()
        for phrase in ('references/matt-nativo.md', 'uma única aprovação explícita de configuração', 'Não exija `/setup-matt-pocock-skills` no fluxo normal'):
            self.assertIn(phrase, setup)
        for phrase in ('Se já compatível, reutilize sem escrita', 'disable-model-invocation: true', 'Esta é a rota padrão nesse caso', 'não altere seu metadado', 'somente se o usuário preferir'):
            self.assertIn(phrase, integration)
        for phrase in ('Não grave sem aprovação explícita do escopo e diff', 'não escreva novamente', 'não sobrescreva', 'setup upstream não invocado', 'sem pedir outro slash command'):
            self.assertIn(phrase, native)

    def test_matt_native_configuration_contract(self):
        native = (SKILLS / 'sdd-setup/references/matt-nativo.md').read_text()
        for phrase in ('docs/agents/issue-tracker.md', 'docs/agents/domain.md', 'docs/agents/triage-labels.md', '## Agent skills', '@AGENTS.md', 'docs/features/', 'Não duplique trabalho em .scratch/', 'CONTEXT.md', 'GLOSSARY.md', 'GLOSSARY-MAP.md', 'somente quando aplicável', 'ready-for-agent não autoriza implementação', 'baseline resolvível', 'confirmação de seams', 'não aprova G0–G4', 'não autoriza Git'):
            self.assertIn(phrase, native)

    def test_brownfield_and_fallback(self):
        body = (SKILLS / 'sdd-workflow/references/analise-estrutural.md').read_text()
        for phrase in ('Capacidade obrigatória', 'somente leitura', 'untangle-codebase', 'disable-model-invocation: true', 'procedimento nativo', 'Hidden Links', 'Needless Links', 'Surplus', 'G0 pendente'):
            self.assertIn(phrase, body)

    def test_review_and_resume(self):
        body = (SKILLS / 'sdd-workflow/references/revisao.md').read_text()
        for phrase in ('Um único `review.md` permanente', 'diretório temporário exclusivo', 'checkpoint', 'preserve relatórios', 'autor não é confirmação independente', 'única revisão independente focalizada'):
            self.assertIn(phrase.lower(), body.lower())

    def test_module_references_and_canonical_review(self):
        for skill, names in (
            ('sdd-spec', ('contratos-e-testes.md',)),
            ('sdd-implement', ('scaffolds.md', 'revisao.md')),
            ('sdd-setup', ('integracoes.md',)),
        ):
            root = SKILLS / skill
            core = (root / 'SKILL.md').read_text()
            for name in names:
                self.assertIn('references/' + name, core)
                self.assertTrue((root / 'references' / name).is_file())
            self.assertLess((root / 'SKILL.md').stat().st_size,
                            (ROOT / 'migration/v0.7.18' / skill / 'SKILL.md').stat().st_size)
        setup = (SKILLS / 'sdd-setup/references/integracoes.md').read_text()
        self.assertIn('diretório temporário exclusivo', setup)
        self.assertIn('único review.md', setup)
        self.assertNotIn('docs/features/<feature>/review/', setup)

class Proportionality0720(unittest.TestCase):
    """Textual routing contracts only; real agents require separate validation."""
    def test_scope_independent_of_risk(self):
        body = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        for phrase in ('nunca rebaixe Strict',):
            self.assertIn(phrase, body)

    def test_cross_feature_contract_before_g1(self):
        spec = (SKILLS / 'sdd-spec/references/contratos-e-testes.md').read_text()
        for phrase in ('feature + ID ou caminho + ID', 'G1 permanece pendente',
                       'não demonstram coerência semântica', 'não mude spec aprovada'):
            self.assertIn(phrase, spec)

class ApprovalRouting0720(unittest.TestCase):

    """Policy regression, not proof of model compliance."""
    def test_single_gate_contract_and_partial_approval(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertNotIn('- G0:', core)
        self.assertEqual(core.count('| G0 |'), 1)

    def test_resume_and_report_do_not_approve(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('CONSISTENTE_SEM_CLOSE', core)
        self.assertIn('ATENDIDO_HISTORICO', core)


class Followup0719(unittest.TestCase):
    def test_context7_selection_policy(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        doctor = (SKILLS / 'sdd-doctor/SKILL.md').read_text()
        setup = (SKILLS / 'sdd-setup/templates/agents-section.md').read_text()
        self.assertIn('não altere MCPs', workflow)
        for phrase in ('consulta bem-sucedida', 'não comprova cota nem chave válida',
                       'não faça consulta paga só para diagnosticar', 'UNKNOWN'):
            self.assertIn(phrase, doctor)
        self.assertIn('não repita instância com cota esgotada', setup)
        self.assertIn('Não altere MCPs nem exponha credenciais', setup)

    def test_setup_and_review_contract(self):
        setup = (SKILLS / 'sdd-setup/SKILL.md').read_text()
        prep = (SKILLS / 'sdd-setup/references/preparacao.md').read_text()
        self.assertIn('diff integral de todos os arquivos', setup)
        self.assertIn('Antes da primeira escrita', setup)
        self.assertIn('Zsh não divide escalar como Bash', prep)
        self.assertIn('ausência esperada, erro real', prep)

    def test_task_records_and_commit_scope_contract(self):
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        self.assertIn('estado transitório do Git', implement)
        for name in ('tasks.md', 'task.md'):
            template = (SKILLS / 'sdd-tasks/templates' / name).read_text()
            self.assertIn('estado transitório do Git', template)

    def test_successive_slices_contract(self):
        evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.assertIn('controle negativo', evidence)
        self.assertIn('red-reject', evidence)


class Migration0718(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed
    copy_old = baseline.Distribution.copy_old

    def test_update_both_agents(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                self.copy_old('v0.7.18', agent)
                self.install(agent)
                dest = self.installed(agent)
                for p in SKILLS.rglob('*'):
                    if p.is_file():
                        self.assertEqual(p.read_bytes(), (dest / p.relative_to(SKILLS)).read_bytes())
                backups = list((dest.parent / 'modular-sdd-backups').glob('v0.7.18.*/*/SKILL.md'))
                self.assertEqual(len(backups), 11)
                for b in backups:
                    for p in (ROOT / 'migration/v0.7.18' / b.parent.name).rglob('*'):
                        if p.is_file():
                            self.assertEqual(p.read_bytes(), (b.parent / p.relative_to(ROOT / 'migration/v0.7.18' / b.parent.name)).read_bytes())
                self.install(agent)
                self.assertEqual(len(list((dest.parent / 'modular-sdd-backups').glob('v0.7.18.*/*/SKILL.md'))), 11)
