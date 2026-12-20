"""Offline installer integration with a Git fixture; no upstream code executed."""
import unittest
from test_distribution import ROOT, SKILLS
import test_distribution as baseline

PIN = dict(line.split('=', 1) for line in (ROOT/'DEPENDENCIES').read_text().splitlines())['UNTANGLE_DEFAULT_REF']
FIXTURE = '---\nname: untangle-codebase\ndisable-model-invocation: true\n---\nFixture only.\n'

class UntangleInstallation(unittest.TestCase):
    run_cmd = baseline.Distribution.run_cmd
    installed = baseline.Distribution.installed
    doctor = baseline.Distribution.doctor

    def setUp(self):
        baseline.Distribution.setUp(self)
        self.log = self.root/'git-calls'
        self.env.update(UNTANGLE_PIN=PIN, UNTANGLE_LOG=str(self.log), UNTANGLE_FIXTURE=FIXTURE)
        git = self.bin/'git'
        git.write_text('''#!/bin/bash
set -eu
if [[ "$1" == clone ]]; then
  printf '%s\\n' "$*" >> "$UNTANGLE_LOG"
  [[ "$*" == *https://github.com/caldoai/skills.git* ]] || exit 98
  [[ "${UNTANGLE_FAIL:-0}" == 0 ]] || exit 1
  dest="${@: -1}"
  mkdir -p "$dest/skills/untangle-codebase"
  printf '%s' "$UNTANGLE_FIXTURE" > "$dest/skills/untangle-codebase/SKILL.md"
elif [[ "$1" == -C && "$3" == checkout ]]; then
  printf '%s\\n' "$*" >> "$UNTANGLE_LOG"
  [[ "${@: -1}" == "$UNTANGLE_PIN" ]]
elif [[ "$1" == -C && "$3" == rev-parse && "$4" == HEAD ]]; then
  printf '%s\\n' "${UNTANGLE_ACTUAL:-$UNTANGLE_PIN}"
elif [[ "$1" == --version ]]; then
  echo 'git version 2.50.0'
else
  exit 1
fi
''')
        git.chmod(0o755)

    def install(self, agent='claude-code', *extra, expected=0, global_scope=False):
        scope = ('--global',) if global_scope else ('--project', str(self.project))
        return self.run_cmd('bash', str(ROOT/'install.sh'), '--agent', agent, *scope,
                            '--no-matt', '--no-egm', '--no-ponytail', *extra, expected=expected)

    def test_project_both_agents_and_idempotence(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                out = self.install(agent)
                dest = self.installed(agent)
                self.assertIn('Instalado: untangle-codebase', out)
                self.assertEqual((dest/'untangle-codebase/SKILL.md').read_text(), FIXTURE)
                self.assertEqual((dest.parent/'modular-sdd-untangle-ref').read_text().strip(), PIN)
                self.assertIn('invocação manual exigida', out)
                self.assertIn('Já instalado: untangle-codebase', self.install(agent))
                self.assertEqual(len(list(dest.glob('sdd-*/SKILL.md'))), 11)

    def test_global_both_agents(self):
        for agent, base in [('claude-code', self.home/'.claude'), ('opencode', self.home/'.config/opencode')]:
            with self.subTest(agent=agent):
                self.install(agent, global_scope=True)
                self.assertEqual((base/'skills/untangle-codebase/SKILL.md').read_text(), FIXTURE)
                self.assertEqual((base/'modular-sdd-untangle-ref').read_text().strip(), PIN)

    def test_dry_run_and_opt_out_no_network(self):
        self.assertIn(PIN, self.install('claude-code', '--dry-run'))
        self.assertFalse(self.installed().exists())
        self.assertFalse(self.log.exists())
        self.install('claude-code', '--core-only')
        self.install('opencode', '--no-untangle')
        self.assertFalse(self.log.exists())
        self.assertFalse((self.installed()/'untangle-codebase').exists())
        self.assertFalse((self.installed('opencode')/'untangle-codebase').exists())

    def test_conflicts_and_symlinks_preserved(self):
        dest = self.installed()/'untangle-codebase'
        dest.mkdir(parents=True)
        (dest/'SKILL.md').write_text(FIXTURE+'LOCAL\n')
        self.assertIn('Conflito preservado', self.install(expected=2))
        self.assertEqual((dest/'SKILL.md').read_text(), FIXTURE+'LOCAL\n')
        self.assertFalse((dest.parent.parent/'modular-sdd-untangle-ref').exists())
        other = self.installed('opencode')/'untangle-codebase'
        other.parent.mkdir(parents=True)
        other.symlink_to(dest, target_is_directory=True)
        self.install('opencode', expected=2)
        self.assertTrue(other.is_symlink())
        self.assertEqual((dest/'SKILL.md').read_text(), FIXTURE+'LOCAL\n')

    def test_download_failure_and_wrong_sha_preserve_core(self):
        self.env['UNTANGLE_FAIL'] = '1'
        self.assertIn('núcleo preservado', self.install(expected=2))
        self.assertEqual(len(list(self.installed().glob('sdd-*/SKILL.md'))), 11)
        self.assertFalse((self.installed()/'untangle-codebase').exists())
        self.env['UNTANGLE_FAIL'] = '0'
        self.env['UNTANGLE_ACTUAL'] = '0'*40
        self.assertIn('verificação de SHA falhou', self.install(expected=2))
        self.assertFalse((self.installed()/'untangle-codebase').exists())
