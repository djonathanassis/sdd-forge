"""Offline installation fixtures; no hooks, external code or agent invoked."""
import unittest
from test_distribution import ROOT
import test_untangle_install as untangle
UNTANGLE_PIN, UNTANGLE_FIXTURE = untangle.PIN, untangle.FIXTURE

PONYTAIL_PIN = 'c01848810e995f356b91dfcf5d1d24fa8c5dda67'
PONYTAIL_FIXTURE = '---\nname: ponytail\nlicense: MIT\n---\nFixture only.\n'


class PonytailInstallation(unittest.TestCase):
    run_cmd = untangle.UntangleInstallation.run_cmd
    installed = untangle.UntangleInstallation.installed
    doctor = untangle.UntangleInstallation.doctor

    def setUp(self):
        untangle.UntangleInstallation.setUp(self)
        self.env.update(PONYTAIL_PIN=PONYTAIL_PIN, PONYTAIL_FIXTURE=PONYTAIL_FIXTURE)
        git = self.bin/'git'
        git.write_text("""#!/bin/bash
set -eu
if [[ "$1" == clone ]]; then
  printf '%s\n' "$*" >> "$UNTANGLE_LOG"
  dest="${@: -1}"
  case "$*" in
    *https://github.com/DietrichGebert/ponytail.git*)
      [[ "${PONYTAIL_FAIL:-0}" == 0 ]] || exit 1
      name=ponytail; fixture="$PONYTAIL_FIXTURE";;
    *https://github.com/caldoai/skills.git*)
      name=untangle-codebase; fixture="$UNTANGLE_FIXTURE";;
    *) exit 98;;
  esac
  mkdir -p "$dest/skills/$name" "$dest/hooks"
  printf '%s' "$fixture" > "$dest/skills/$name/SKILL.md"
  printf 'never copy or run hooks' > "$dest/hooks/hooks.json"
elif [[ "$1" == -C && "$3" == checkout ]]; then
  if [[ -d "$2/skills/ponytail" ]]; then
    [[ "${@: -1}" == "$PONYTAIL_PIN" ]]
  else
    [[ "${@: -1}" == "$UNTANGLE_PIN" ]]
  fi
elif [[ "$1" == -C && "$3" == rev-parse && "$4" == HEAD ]]; then
  if [[ -d "$2/skills/ponytail" ]]; then
    printf '%s\n' "${PONYTAIL_ACTUAL:-$PONYTAIL_PIN}"
  else
    printf '%s\n' "$UNTANGLE_PIN"
  fi
elif [[ "$1" == --version ]]; then
  echo 'git version 2.50.0'
else
  exit 1
fi
""")
        git.chmod(0o755)

    def install(self, agent='claude-code', *extra, expected=0, global_scope=False):
        scope = ('--global',) if global_scope else ('--project', str(self.project))
        return self.run_cmd('bash', str(ROOT/'install.sh'), '--agent', agent, *scope,
                            '--no-matt', '--no-egm', *extra, expected=expected)

    def test_default_project_both_agents(self):
        for agent in ('claude-code', 'opencode'):
            with self.subTest(agent=agent):
                out = self.install(agent)
                base = self.installed(agent).parent
                self.assertIn('Instalado: ponytail', out)
                self.assertIn('Instalado: untangle-codebase', out)
                self.assertIn('invocação manual exigida', out)
                self.assertEqual((base/'skills/ponytail/SKILL.md').read_text(), PONYTAIL_FIXTURE)
                self.assertEqual((base/'skills/untangle-codebase/SKILL.md').read_text(), UNTANGLE_FIXTURE)
                self.assertEqual((base/'modular-sdd-ponytail-ref').read_text().strip(), PONYTAIL_PIN)
                self.assertEqual(['sdd-guard.py'] if agent == 'claude-code' else [], [p.name for p in base.glob('hooks/*')])
                self.assertFalse((base/'settings.json').exists())
                self.assertFalse((self.project/'opencode.json').exists())
                self.assertIn('Já instalado: ponytail', self.install(agent))

    def test_default_global_both_agents(self):
        for agent, base in [('claude-code', self.home/'.claude'), ('opencode', self.home/'.config/opencode')]:
            self.install(agent, global_scope=True)
            self.assertEqual((base/'skills/ponytail/SKILL.md').read_text(), PONYTAIL_FIXTURE)
            self.assertFalse((base/'hooks').exists())

    def test_core_only_and_dry_run_never_clone(self):
        self.assertIn(PONYTAIL_PIN, self.install('claude-code', '--dry-run'))
        self.assertFalse(self.log.exists())
        self.assertFalse(self.installed().exists())
        self.install('claude-code', '--core-only')
        self.assertFalse(self.log.exists())
        self.assertFalse((self.installed()/'ponytail').exists())
        self.assertFalse((self.installed()/'untangle-codebase').exists())

    def test_skip_installation_does_not_overwrite_existing(self):
        dest = self.installed()/'ponytail'
        dest.mkdir(parents=True)
        (dest/'SKILL.md').write_text(PONYTAIL_FIXTURE+'LOCAL')
        self.install('claude-code', '--no-ponytail', '--no-untangle')
        self.assertFalse(self.log.exists())
        self.assertEqual((dest/'SKILL.md').read_text(), PONYTAIL_FIXTURE+'LOCAL')

    def test_wrong_sha_and_local_conflict_preserve_core(self):
        self.env['PONYTAIL_ACTUAL'] = '0'*40
        out = self.install('claude-code', expected=2)
        self.assertIn('verificação de SHA falhou', out)
        dest = self.installed()
        self.assertFalse((dest/'ponytail').exists())
        self.assertEqual(len(list(dest.glob('sdd-*/SKILL.md'))), 11)
        self.env.pop('PONYTAIL_ACTUAL')
        (dest/'ponytail').mkdir()
        (dest/'ponytail/SKILL.md').write_text(PONYTAIL_FIXTURE+'LOCAL')
        self.assertIn('Conflito preservado', self.install(expected=2))
        self.assertEqual((dest/'ponytail/SKILL.md').read_text(), PONYTAIL_FIXTURE+'LOCAL')
        self.assertFalse((dest.parent/'modular-sdd-ponytail-ref').exists())

    def test_untangle_without_manual_only_metadata_is_refused(self):
        self.env['UNTANGLE_FIXTURE'] = UNTANGLE_FIXTURE.replace('disable-model-invocation: true\n','')
        self.install('claude-code', expected=2)
        self.assertFalse((self.installed()/'untangle-codebase').exists())

    def test_doctor_does_not_assert_runtime_from_installed_file(self):
        self.install()
        out = self.doctor('claude-code', '--no-matt', '--no-egm')
        self.assertIn(PONYTAIL_PIN, out)
        self.assertIn('Ponytail: invocação real', out)
        self.assertIn('UNKNOWN', out)

    def test_ponytail_download_failure_preserves_untangle_and_core(self):
        self.env['PONYTAIL_FAIL'] = '1'
        self.assertIn('núcleo preservado', self.install(expected=2))
        dest = self.installed()
        self.assertFalse((dest/'ponytail').exists())
        self.assertTrue((dest/'untangle-codebase/SKILL.md').is_file())
        self.assertEqual(len(list(dest.glob('sdd-*/SKILL.md'))), 11)

    def test_ponytail_symlink_is_preserved(self):
        target = self.root/'external'
        target.mkdir()
        (target/'SKILL.md').write_text(PONYTAIL_FIXTURE)
        dest = self.installed()
        dest.mkdir(parents=True)
        (dest/'ponytail').symlink_to(target, target_is_directory=True)
        self.assertIn('Conflito preservado', self.install(expected=2))
        self.assertTrue((dest/'ponytail').is_symlink())
        self.assertFalse((dest.parent/'modular-sdd-ponytail-ref').exists())

    def test_full_doctor_missing_ponytail_vs_core_only(self):
        self.install('claude-code', '--core-only')
        strict = self.doctor('claude-code', '--no-matt', '--no-egm', '--no-untangle', expected=2)
        self.assertIn('[WARN] ponytail não encontrado', strict)
        core = self.doctor('claude-code', '--core-only')
        self.assertIn('[INFO] ponytail não encontrado', core)
