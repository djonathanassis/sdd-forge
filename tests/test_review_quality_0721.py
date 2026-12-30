"""Coverage and reviewer-input contracts; static policy and synthetic CLI, not agent proof."""
import json
import sys
import unittest
from test_distribution import SKILLS
import test_observed_writes_0720 as fixture
from test_inventory_baseline_0721 import ORIGIN, refusals_ack, signed


class ReviewQualityPolicy(unittest.TestCase):
    def test_original_requirement_to_relevant_cases_before_implementation(self):
        workflow = (SKILLS / 'sdd-workflow/SKILL.md').read_text()
        light = next(line for line in workflow.splitlines() if line.startswith('- Light: contexto'))
        self.assertIn('requisito → CA → cenário/prova', light)
        self.assertIn('combinações relevantes de classes de entrada', light)
        self.assertIn('não estreite o pedido', light)
        plan = (SKILLS / 'sdd-plan-task/SKILL.md').read_text()
        self.assertIn('requisito → CA → cenário/prova no plano existente', plan)
        self.assertIn('Não imponha produto cartesiano', plan)

    def test_neutral_inputs_keep_both_axes_and_scope(self):
        text = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        model = text.split('## Modelos de entrada neutra por eixo (M-06)', 1)[1]
        for required in ('invocação real de code-review', 'pt-BR quando exigido',
                         'Não envie histórico do implementador', 'rótulos de Red aceito/rejeitado',
                         '### Standards — entrada focalizada', '### Spec — entrada focalizada',
                         'recibos/logs pertinentes identificados por número e caminho exato',
                         'Não dê acesso ao diretório do journal por padrão',
                         'Não esconda evidência desfavorável', 'não isolamento imposto pelo runtime',
                         'SDD-REVIEW: PASS ou SDD-REVIEW: BLOCKED', 'Modo somente leitura'):
            self.assertIn(required, model)
        self.assertIn('contexto fresco', model)
        self.assertIn('reinvoque os dois eixos', model)

    def test_coverage_gap_is_not_waived_by_previous_pass(self):
        review = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        section = review.split('## Correção focalizada de cobertura (M-03)', 1)[1]
        for required in ('ainda que o parecer anterior tenha PASS', 'test-write real para o CA',
                         'execute regressão no alvo atualizado', 'sem Red fabricado',
                         'Se teste revelar comportamento ausente', 'Não altere critérios',
                         'verifique novamente o alvo final'):
            self.assertIn(required, section)
        verify = (SKILLS / 'sdd-implement/references/verificacao.md').read_text()
        self.assertIn('Não declare cobertura de exemplo documentado sem teste/evidência correspondente', verify)
        self.assertIn('mantenha G4 pendente', verify)

    def test_explicit_crossed_classes_and_receipt_fidelity(self):
        review = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        verify = (SKILLS / 'sdd-implement/references/verificacao.md').read_text()
        evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        for required in ('decimal negativo não nulo', 'custo de re-revisão'):
            self.assertIn(required, review.split('## Correção focalizada de cobertura (M-03)', 1)[1])
        self.assertIn('Correção focalizada de cobertura (M-03) de revisao.md', verify)  # one owner, one pointer
        self.assertIn('exit bruto do comando em report.commands.receipts', review)
        self.assertIn('não conte tentativa descartada como Red aceito', evidence)
        self.assertIn('NÃO MEDIDO ou NÃO CONSULTADO', evidence)
        self.assertIn('Motivo individual ou motivo comum explícito', evidence)

    def test_handoff_requires_real_sources_and_explicit_limits(self):
        text = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        section = text.split('Conferência de afirmações materiais (M-07)', 1)[1].split('## Relatório derivado', 1)[0]
        for required in ('grep de log não é inspeção do código', 'Tail parcial ou estado inicial ausente = NÃO VERIFICADO',
                         'Mensagem real em rejections.jsonl', 'identifique hipótese como hipótese',
                         'Recibos anterior/novo', 'não generalize nota de Spec para ambos',
                         'não transforme exit 0', 'nem transforme este roteiro em novo gate mecânico'):
            self.assertIn(required, section)


