"""v0.7.14 regression checks. Runtime policy checks are static, not LLM tests."""
from pathlib import Path
import re
import shutil
import unittest
import test_distribution as baseline
from test_distribution import ROOT, SKILLS


def missing_references(skill):
    pattern = re.compile(r'(?:references|templates|scripts)/[A-Za-z0-9._/-]+\.(?:md|sh|py)\b')
    return [(str(doc.relative_to(skill)), ref)
            for doc in sorted(skill.rglob('*.md'))
            for ref in sorted(set(pattern.findall(doc.read_text())))
            if not (skill / ref).is_file()]

class Consolidation(unittest.TestCase):
    def test_internal_references(self):
        for skill in sorted(SKILLS.iterdir()):
            with self.subTest(skill=skill.name):
                self.assertEqual(missing_references(skill), [])

    def test_reference_check_detects_missing_target(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp)
            (skill/'SKILL.md').write_text('Leia `references/inexistente.md`.')
            self.assertEqual(missing_references(skill), [('SKILL.md','references/inexistente.md')])

    def test_commit_authorization_record_contract(self):
        for relative in ('sdd-workflow/SKILL.md', 'sdd-tasks/SKILL.md', 'sdd-tasks/templates/tasks.md', 'sdd-implement/SKILL.md', 'sdd-setup/SKILL.md'):
            with self.subTest(file=relative):
                text = (SKILLS/relative).read_text()
                for word in ('feature', 'data', 'escopo', 'evidência', 'revogação', 'G4'):
                    self.assertIn(word, text)
                if relative != 'sdd-tasks/templates/tasks.md':
                    self.assertIn('tasks.md', text)
        self.assertIn('AGENTS.md apenas habilita a política', (SKILLS/'sdd-workflow/SKILL.md').read_text())

    def test_egm_native_and_project_limits_contract(self):
        text = (SKILLS/'sdd-workflow/references/revisao.md').read_text()
        line = next(line for line in text.splitlines() if line.startswith('- Limites de revisão:'))
        for phrase in ('limite nativo de re-auditoria', 'execuções de revisão por gate', 'padrão 2', 'única revisão independente focalizada', 'não dispense requisito obrigatório'):
            self.assertIn(phrase, line)

class ConsolidationIntegration(unittest.TestCase):
    # Reuse the original fixture methods without inheriting its test methods.
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    doctor = baseline.Distribution.doctor
    installed = baseline.Distribution.installed
    copy_old = baseline.Distribution.copy_old
    plugin = baseline.Distribution.plugin

    def test_legacy_module_version_and_unknown(self):
        self.copy_old('v0.7.11')
        out = self.doctor('claude-code','--core-only',expected=1)
        self.assertIn('sdd-hld: versão 0.7.2 diverge',out)
        self.assertIn('sdd-workflow: versão 0.7.10 diverge',out)
        self.assertIn('sdd-setup: versão UNKNOWN diverge',out)

    def test_legacy_claude_0713_headers(self):
        self.copy_old('v0.7.13-claude')
        out = self.doctor('claude-code','--core-only',expected=1)
        self.assertIn('sdd-doctor: versão 0.7.13 diverge',out)
        self.assertIn('sdd-setup: versão 0.7.13 diverge',out)

    def test_equivalent_plugin_command_and_local_choice(self):
        self.install(); self.plugin('mattpocock-skills@market','tdd',version='1')
        source = self.home/'.claude/plugins/cache/mattpocock-skills_market/1/skills/tdd'
        shutil.copytree(source, self.installed()/'tdd')
        out = self.doctor('claude-code','--core-only')
        self.assertIn('comando do plugin: /mattpocock-skills:tdd',out)
        self.assertIn('origem local: /tdd',out)
        self.assertIn('Respeite a origem configurada no projeto',out)
        (self.installed()/'tdd'/'other.md').write_text('different supporting file')
        out = self.doctor('claude-code','--core-only',expected=2)
        self.assertIn('cópia local e plugin mattpocock-skills@market diferentes',out)
        self.assertNotIn('comando do plugin: /mattpocock-skills:tdd',out)

    def _migrate(self, variant, agent):
        self.copy_old(variant,agent); self.install(agent)
        target = self.installed(agent)
        for source in SKILLS.rglob('*'):
            if source.is_file():
                self.assertEqual(source.read_bytes(),(target/source.relative_to(SKILLS)).read_bytes())
        backups=target.parent/'modular-sdd-backups'
        archived=list(backups.glob('v0.7.13-*.*/*/SKILL.md'))
        self.assertEqual(len(archived),11)
        for archived_skill in archived:
            snapshot=ROOT/'migration'/variant/archived_skill.parent.name
            for p in snapshot.rglob('*'):
                if p.is_file():
                    self.assertEqual(p.read_bytes(), (archived_skill.parent/p.relative_to(snapshot)).read_bytes())
        self.install(agent)
        self.assertEqual(len(list(backups.glob('v0.7.13-*.*/*/SKILL.md'))),11)

    def test_migrate_0713_claude(self):
        self._migrate('v0.7.13-claude','claude-code')

    def test_migrate_0713_codex(self):
        self._migrate('v0.7.13-codex','opencode')

    def test_modified_0713_preserved(self):
        self.copy_old('v0.7.13-codex')
        p = self.installed()/'sdd-spec/SKILL.md'
        p.write_text(p.read_text()+'\nLOCAL\n')
        self.install(expected=2)
        self.assertTrue(p.read_text().endswith('LOCAL\n'))

if __name__=='__main__':
    unittest.main()
