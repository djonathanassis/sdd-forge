"""Post TEST-0721-01 audit: reclassify, red-reject --receipt and tool-update with all eight
journal modes and an installed tool manifest. Synthetic CLI evidence, no real agent."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
import test_tool_evidence_0721 as fixture
from test_inventory_baseline_0721 import ORIGIN, open_earlier, regularize_earlier, signed

AUTH = "usuário aprovou plano rev. 3: CA1 new -> regression"
LEGACY_0720 = Path(__file__).resolve().parents[1] / 'migration/v0.7.20/sdd-implement/scripts/check-execution.py'


class Reclassify(unittest.TestCase):
    call = fixture.ToolEvidence.call
    mark = fixture.ToolEvidence.mark
    report = fixture.ToolEvidence.report
    init = fixture.ToolEvidence.init

    def setUp(self):
        fixture.ToolEvidence.setUp(self)  # installed copy + journal with tool manifest
        self.journal.unlink()
        self.call('init', '--observe-writes', '--review-verdicts', '--red-evidence', '--criterion-evidence',
                  '--reference-evidence', '--target-evidence', '--attempt-evidence', '--tool-evidence',
                  '--integrations', 'core-only', '--profile', 'light',
                  '--criterion', 'CA1:new', '--criterion', 'CA2:new', '--ref', 'plan')
        self.mark('tdd')
        self.n = 0

    def write(self, name='test.php', ca='CA1', kind='test-write', material=(), expected=0):
        self.n += 1
        path = self.root / name
        before = path.read_text() if path.exists() else None
        path.write_text(f'content {self.n}')
        out = self.mark(kind, *(('--ca', ca) if ca else ()), '--path', name, *material, expected=expected)
        if expected:  # refused: undo it, since the next Red requires every write to be recorded
            if before is None:
                path.unlink()
            else:
                path.write_text(before)
        return out

    def change(self, ca='CA1', name='app.php'):
        self.write(name, ca, 'change', ('--material', 'yes', '--environment', 'no'))

    def red(self, ref, ca='CA1', script='pass', expected=2):
        return self.call('red', '--ref', ref, '--ca', ca, '--failure-kind', 'functional',
                         '--expect-failure', 'expected marker', '--', sys.executable, '-c', script,
                         expected=expected)

    def reject(self, ca='CA1', receipt=None, expected=0):
        extra = ['--receipt', str(receipt)] if receipt is not None else []
        return self.call('red-reject', '--ref', 'motivo real', '--ca', ca, *extra, expected=expected)

    def reclassify(self, ca='CA1', expected=0):
        return self.call('reclassify', '--ref', 'comportamento já existia', '--ca', ca,
                         '--authorization', AUTH, expected=expected)

    def regression(self, ca='CA1', expected=0):
        return self.call('regression', '--ref', 'regressão ' + ca, '--ca', ca,
                         '--', sys.executable, '-c', 'pass', expected=expected)

    def stuck(self, ca='CA1'):
        self.write(ca=ca)
        self.red('born green ' + ca)
        self.reject(ca)

    def other_done(self):
        self.write(ca='CA2')
        self.red('red CA2', 'CA2', "print('expected marker'); raise SystemExit(1)", expected=1)
        self.change('CA2')
        self.call('green', '--ref', 'green CA2', '--ca', 'CA2', '--', sys.executable, '-c', 'pass')

    def review(self, expected=0):
        self.mark('read', '--name', 'revisao')
        out = self.mark('review-start', expected=expected)
        if not expected:
            a, b = self.state / 'standards.md', self.state / 'spec.md'
            a.write_text(signed(out, 'Standards\nSDD-REVIEW: PASS\n'))
            b.write_text(signed(out, 'Spec\nSDD-REVIEW: PASS\n'))
            self.call('review-result', '--standards', 's', '--spec', 'p',
                      '--standards-file', str(a), '--spec-file', str(b), '--ref', 'review',
                      *(ORIGIN if "reviewer_origin" in self.journal.read_text() else ()))
        return out

    def finish(self, expected=0):
        self.mark('read', '--name', 'verificacao')
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass')
        sha = self.report()['rejections']['snapshot']['sha256']
        self.mark('handoff', '--ack-rejections', sha)
        return self.call('close', 'ATENDIDO', 'checked', expected=expected)

    # Recovery path and privacy

    def test_reclassify_typed_regression_closes_without_rewriting_history(self):
        self.stuck()
        self.other_done()
        self.assertIn('evidência automatizada', self.review(expected=2))
        history = self.journal.read_bytes()
        self.reclassify()
        self.assertIn('Red deve preceder', self.red('fabricated', expected=2))
        self.regression()
        self.review()
        self.finish()
        self.assertTrue(self.journal.read_bytes().startswith(history))
        header = json.loads(self.journal.read_text().splitlines()[0])
        self.assertEqual(header['criteria'][0], {'id': 'CA1', 'kind': 'new'})
        for scope in ((), ('--historical',)):
            r = self.report(*scope, expected=0)
            self.assertEqual(r['criteria'][0]['kind'], 'regression')
            self.assertEqual(r['criteria'][0]['reclassified_from'], {'kind': 'new'})
            self.assertNotIn(AUTH, json.dumps(r, ensure_ascii=False))
            self.assertNotIn('comportamento já existia', json.dumps(r, ensure_ascii=False))

    def test_reclassify_refused_without_authorization_states_cause(self):
        self.stuck()
        out = self.call('event', data={'kind': 'reclassify', 'id': 'CA1', 'ref': 'x', 'authorization': ' '},
                        expected=2)
        self.assertIn('reclassificação exige', out)
        p = subprocess.run([sys.executable, str(self.script), 'reclassify', str(self.journal),
                            '--ref', 'x', '--ca', 'CA1'], cwd=self.root, text=True, capture_output=True)
        self.assertEqual((p.returncode, p.stdout), (2, ''))
        self.assertIn('the following arguments are required: --authorization', p.stderr)
        self.assertIn('critério desconhecido', self.reclassify('CA9', expected=2))

    # Audit S1/P1, P2: typed regression with stable target only

    def test_green_after_reclassify_refused(self):
        self.stuck()
        self.reclassify()
        self.assertIn('regressão tipada, não Green',
                      self.call('green', '--ref', 'g', '--ca', 'CA1', '--', sys.executable, '-c', 'pass',
                                expected=2))

    def test_untyped_run_and_event_regression_refused(self):
        self.stuck()
        self.reclassify()
        self.call('run', '--', sys.executable, '-c', 'pass')
        out = self.call('event', data={'kind': 'regression', 'ids': ['CA1'], 'ref': 'manual'}, expected=2)
        self.assertIn('regressão tipada', out)

    def test_regression_with_unstable_target_refused(self):
        self.stuck()
        self.reclassify()
        out = self.call('regression', '--ref', 'r', '--ca', 'CA1', '--', sys.executable, '-c',
                        "open('app.php', 'w').write('moved')", expected=2)
        self.assertIn('alvo estável', out)

    # Audit S2/P4, S3, P3, P5, P6, P7: preconditions

    def test_material_change_without_ids_blocks(self):
        self.stuck()
        self.write('lib.php', None, 'change', ('--material', 'yes', '--environment', 'no'))
        self.assertIn('reclassificação exige', self.reclassify(expected=2))

    def test_pending_failed_red_blocks_until_rejected_by_receipt(self):
        self.write()
        self.red('first', script="print('other'); raise SystemExit(1)")  # #1: marker missing
        self.write()
        self.red('second')  # #2: born green
        self.reject()  # discharges #2 only
        self.assertIn('sem Red pendente', self.reclassify(expected=2))
        self.assertIn('ainda não rejeitada', self.reject(receipt=2, expected=2))
        self.reject(receipt=1)
        self.assertIn('ainda não rejeitada', self.reject(receipt=1, expected=2))
        self.reclassify()
        r = self.report()
        receipts = {x['receipt']: x for x in r['commands']['receipts']}
        self.assertTrue(receipts[1]['rejected'] and receipts[2]['rejected'])

    def test_unproven_red_without_later_attempt_cannot_be_rejected(self):
        self.write()
        self.red('only', script="print('other'); raise SystemExit(1)")
        self.assertIn('superado por tentativa posterior', self.reject(receipt=1, expected=2))
        self.assertIn('ainda não rejeitada', self.reject(receipt=9, expected=2))

    def test_accepted_red_ever_blocks_even_after_test_write(self):
        self.write()
        self.red('legit', script="print('expected marker'); raise SystemExit(1)", expected=1)
        self.red('second born green')
        self.reject()
        self.write()
        self.assertIn('reclassificação exige', self.reclassify(expected=2))

    def test_later_failed_retry_with_same_ref_stays_pending(self):
        self.write()
        self.red('same')  # born green
        self.call('red', '--ref', 'same', '--ca', 'CA1', '--failure-kind', 'functional',
                  '--expect-failure', 'expected marker', '--changed-reason', 'binário trocado',
                  '--', '/nonexistent-127', expected=2)
        self.assertIn('ainda pendente', self.reject(expected=2))
        self.assertIn('reclassificação exige', self.reclassify(expected=2))

    def test_born_green_with_unstable_target_does_not_enable(self):
        self.write()
        self.red('moving', script="open('app.php', 'w').write('moved')")
        self.reject()
        self.assertIn('alvo estável', self.reclassify(expected=2))

    def test_open_cycle_on_other_criterion_blocks(self):
        self.stuck()
        self.other_done()
        self.write(ca='CA2')  # reopens CA2 after its Green
        self.red('red CA2 slice 2', 'CA2', "print('expected marker'); raise SystemExit(1)", expected=1)
        self.assertIn('ciclo aberto', self.reclassify(expected=2))

    def test_test_write_after_rejection_requires_new_attempt(self):
        self.stuck()
        self.write()
        self.assertIn('reclassificação exige', self.reclassify(expected=2))

    # Audit B1: authorized tool transition

    def edit_tool(self):
        with (self.install / 'references/revisao.md').open('a') as f:
            f.write('\nfixture update\n')

    def tool_update(self, expected=0):
        return self.call('tool-update', '--ref', 'correção do journal', '--authorization', AUTH,
                         expected=expected)

    def test_tool_update_recovers_journal_and_records_transition(self):
        self.stuck()
        self.other_done()
        self.mark('read', '--name', 'revisao')
        self.assertIn('nenhum comando ou revisão aberta', self.tool_update(expected=2))  # identical tool
        self.edit_tool()
        history = self.journal.read_bytes()
        self.assertIn('ferramental divergiu', self.reclassify(expected=2))
        self.assertEqual(self.journal.read_bytes(), history)
        self.tool_update()
        self.assertTrue(self.journal.read_bytes().startswith(history))
        self.reclassify()
        self.regression()
        self.assertIn('leia revisao', self.mark('review-start', expected=2))  # changed reference re-read
        self.review()
        self.finish()
        r = self.report(expected=0)
        tool = r['tool_integrity']
        self.assertEqual(tool['status'], 'match')
        self.assertEqual(len(tool['updates']), 1)
        self.assertEqual(tool['updates'][0]['changed'], ['references/revisao.md'])
        self.assertEqual(tool['updates'][0]['after'], tool['close_snapshot'])
        self.assertNotIn(AUTH, json.dumps(r, ensure_ascii=False))
        header = json.loads(self.journal.read_text().splitlines()[0])
        self.assertEqual(tool['updates'][0]['before'], fixture.hashlib.sha256(json.dumps(
            header['tool_manifest'], sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()).hexdigest())

    def test_tool_update_refusals(self):
        self.edit_tool()
        self.call('tool-update', '--ref', 'x', '--authorization', ' ', expected=2)
        header = json.loads(self.journal.read_text().splitlines()[0])['tool_manifest']
        before = fixture.hashlib.sha256(json.dumps(
            header, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()
        other = dict(header, **{'SKILL.md': '0' * 64})
        good = {'type': 'tool-update', 'before': before, 'tool_manifest': other, 'authorization': 'a', 'ref': 'r'}
        history = self.journal.read_bytes()
        # M3: each forged row differs from the valid control in exactly one field
        for row, refused in ((good, False), (dict(good, before='0' * 64), True),
                             (dict(good, tool_manifest={}), True)):
            self.journal.write_bytes(history + (json.dumps(row) + '\n').encode())
            out = self.call('check', expected=2 if refused else 1)  # control: only tool mismatch pending
            (self.assertIn if refused else self.assertNotIn)('tool-update exige', out)

    def test_tool_update_reports_a_reference_the_earlier_skill_did_not_have(self):
        header, *rows = self.journal.read_text().splitlines()
        header = json.loads(header)
        new = 'references/evidencias-casos.md'
        header['tool_manifest'] = {k: v for k, v in header['tool_manifest'].items() if k != new}
        self.journal.write_text('\n'.join([json.dumps(header), *rows]) + '\n')
        self.tool_update()
        tool = self.report()['tool_integrity']
        self.assertEqual('match', tool['status'])
        self.assertEqual([new], tool['updates'][0]['changed'])

    def handed_off(self):
        self.stuck()
        self.other_done()
        self.reclassify()
        self.regression()
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass')
        sha = self.report()['rejections']['snapshot']['sha256']
        self.mark('handoff', '--ack-rejections', sha)

    def test_tool_update_after_handoff_requires_reopen(self):
        self.handed_off()
        self.edit_tool()
        history = self.journal.read_bytes()
        self.assertIn('tool-update após handoff exige reopen', self.tool_update(expected=2))
        self.assertIn('ferramental divergiu', self.call('close', 'ATENDIDO', 'checked', expected=2))
        self.assertEqual(self.journal.read_bytes(), history)

    def test_reopen_and_tool_update_require_new_review_verify_and_handoff(self):
        self.handed_off()
        self.edit_tool()
        self.call('reopen', 'ferramental atualizado após handoff')
        self.tool_update()
        sha = self.report()['rejections']['snapshot']['sha256']
        self.assertIn('alvo atual não corresponde', self.mark('handoff', '--ack-rejections', sha, expected=2))
        self.assertIn('comando final exige revisão', self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass',
                                                    expected=2))
        self.assertIn('leia verificacao após revisão', self.mark('read', '--name', 'verificacao', expected=2))
        self.assertIn('G4 PENDENTE', self.call('close', 'ATENDIDO', 'checked', expected=1))
        self.review()
        self.finish()
        tool = self.report(expected=0)['tool_integrity']
        self.assertEqual((tool['status'], len(tool['updates'])), ('match', 1))
        self.assertEqual(tool['close_snapshot'], tool['updates'][0]['after'])

    def test_tool_update_refused_with_open_review(self):
        self.stuck()
        self.other_done()
        self.reclassify()
        self.regression()
        self.mark('read', '--name', 'revisao')
        self.mark('review-start')
        self.edit_tool()
        self.assertIn('revisão aberta', self.tool_update(expected=2))


    # Audit R2 regressions: each Red attempt keeps its own pending state

    def test_a1_test_write_between_born_green_and_rejection_blocks(self):
        self.write()
        self.red('born green')
        self.write()  # test changed after the attempt, before its rejection
        self.reject()
        self.assertIn('nova tentativa', self.reclassify(expected=2))

    def a2(self, failing, script='pass'):
        self.write()
        self.red('A')  # #1 born green
        self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional',
                  '--expect-failure', 'expected marker', '--changed-reason', 'outra execução',
                  '--', *failing, expected=2)  # #2 fails, same ref
        self.red('B')  # #3 born green

    def test_a2_infra_failure_keeps_earlier_born_green_pending(self):
        self.a2(['/nonexistent-127'])
        self.assertIn('falha de infraestrutura', self.reject(receipt=2, expected=2))
        self.reject(receipt=3)
        self.assertIn('sem Red pendente', self.reclassify(expected=2))

    def test_a2_functional_failure_rejection_keeps_earlier_born_green_pending(self):
        self.a2([sys.executable, '-c', "print('other'); raise SystemExit(1)"])
        self.reject(receipt=2)
        self.reject()  # newest born green: #3
        self.assertIn('sem Red pendente', self.reclassify(expected=2))
        self.assertIn('Red tipado sem comprovação', self.write(kind='change', material=(
            '--material', 'yes', '--environment', 'no'), expected=2))
        self.reject(receipt=1)
        self.reclassify()
        receipts = {x['receipt']: x for x in self.report()['commands']['receipts']}
        self.assertTrue(all(receipts[n]['rejected'] for n in (1, 2, 3)))

    def test_a3_reclassify_requires_target_evidence_with_seven_modes(self):
        self.journal.unlink()
        self.call('init', '--observe-writes', '--review-verdicts', '--red-evidence', '--criterion-evidence',
                  '--reference-evidence', '--attempt-evidence', '--tool-evidence', '--target-evidence',
                  '--integrations', 'core-only', '--profile', 'light', '--criterion', 'CA1:new', '--ref', 'plan')
        header = json.loads(self.journal.read_text())  # journal opened when target evidence was optional
        for key in ('target_evidence', 'copy_sequence_evidence', 'integrations', 'profile'):
            header.pop(key)
        self.journal.write_text(json.dumps(header) + '\n')
        self.mark('tdd')
        self.write()
        self.red('born green')
        self.reject()
        self.assertIn('--target-evidence', self.reclassify(expected=2))
        history = self.journal.read_bytes()
        forged = {'type': 'event', 'event': {'kind': 'reclassify', 'id': 'CA1', 'ref': 'x',
                                             'authorization': AUTH}}
        self.journal.write_bytes(history + (json.dumps(forged) + '\n').encode())
        self.assertIn('--target-evidence', self.call('check', '--historical', expected=2))

    def test_a4_infra_failure_not_dismissed_by_attempt_with_other_ref(self):
        self.write()
        self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional',
                  '--expect-failure', 'expected marker', '--', '/nonexistent-127', expected=2)
        self.red('B')
        self.assertIn('falha de infraestrutura', self.reject(receipt=1, expected=2))
        self.reject()
        self.assertIn('sem Red pendente', self.reclassify(expected=2))
        self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional',
                  '--expect-failure', 'expected marker', '--changed-reason', 'binário corrigido',
                  '--', sys.executable, '-c', "print('expected marker'); raise SystemExit(1)", expected=1)

    def test_m1_rejection_order_does_not_matter(self):
        self.write()
        self.red('A')
        self.red('B')
        self.reject()  # default order: B (#2) first
        self.reject()  # then A (#1)
        self.reclassify()
        self.regression()

    # Audit R3-B1: --receipt is its own event; a legacy red-reject keeps its original meaning

    def rows(self):
        return [json.loads(line) for line in self.journal.read_text().splitlines()]

    def append(self, event):
        with self.journal.open('a') as f:
            f.write(json.dumps({'type': 'event', 'event': event}, ensure_ascii=False) + '\n')

    def test_r3_b1_receipt_recorded_as_own_event(self):
        self.write()
        self.red('A')
        self.reject(receipt=1)
        self.assertEqual(self.rows()[-1]['event'],
                         {'kind': 'red-reject-receipt', 'ref': 'motivo real', 'ids': ['CA1'], 'receipt': 1})
        self.assertIn('--receipt reservado', self.call('event', data={
            'kind': 'red-reject', 'ids': ['CA1'], 'ref': 'x', 'receipt': 1}, expected=2))

    def test_r3_b1_legacy_red_reject_receipt_field_ignored_on_replay(self):
        self.write()
        self.red('A')  # #1
        self.red('B')  # #2
        self.append({'kind': 'red-reject', 'ids': ['CA1'], 'ref': 'legado', 'receipt': 1})
        receipts = {x['receipt']: x for x in self.report()['commands']['receipts']}
        self.assertTrue(receipts[2].get('rejected'))  # legacy: newest born green
        self.assertFalse(receipts[1].get('rejected'))

    def test_r3_b1_receipt_event_requires_valid_receipt_without_fallback(self):
        self.write()
        self.red('A')
        for bad in ({}, {'receipt': 9}, {'receipt': '1'}):
            event = dict({'kind': 'red-reject-receipt', 'ids': ['CA1'], 'ref': 'x'}, **bad)
            self.assertIn('--receipt exige', self.call('event', data=event, expected=2))
        history = self.journal.read_bytes()
        for bad in ({}, {'receipt': 9}):
            self.journal.write_bytes(history)
            self.append(dict({'kind': 'red-reject-receipt', 'ids': ['CA1'], 'ref': 'x'}, **bad))
            self.assertIn('--receipt exige', self.call('check', expected=2))

    # Audit R3-B2: an infrastructure failure is resolved only by a valid Red of the same key

    def red_retry(self, script, expected, reason='nova execução'):
        return self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional',
                         '--expect-failure', 'expected marker', '--changed-reason', reason,
                         '--', sys.executable, '-c', script, expected=expected)

    def infra(self):
        self.write()
        self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional',
                  '--expect-failure', 'expected marker', '--', '/nonexistent-127', expected=2)  # #1

    def blocked(self, *receipts):
        for receipt in receipts:
            self.assertIn('infraestrutura', self.reject(receipt=receipt, expected=2))
        self.assertIn('infraestrutura', self.reject(expected=2))
        self.assertIn('sem Red pendente', self.reclassify(expected=2))
        self.assertIn('Red tipado sem comprovação', self.write(kind='change', material=(
            '--material', 'yes', '--environment', 'no'), expected=2))
        self.red_retry("print('expected marker'); raise SystemExit(1)", 1, 'binário corrigido')

    def test_r3_b2_born_green_repeat_keeps_infra_pending(self):
        self.infra()
        self.red_retry('pass', 2)  # #2 born green, same key
        self.blocked(2)

    def test_r3_b2_invalid_then_born_green_repeat_keeps_infra_pending(self):
        self.infra()
        self.red_retry("print('other'); raise SystemExit(1)", 2)  # #2 invalid
        self.red_retry('pass', 2, 'outra')  # #3 born green
        self.blocked(3)

    # Audit R4: one source of truth for pending Red attempts; reserved fields before early returns

    def test_r4_b1_resumed_legacy_rejection_keeps_infra_pending_at_gates(self):
        self.infra()
        self.red_retry('pass', 2)  # #2 born green, same key
        self.append({'kind': 'red-reject', 'ids': ['CA1'], 'ref': 'legado'})  # as earlier checkers wrote it
        self.assertTrue(self.report('--resume')['failed_steps'])
        self.other_done()
        self.write()
        self.red('B', script="print('expected marker'); raise SystemExit(1)", expected=1)  # other key
        self.assertIn('Red tipado sem comprovação', self.write('app.php', kind='change', material=(
            '--material', 'yes', '--environment', 'no'), expected=2))
        # Same key resolves it; the legacy rejection dropped the retry link, so no --changed-reason.
        self.red('A', script="print('expected marker'); raise SystemExit(1)", expected=1)
        self.change()
        self.call('green', '--ref', 'green', '--ca', 'CA1', '--', sys.executable, '-c', 'pass')
        self.review()
        self.finish()
        self.call('check', '--historical')  # appends only add constraints, so the closed journal replays

    def test_r4_b2_default_rejection_refused_with_infra_pending(self):
        self.write()
        self.red('A', script="print('expected marker'); raise SystemExit(1)", expected=1)  # #1 valid
        self.call('red', '--ref', 'A', '--ca', 'CA1', '--failure-kind', 'functional', '--expect-failure',
                  'expected marker', '--', '/nonexistent-127', expected=2)  # #2 infra, nothing born green
        self.assertIn('infraestrutura', self.reject(expected=2))

    # Audit R5-B1: verify on a resumed legacy journal with infrastructure still pending

    def test_r5_b1_verify_blocked_with_legacy_infra_pending(self):
        # History written by the v0.7.20 checker shipped in migration/ (no git history needed: shallow CI checkouts).
        current = self.script.read_bytes()
        self.script.write_bytes(LEGACY_0720.read_bytes())
        self.journal.unlink()
        self.call('init', '--observe-writes', '--review-verdicts', '--criterion', 'CA1:new', '--ref', 'plan')
        self.mark('tdd')
        self.write()
        a = ('red', '--ref', 'A', '--ca', 'CA1', '--')
        self.call(*a, '/nonexistent-127', expected=127)  # A/127
        self.call(*a, sys.executable, '-c', 'pass', expected=2)  # A/0
        self.call('red-reject', '--ref', 'legado', '--ca', 'CA1')
        self.call('red', '--ref', 'B', '--ca', 'CA1', '--', sys.executable, '-c', 'raise SystemExit(1)', expected=1)
        self.change()
        self.call('green', '--ref', 'green', '--ca', 'CA1', '--', sys.executable, '-c', 'pass')
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.script.write_bytes(current)  # resumed by the current checker, without tool evidence
        self.assertTrue(self.report('--resume')['failed_steps'])
        history = self.journal.read_bytes()
        marker = self.state / 'ran'
        script = f"open({str(marker)!r}, 'w').close()"
        self.assertIn('anterior à verificação', self.call('verify', '--ref', 'suite', '--', sys.executable, '-c',
                                                          script, expected=2))
        self.assertFalse(marker.exists())  # refused before execution
        self.assertEqual(self.journal.read_bytes(), history)
        # An untyped receipt cannot be associated with verify either.
        self.call('run', '--', sys.executable, '-c', 'pass')
        self.assertIn('anterior à verificação', self.call('event', data={'kind': 'verify', 'ref': 'suite'},
                                                          expected=2))
        self.call('discard', 'teste')
        # Resolution: a new cycle with a valid Red of the same key; verify then proceeds and retries stay possible.
        self.write()
        self.call(*a, sys.executable, '-c', 'raise SystemExit(1)', expected=1)
        self.change()
        self.call('green', '--ref', 'green 2', '--ca', 'CA1', '--', sys.executable, '-c', 'pass')
        self.review()
        self.mark('read', '--name', 'verificacao')
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'raise SystemExit(1)', expected=1)
        self.call('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass')

    def test_r4_m1_reserved_fields_checked_on_review_start(self):
        self.mark('read', '--name', 'revisao')
        reserved_fields_refused(self, 'review-start')




class PlainJournal(unittest.TestCase):
    """Without target fingerprints, stability cannot be proven: reclassify is refused."""
    setUp = fixture.ToolEvidence.setUp
    call = fixture.ToolEvidence.call
    mark = fixture.ToolEvidence.mark
    init = fixture.ToolEvidence.init

    def test_reclassify_requires_target_evidence(self):
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--criterion', 'CA1:new', '--ref', 'plan')
        self.call('event', data={'kind': 'tdd', 'ref': 'x'})
        self.call('event', data={'kind': 'test-write', 'ids': ['CA1'], 'ref': 'x'})
        self.call('red', '--ref', 'r', '--ca', 'CA1', '--', sys.executable, '-c', 'pass', expected=2)
        self.call('event', data={'kind': 'red-reject', 'ids': ['CA1'], 'ref': 'x'})
        self.assertIn('--target-evidence', self.call('reclassify', '--ref', 'x', '--ca', 'CA1',
                                                      '--authorization', AUTH, expected=2))

    def test_r4_m1_reserved_fields_checked_on_read(self):
        self.journal.unlink()
        open_earlier(self.root, self.journal, '--criterion', 'CA1:new', '--ref', 'plan')  # untyped read allowed here
        reserved_fields_refused(self, 'read', name='revisao')


def reserved_fields_refused(test, kind, **extra):
    for field in ('born_green', 'unproven', 'receipt'):
        event = dict({'kind': kind, 'ref': 'x', field: ['CA1'] if field == 'born_green' else 1}, **extra)
        test.assertIn(field.replace('receipt', '--receipt'), test.call('event', data=event, expected=2))

class LegacyReceiptField(unittest.TestCase):
    # Audit M2: earlier checkers stored unknown event fields verbatim; replay must keep ignoring them.
    # The row is written as those checkers did (no git history needed: shallow CI checkouts).
    def test_manual_event_with_receipt_field_replays(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root, journal = Path(temp.name) / 'p', Path(temp.name) / 'j.jsonl'
        subprocess.run(['git', 'init', '-q', str(root)], check=True)
        (root / 'a.txt').write_text('x')

        def run(action, *args, data=None, expected=0):
            regularize_earlier(root, journal, action, args)
            p = subprocess.run([sys.executable, str(fixture.fixture.SCRIPT), action, str(journal), *args], cwd=root,
                               text=True, capture_output=True, input=json.dumps(data) if data is not None else None)
            self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
            return p.stdout

        open_earlier(root, journal, '--criterion', 'CA1:manual', '--ref', 'plan')
        self.assertIn('--receipt reservado ao red-reject',
                      run('event', data={'kind': 'manual', 'id': 'CA1', 'ref': 'prova', 'receipt': 1}, expected=2))
        run('event', data={'kind': 'manual', 'id': 'CA1', 'ref': 'prova'})
        for step in (('read', '--name', 'revisao', '--ref', 'r'), ('review-start', '--ref', 'r'),
                     ('review-pass', '--standards', 'a', '--spec', 'b', '--ref', 'r'),
                     ('read', '--name', 'verificacao', '--ref', 'r'),
                     ('verify', '--ref', 'suite', '--', sys.executable, '-c', 'pass'),
                     ('handoff', '--ref', 'r'), ('close', 'ATENDIDO', 'checked')):
            run(*step)
        clean = run('check', '--historical')
        rows = [json.loads(line) for line in journal.read_text().splitlines()]
        manual = next(r for r in rows if r.get('event', {}).get('kind') == 'manual')
        manual['event']['receipt'] = 1
        journal.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
        self.assertEqual(run('check', '--historical'), clean)


if __name__ == '__main__':
    unittest.main()
