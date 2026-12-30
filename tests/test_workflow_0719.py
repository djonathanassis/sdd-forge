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
        for phrase in ('Ponytail é obrigatório para implementação', 'untangle-codebase para refatoração estrutural Brownfield autorizada', 'Simplifique a solução, não os controles obrigatórios do SDD', 'core-only explicitamente escolhido'):
            self.assertIn(phrase, workflow)
        for phrase in ('invoque `ponytail` pelo mecanismo nativo', 'não use simplificação para omitir TDD aplicável', 'hook isolado ou leitura de SKILL.md não comprova invocação', 'pause a implementação', 'solicite invocação manual pelo operador', 'pause essa refatoração', 'Core-only usa o procedimento nativo'):
            self.assertIn(phrase, implement)
        self.assertIn('não altere hooks/configuração sem autorização', setup)

    def test_light_handoff_and_completion(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        for phrase in ('Invoque efetivamente `sdd-implement` antes da primeira alteração de implementação', 'inclusive bootstrap/scaffold, em todos os perfis', 'Use ticket existente ou registro no chat', 'Dispensa de revisão independente de design não dispensa revisão de código aplicável', 'validação pendente, nunca conclusão'):
            self.assertIn(phrase, workflow)
        self.assertIn('registro no chat, apresentado antes de codificar', implement)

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
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('retome sdd-setup e sua rota nativa quando aplicável', workflow)

    def test_brownfield_and_fallback(self):
        body = (SKILLS / 'sdd-workflow/references/analise-estrutural.md').read_text()
        for phrase in ('Capacidade obrigatória', 'somente leitura', 'untangle-codebase', 'disable-model-invocation: true', 'procedimento nativo', 'Hidden Links', 'Needless Links', 'Surplus', 'G0 pendente'):
            self.assertIn(phrase, body)

    def test_review_and_resume(self):
        body = (SKILLS / 'sdd-workflow/references/revisao.md').read_text()
        for phrase in ('Um único `review.md` permanente', 'diretório temporário exclusivo', 'checkpoint', 'preserve relatórios', 'autor não é confirmação independente', 'única revisão independente focalizada'):
            self.assertIn(phrase.lower(), body.lower())
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('prepare o plano da próxima tarefa elegível', core)
        self.assertIn('não a implemente antes de G3', core)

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
        for phrase in ('duas dimensões independentes', 'Identifique o produto e suas capacidades',
                       'Não trate um produto inteiro como uma tarefa Light',
                       'Uma correção financeira de duas linhas continua Strict',
                       'nunca rebaixe Strict', 'Não dispense aprovação obrigatória de Standard/Strict',
                       'ler seu arquivo pelo shell não equivale a invocá-la'):
            self.assertIn(phrase, body)

    def test_cross_feature_contract_before_g1(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        spec = (SKILLS / 'sdd-spec/references/contratos-e-testes.md').read_text()
        self.assertIn('contratos compartilhados antes de G1', core)
        for phrase in ('feature + ID ou caminho + ID', 'G1 permanece pendente',
                       'não demonstram coerência semântica', 'não mude spec aprovada'):
            self.assertIn(phrase, spec)

class ApprovalRouting0720(unittest.TestCase):
    def test_g3_retains_authorization_when_required(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        line = next(row for row in core.splitlines() if row.startswith('| G3 |'))
        self.assertIn('autorização para implementar quando necessária', line)

    """Policy regression, not proof of model compliance."""
    def test_single_gate_contract_and_partial_approval(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertNotIn('- G0:', core)
        self.assertEqual(core.count('| G0 |'), 1)
        self.assertIn('uma resposta pode aprovar várias decisões identificadas', core)
        self.assertIn('aprovação parcial não libera decisão omitida', core)
        self.assertIn('G2 obrigatório e vigente antes da decomposição Strict', core)
        self.assertIn('plano na revisão atual explicitamente aprovado antes de codificar', core)
        self.assertIn('Não transforme permissão de implementação em permissão Git', core)

    def test_resume_and_report_do_not_approve(self):
        core = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        self.assertIn('CONSISTENTE_SEM_CLOSE', core)
        self.assertIn('ATENDIDO_HISTORICO', core)
        self.assertIn('não substitui decisão, revisão ou check atual', core)
        self.assertIn('não reconstrua Red, aprovação ou revisão retroativamente', core)
        self.assertIn('não a implemente antes de G3', core)


class Followup0719(unittest.TestCase):
    def test_context7_selection_policy(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        doctor = (SKILLS / 'sdd-doctor/SKILL.md').read_text()
        setup = (SKILLS / 'sdd-setup/templates/agents-section.md').read_text()
        for phrase in ('instância autenticada configurada pelo usuário', 'duplicidade ambígua',
                       'não repita chamadas à instância falha durante a sessão',
                       'outra instância identificada e não falha', 'Não altere MCPs'):
            self.assertIn(phrase, workflow)
        for phrase in ('consulta bem-sucedida', 'não comprova cota nem chave válida',
                       'não faça consulta paga só para diagnosticar', 'UNKNOWN'):
            self.assertIn(phrase, doctor)
        self.assertIn('não repita instância com cota esgotada', setup)
        self.assertIn('Não altere MCPs nem exponha credenciais', setup)

    def test_setup_and_review_contract(self):
        setup = (SKILLS / 'sdd-setup/SKILL.md').read_text()
        prep = (SKILLS / 'sdd-setup/references/preparacao.md').read_text()
        review = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        self.assertIn('diff integral de todos os arquivos', setup)
        self.assertIn('Antes da primeira escrita', setup)
        self.assertIn('Zsh não divide escalar como Bash', prep)
        self.assertIn('ausência esperada, erro real', prep)
        self.assertIn('valida configuração, não formatação', review)
        self.assertIn('foreground ou background com as mesmas garantias', review)
        self.assertIn('não fabrique Red', review)

    def test_task_records_and_commit_scope_contract(self):
        implement = (SKILLS / 'sdd-implement/SKILL.md').read_text()
        self.assertIn('estado transitório do Git', implement)
        self.assertIn('git diff --cached --name-only --no-renames', implement)
        self.assertIn('caminho a mais ou a menos', implement)
        self.assertIn('fora dos limites', implement)
        self.assertIn('confira a seção `Evidências e bloqueios`', implement)
        for name in ('tasks.md', 'task.md'):
            template = (SKILLS / 'sdd-tasks/templates' / name).read_text()
            self.assertIn('estado transitório do Git', template)

    def test_successive_slices_contract(self):
        evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.assertIn('Fatias sucessivas', evidence)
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