class PortableReviewTransport(unittest.TestCase):
    """P1–P3: static contract only; does not prove agent behavior."""

    def section(self):
        text = (SKILLS / 'sdd-implement/references/revisao.md').read_text()
        return text, text.split('## Execução independente e sincronização (adaptação Forge)', 1)[1].split('\n## ', 1)[0]

    def test_mode_adaptation_keeps_every_independence_guarantee(self):
        text, section = self.section()
        for required in ('política própria da Forge', 'Não modifica a skill upstream',
                         'nem declara cumprimento literal', 'invocação real de code-review',
                         'dois subagentes distintos, novos', 'despacho conjunto', 'entradas neutras',
                         'mesmo baseline, fingerprint e escopo', 'somente leitura',
                         'nenhum parecer', 'retornos originais integrais', 'pelo próprio revisor',
                         'NÃO VERIFICADO'):
            self.assertIn(required, section)
        self.assertNotIn('lance em primeiro plano', text)
        self.assertEqual(text.count('## Execução independente e sincronização'), 1)

    def test_barrier_blocks_progress_while_any_axis_pending(self):
        _, section = self.section()
        self.assertIn('review-start → invocação real de code-review → despacho dos dois eixos → '
                      'aguardar ambos → conferir alvo e retornos → review-result', section)
        for required in ('nenhuma edição do alvo', 'correção antecipada', 'agregação final',
                         'verify, handoff ou G4', 'notificações e retomadas nativas',
                         'não equivale a conclusão', 'review-interrupted',
                         'sem reciclar pareceres da rodada interrompida'):
            self.assertIn(required, section)

    def test_loaded_origin_confirmed_before_dispatch(self):
        _, section = self.section()
        for required in ('origem efetivamente carregada', 'check-matt-origin.py', 'hash do SKILL.md',
                         'contrato consumido', 'não despache', 'não é invocação',
                         'Não remova cópias nem altere configurações globais'):
            self.assertIn(required, section)
        compat = (SKILLS / 'sdd-doctor/references/compatibility.md').read_text()
        prec = compat.split('## Precedência e seleção da skill de revisão', 1)[1]
        for required in ('entradas explícitas `skills`', 'mediante autorização', 'antes do congelamento do alvo',
                         'origem efetivamente carregada', 'UNKNOWN', 'não remova cópias'):
            self.assertIn(required, prec)

    def test_evidence_records_mode_and_delegates_policy(self):
        evidence = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.assertIn('modalidade real (foreground ou background)', evidence)
        self.assertIn('perda de independência', evidence)
        self.assertIn('Execução independente e sincronização', evidence)


class AdditiveCoverage(unittest.TestCase):
    call = fixture.ObservedWrites.call
    mark = fixture.ObservedWrites.mark

    def setUp(self):
        fixture.ObservedWrites.setUp(self)
        self.journal.unlink()
        self.call('init', '--observe-writes', '--review-verdicts', '--red-evidence',
                  '--criterion-evidence', '--target-evidence', '--integrations', 'core-only', '--profile', 'light',
                  '--criterion', 'CA1:new', '--ref', 'plan')
        self.mark('tdd')
        (self.root / 'test.php').write_text('initial assertion')
        self.mark('test-write', '--ca', 'CA1', '--path', 'test.php')
        self.command('red', "print('missing fixture behavior'); raise SystemExit(1)",
                     '--ca', 'CA1', '--failure-kind', 'functional', '--expect-failure', 'missing fixture behavior',
                     expected=1)
        (self.root / 'app.php').write_text('implemented')
        self.mark('change', '--ca', 'CA1', '--material', 'yes', '--environment', 'no', '--path', 'app.php')
        self.command('green', 'pass', '--ca', 'CA1')
        self.mark('read', '--name', 'revisao')
        self.review(1)

    def command(self, kind, script, *options, expected=0):
        return self.call(kind, '--ref', kind, *options, '--', sys.executable, '-c', script, expected=expected)

    def review(self, round_no):
        started = self.mark('review-start')
        a, b = self.state / 'standards.md', self.state / 'spec.md'
        a.write_text(signed(started, f'Standards fixture round {round_no}\nSDD-REVIEW: PASS\n'))
        b.write_text(signed(started, f'Spec fixture round {round_no}\nSDD-REVIEW: PASS\n'))
        self.call('review-result', '--standards', f's{round_no}', '--spec', f'p{round_no}',
                  '--standards-file', str(a), '--spec-file', str(b), '--ref', 'fixture', *ORIGIN)

    def test_additive_test_after_pass_needs_regression_and_new_review_not_fake_red(self):
        before_code = (self.root / 'app.php').read_bytes()
        (self.root / 'test.php').write_text('initial assertion\nadditional case')
        self.mark('test-write', '--ca', 'CA1', '--path', 'test.php')
        self.mark('review-start', expected=2)
        self.command('regression', 'pass', '--ca', 'CA1')
        self.mark('read', '--name', 'verificacao')
        self.command('verify', 'pass', expected=2)
        self.review(2)
        self.mark('read', '--name', 'verificacao')
        self.command('verify', 'pass')
        notices = json.loads(self.call('report', expected=1))['notices']
        self.assertEqual(1, len(notices['items']))  # the changed test passed without a new Red
        self.mark('handoff', '--ack-notices', notices['sha256'], *refusals_ack(self.root, self.journal))
        self.call('close', 'ATENDIDO', 'checked')
        report = json.loads(self.call('report', '--historical'))
        self.assertEqual(report['criteria'][0]['evidence'], 'regression')
        self.assertEqual(len(report['tdd']['recorded_reds']), 1)
        self.assertEqual(len(report['review']['rounds']), 2)
        self.assertNotEqual(report['review']['rounds'][0]['target'], report['review']['rounds'][1]['target'])
        self.assertEqual(report['criteria'][0]['target'], report['review']['reviewed_target'])
        self.assertEqual((self.root / 'app.php').read_bytes(), before_code)
        self.call('check', '--historical')


if __name__ == '__main__':
    unittest.main()
