"""StockFlow-derived regressions; CLI stubs and static contracts, not real-agent proof."""
import unittest
import test_distribution as baseline

class DoctorCompatibility(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    doctor = baseline.Distribution.doctor
    installed = baseline.Distribution.installed

    def test_opencode_compatible_claude_install(self):
        self.install('claude-code')
        out = self.doctor('opencode', '--core-only')
        self.assertIn('candidato de compatibilidade presente', out)
        self.assertIn('carregamento UNKNOWN', out)
        self.assertIn('Arquivos auxiliares do doctor presentes no candidato', out)
        self.assertIn('0 erro(s)', out)
        self.assertFalse(self.installed('opencode').exists())

    def test_install_check_requires_selected_destination(self):
        self.install('claude-code')
        out = self.doctor('opencode', '--core-only', '--install-check', expected=1)
        self.assertIn('ausente ou vazio no destino esperado', out)
        self.assertFalse(self.installed('opencode').exists())

    def test_ancestor_divergence_is_reported(self):
        self.install('claude-code')
        local = self.installed('claude-code') / 'code-review'
        ancestor = self.root / '.agents/skills/code-review'
        for path, body in ((local, 'local'), (ancestor, 'ancestor')):
            path.mkdir(parents=True)
            (path / 'SKILL.md').write_text('---\nname: code-review\n---\n' + body)
        out = self.doctor('opencode', '--core-only', expected=2)
        self.assertIn(str(ancestor / 'SKILL.md'), out)
        self.assertIn('code-review: 2 cópias candidatas com conteúdo divergente', out)
        self.assertRegex(out, r'sha256: [a-f0-9]{64}')
        self.assertTrue((local / 'SKILL.md').read_text().endswith('local'))
        self.assertTrue((ancestor / 'SKILL.md').read_text().endswith('ancestor'))

    def test_compatible_missing_core_is_error(self):
        self.install('claude-code')
        (self.installed('claude-code') / 'sdd-spec/SKILL.md').unlink()
        out = self.doctor('opencode', '--core-only', expected=1)
        self.assertIn('sdd-spec ausente ou vazio no destino esperado', out)

    def test_compatible_missing_auxiliary_is_error(self):
        self.install('claude-code')
        (self.installed('claude-code') / 'sdd-doctor/scripts/claude_plugins.py').unlink()
        out = self.doctor('opencode', '--core-only', expected=1)
        self.assertIn('Arquivos auxiliares do doctor ausentes', out)

class WorkflowRouting(unittest.TestCase):
    def test_shared_architecture_before_g1(self):
        body = (baseline.SKILLS / 'sdd-workflow/SKILL.md').read_text()
        line = next(s for s in body.splitlines() if s.startswith('- HLD/LLD:'))
        self.assertIn('encaminhe automaticamente em G0/G1', line)
        self.assertIn('antes de concluir G1', line)
        self.assertIn('justifique a dispensa', line)
        self.assertIn('aprovações aplicáveis', line)
        self.assertNotIn('somente a pedido explícito', line)
        gate = next(s for s in body.splitlines() if s.startswith('| G1 |'))
        self.assertIn('decisões compartilhadas necessárias', gate)

    def test_task_owner_invocation_and_fallback(self):
        body = (baseline.SKILLS / 'sdd-workflow/SKILL.md').read_text()
        line = next(s for s in body.splitlines() if s.startswith('- Tarefas/plano:'))
        for phrase in ('invoque efetivamente sdd-tasks', 'sdd-plan-task antes',
                       'leitura isolada não comprova invocação', 'autorização explícita'):
            self.assertIn(phrase, line)

if __name__ == '__main__':
    unittest.main()
