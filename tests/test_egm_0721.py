"""EGM 0.2.0 reference, delegated installation, doctor and G2 contract. Offline; the CLI is stubbed."""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
import test_distribution as baseline
from test_distribution import ROOT, SKILLS

DEPS = dict(line.split('=', 1) for line in (ROOT/'DEPENDENCIES').read_text().splitlines())
VERSION = DEPS['EGM_DEFAULT_VERSION']
OTHER = 'f' * 40
REPO = 'google/elephant-goldfish-model'
PIN = DEPS['EGM_DEFAULT_REF']
NORMATIVE = ROOT/'tests/egm_normative_0721.txt'

# Raw commit object of the official tag v0.2.0. Independent of DEPENDENCIES: its SHA-1 is the
# commit id and its first line is the tree id, so neither reference can be replaced unnoticed.
OFFICIAL_COMMIT = base64.b64decode("""
dHJlZSA0MjUzMzMxNGZhZmM1Y2FjNmJiNjExYzFjNmRiMWEyZTQ3MDZmZGQ5CnBhcmVudCA1ZmQyN2ZhNjk4YThhY2M2OGI2YjI4YmZlOTBlYz
dhZTkxNzBhZGZiCmF1dGhvciBPbGl2ZXIgTmV3dGggPDU5MTI4OTQrbjN3dGhAdXNlcnMubm9yZXBseS5naXRodWIuY29tPiAxNzk2MzQ1ODYx
IC0wODAwCmNvbW1pdHRlciBHaXRIdWIgPG5vcmVwbHlAZ2l0aHViLmNvbT4gMTc5NjM0NTg2MSArMDAwMApncGdzaWcgLS0tLS1CRUdJTiBQR1
AgU0lHTkFUVVJFLS0tLS0KIAogd3NGY0JBQUJDQUFRQlFKckVoQUZDUkMxYVE3dXU1VWhsQUFBMExNUUFDVjlxaGxuREFjeHV4RC9aa0hzY3FC
aQogcWJvbkVUQ0ZLMWpUaGxCWGxTWnVZcDNBbXJJc2ZGbFAzbFpRZzV6Wkg3bEN4VHljNklzRTk3KytHYlVaam82TgogU2tYdU9GQnFzRGtyaV
hvMVZHZjlYT0lEclpiRFoyakJPZkZYZG41c3Z0bnVIQlpqQ3pMa2xmM2FVWjlGTlJZRQogcEpIVXF6eG9nK014UmtjUWU5dnprVjFuejR6NzJw
YTgwb2dtS2VzRklXRGcvOW5KZlNZRTNnTHVmYzk3S3FGMAogekg1WHZ4VjkrVkNRbytSRWJBVkp6WXlTM0daWHROdDA4Y2lKUEpleDhXMkpHOF
liaEcrMzhOdjBYRE9GVGxOWAogUkdaNUNnaTZrRTZnMFBjc0E4VHBBZWxMd3piYTJ0NVFZQUxHYStSRUJINXBRYklzQVdaT0tJUnZiYmxEOU9N
ZgogUE9aRHRWc3d2WGVmeDNYcEZ1QjZUZGdFYk1FNVNiYWUzVkNjMjl4QjdVR21pSXJqM1VrV2VjSVFDeUJnTkFyMwogSGJMcHpDcU5UQk1FbU
V2TCtSR3BZdm1kQmlqaUFyRmtnL2IyYmdNV2FKQ093WHJDcSt3WDZjL3dGczFVYzlraAogaUNzbGNXa3FQWlQvNm5Xd3Nqd3paUml2QStDN3RH
YjB1dS9DYlp4Q3dyRjBWTnNGSHJKSDNrV3lPUjM5VUJKNAogT2tkVmlyMGIrSmJYZlpDeGE3bnFUdkNGTXlxRWpRUHBkYnEweENNd2tYTG1CNl
ZaU0dmeW5QeFlVUWlHNndIUwogckxpMCtUN2RxMEhPeDZGSE9oQWlBNGY0VERicGcxbEpLZFRERmFUZjJ0Vk4yajJXVjhjQXVVZmtLRVF2MHJs
RQogT2ZlSldlYVlwWTRGdXNhTExVMHAKID1aNkxwCiAtLS0tLUVORCBQR1AgU0lHTkFUVVJFLS0tLS0KIAoKQWRkIENoYXRHUFQgd2ViIHN1cH
BvcnQgKDIgb2YgMikgKCM0NjQp
""")

SECRET = 'ghp_S3cr3tT0kenThatMustNeverBeShown000000'

# Only answers --version; any other call is recorded, because the installer must never make one.
CLAUDE = '''#!/bin/sh
[ "$1" = --version ] && { echo "${STUB_VERSION:-2.1.349 (Claude Code)}"; exit 0; }
echo "$@" >> "$STUB_LOG"; exit 99
'''


def normative():
    """Every sentence of the 11 skills about G2 or about the EGM results that feed it."""
    found = []
    for doc in sorted(SKILLS.rglob('*.md')):
        for line in doc.read_text().splitlines():
            found += [f'{doc.relative_to(SKILLS)}: {s.strip()}' for s in re.split(r'(?<=\.) (?=[A-Z`])', line)
                      if re.search(r'\bG2\b|egm-lite|not run|trade-off', s, re.I)]
    return found


class Package(unittest.TestCase):
    run_cmd = baseline.Distribution.run_cmd
    plugin = baseline.Distribution.plugin

    def setUp(self):
        baseline.Distribution.setUp(self)
        self.log, self.config = self.root/'claude-calls', self.home/'.claude'
        (self.bin/'claude').write_text(CLAUDE)
        self.env['STUB_LOG'] = str(self.log)

    def install(self, *extra, agent='claude-code', scope=('--global',), expected=2, root=ROOT):
        return self.run_cmd('bash', str(root/'install.sh'), '--agent', agent, *scope, '--no-matt', '--no-untangle', '--no-ponytail',
                            *extra, expected=expected)

    def opencode(self, version, *extra, expected):
        (self.bin/'opencode').write_text(f'#!/bin/sh\necho {version}\n')
        return self.install(*extra, agent='opencode', scope=('--project', str(self.project)), expected=expected)

    def doctor(self):
        return self.run_cmd('bash', str(SKILLS/'sdd-doctor/scripts/doctor.sh'), '--agent', 'claude-code', '--global',
                            '--no-matt', '--no-untangle', '--no-ponytail', expected=2)

    def edit(self, name, change):
        path = self.config/name
        data = json.loads(path.read_text()); change(data); path.write_text(json.dumps(data))

    def reference(self):
        """Plugin registered by the user at the reference commit."""
        self.plugin('egm@egm', 'egm-review', version=VERSION)
        self.edit('plugins/installed_plugins.json', lambda d: d['plugins']['egm@egm'][0].update(gitCommitSha=PIN))

    def user_state(self):
        return {str(p.relative_to(self.config)): p.read_bytes() for p in self.config.rglob('*')
                if p.is_file() and p.relative_to(self.config).parts[0] != 'skills'}

    def test_approved_reference_is_the_official_commit(self):
        commit = hashlib.sha1(b'commit %d\0' % len(OFFICIAL_COMMIT) + OFFICIAL_COMMIT).hexdigest()
        self.assertEqual(commit, '95a088f4348798a1e0053d026d27d9b4b81ec613')
        for path in (ROOT/'DEPENDENCIES', SKILLS/'sdd-doctor/DEPENDENCIES'):
            self.assertEqual([line for line in path.read_text().splitlines() if line.startswith('EGM_')],
                             ['EGM_DEFAULT_VERSION=0.2.0', f'EGM_DEFAULT_REF={commit}',
                              'EGM_VALIDATED_VERSION=0.2.0'])  # Claude Code only; evidence in VALIDATION.md, v0.7.23 I3
        self.assertIn(f'claude plugin marketplace add {REPO}@{commit}\n', (ROOT/'README.md').read_text())

    def test_claude_installation_is_delegated_and_nothing_is_changed(self):
        """Whatever the user has, valid or not: the core is installed, commands are shown, plugins are not touched."""
        commands = f'  claude plugin marketplace add {REPO}@{PIN}\n  claude plugin install egm@egm\n'
        def none(): pass
        def disabled(): self.plugin('egm@egm', 'egm-review', state=False)
        def invalid():
            for name in ('settings.json', 'plugins/installed_plugins.json', 'plugins/known_marketplaces.json'):
                (self.config/name).write_text('{"x": NaN')
        for prepare in (none, disabled, self.reference, invalid):
            for scope in (('--global',), ('--project', str(self.project))):
                with self.subTest(prepare.__name__, scope=scope[0]):
                    shutil.rmtree(self.config, ignore_errors=True); (self.config/'plugins').mkdir(parents=True)
                    prepare(); before = self.user_state()
                    out = self.install('--no-doctor', scope=scope)
                    self.assertIn(commands, out)
                    self.assertEqual('--scope project' in out, scope[0] == '--project')
                    for flag in ('--core-only', '--no-egm'):
                        out = self.install(flag, '--no-doctor', scope=scope, expected=0)
                        self.assertNotIn('claude plugin', out)
                    base = self.config if scope[0] == '--global' else self.project/'.claude'
                    self.assertEqual(len(list((base/'skills').glob('sdd-*/SKILL.md'))), 11)
                    self.assertEqual(self.user_state(), before)
                    self.assertFalse(self.log.exists())

    def test_dry_run_shows_the_reference(self):
        self.assertIn(f'referência v{VERSION} ({PIN})', self.install('--dry-run', expected=0))
        self.assertFalse(self.config.exists() or self.log.exists())

    def test_invalid_reference_rejected_before_writing(self):
        package = self.root/'package'
        shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns('.git', 'migration', 'tests', '__pycache__', '.claude', '.opencode'))
        (package/'migration').symlink_to(ROOT/'migration')
        text = (package/'DEPENDENCIES').read_text()
        for bad in (PIN[:12], 'main', ''):
            with self.subTest(bad=bad):
                (package/'DEPENDENCIES').write_text(text.replace(PIN, bad))
                self.assertIn('Referência EGM inválida', self.install(root=package, expected=1))
                self.assertFalse((self.config/'skills').exists())

    def test_doctor_compares_the_user_installation_with_the_reference(self):
        self.install('--core-only', '--no-doctor', expected=0)
        self.reference()
        self.assertIn('commit registrado igual à referência', self.doctor())
        self.edit('plugins/installed_plugins.json', lambda d: d['plugins']['egm@egm'][0].update(gitCommitSha=OTHER))
        for enabled, level, state in ((True, 'WARN', 'enabled-config'), (False, 'INFO', 'disabled-config')):
            self.edit('settings.json', lambda d: d['enabledPlugins'].update({'egm@egm': enabled}))
            self.assertIn(f'[{level}] egm@egm v{VERSION} (user, {state}, commit {OTHER}) difere da referência', self.doctor())

    def test_doctor_does_not_confirm_what_the_cli_ignores(self):
        self.install('--core-only', '--no-doctor', expected=0)
        manifest = self.config/'plugins/installed_plugins.json'
        for change in ({'version': 3}, {'x': float('nan')}, {'x': float('inf')}):
            with self.subTest(change=change):
                self.reference()
                self.edit('plugins/installed_plugins.json', lambda d: d.update(change))
                self.assertNotIn('commit registrado igual', self.doctor())
                manifest.unlink()
        self.reference()
        self.edit('settings.json', lambda d: d.update(x=float('nan')))
        self.assertIn('unknown-config', self.doctor())

    def test_doctor_never_shows_credentials(self):
        self.install('--core-only', '--no-doctor', expected=0)
        for label, change in (
            ('version', lambda d: d['plugins']['egm@egm'][0].update(version=SECRET)),
            ('commit', lambda d: d['plugins']['egm@egm'][0].update(gitCommitSha=SECRET)),
            ('scope', lambda d: d['plugins']['egm@egm'][0].update(scope=SECRET)),
            ('key', lambda d: d['plugins'].update({f'egm@{SECRET}': d['plugins']['egm@egm']})),
            ('format', lambda d: d['plugins'].update({f'egm@{SECRET}': 1})),
            ('version NaN', lambda d: d.update({SECRET: float('nan')})),
        ):
            with self.subTest(label):
                self.reference(); self.edit('plugins/installed_plugins.json', change)
                self.edit('settings.json', lambda d: d.update(env={'TOKEN': SECRET}))
                p = subprocess.run(['bash', str(SKILLS/'sdd-doctor/scripts/doctor.sh'), '--agent', 'claude-code', '--global'],
                                   env=self.env, capture_output=True, text=True)
                self.assertIn('--- EGM ---', p.stdout); self.assertNotIn(SECRET, p.stdout + p.stderr)
                (self.config/'plugins/installed_plugins.json').unlink()

    def test_doctor_minimum_claude_version(self):
        self.install('--core-only', '--no-doctor', expected=0); self.reference()
        for version, old in (('2.1.270', True), ('2.0.999', True), ('2.1.271', False), ('3.0.0', False)):
            with self.subTest(version=version):
                self.env['STUB_VERSION'] = version
                self.assertEqual('anterior a 2.1.271' in self.doctor(), old)

    def test_doctor_does_not_block_on_special_files(self):
        self.install('--core-only', '--no-doctor', expected=0)
        os.mkfifo(self.config/'settings.json')
        p = subprocess.run(['bash', str(SKILLS/'sdd-doctor/scripts/doctor.sh'), '--agent', 'claude-code', '--global'],
                           env=self.env, capture_output=True, text=True, timeout=60)
        self.assertIn('settings.json; estado UNKNOWN', p.stdout)

    def test_opencode_stays_explicit_and_v1_only(self):
        self.assertIn('EGM não instalado', self.opencode('2.4.4', '--no-doctor', expected=2))
        self.assertIn(PIN, self.opencode('1.18.29', '--experimental-egm', expected=1))
        self.assertIn('requer OpenCode 1.18.29',
                      self.opencode('2.4.4', '--experimental-egm', '--egm-ref', PIN, expected=1))

    def test_opencode_doctor_compares_candidates(self):
        base = self.home/'.local/share/modular-sdd/egm-opencode'
        for name in (PIN, OTHER):
            (base/name).mkdir(parents=True)
            (base/name/'installation.json').write_text(json.dumps({'version': VERSION}))
        out = self.opencode('1.18.29', expected=2)
        self.assertIn(f'{PIN}: diretório igual à referência', out)
        self.assertIn(f'{OTHER}: difere da referência', out)


class NormativeText(unittest.TestCase):
    """Documentary contract only: proves what the skills say, not what an agent does."""
    maxDiff = None

    def test_reviewed_sentences_are_the_only_ones(self):
        """Any added, removed or changed sentence on these subjects, in any skill, needs a review.

        After reviewing it: python3 tests/test_egm_0721.py --update-normative
        """
        self.assertEqual(normative(), NORMATIVE.read_text().splitlines())

    def test_required_rules(self):
        reviewed = '\n'.join(normative())
        for rule in ('Revisor `not run` (Failed Reviewers) é cobertura pendente, nunca ausência de achados, e mantém G2 pendente.',
                     'Para encerrar essa pendência, repita o revisor em contexto novo no mesmo alvo, dentro dos limites deste '
                     'contrato, ou registre revisão humana explícita do mesmo escopo.',
                     'Achados que o EGM registre como `accepted trade-offs` ao atingir seu limite continuam sem disposição no G2 e não o encerram.',
                     'Todo Major ou Blocker precisa de disposição registrada antes de fechar G2; não deixe Major/Blocker em aberto.',
                     '`egm-lite` não substitui egm-review no G2 nem sdd-implement.',
                     '- O fim do EGM ou a opção “begin implementation planning” não decide G2.',
                     'Se a revisão exigida não ocorreu, G2 fica pendente.'):
            with self.subTest(rule[:50]):
                self.assertIn(rule, reviewed if rule[:4] != 'Para' else (SKILLS/'sdd-workflow/references/revisao.md').read_text())

    def test_native_parameters(self):
        review = (SKILLS/'sdd-workflow/references/revisao.md').read_text()
        for phrase in ('EGM 0.2.0', 'Step: feature_spec', 'GoldfishContext', 'EGM artifact directory'):
            self.assertIn(phrase, review)
        self.assertNotIn('0.1.1', review + (SKILLS/'sdd-workflow/SKILL.md').read_text())
        self.assertIn('A etapa 9 não faz parte do G2', review)
        self.assertIn('`plan.md`', review)
        self.assertIn('o padrão do G2 é o despacho direto de `egm-design`, `egm-comprehension` e `egm-zoom-out`, isolados', review)

    def test_strict_spec_asks_for_the_rejected_alternative(self):
        """EGM blocks a spec without alternatives; the template must ask for them."""
        self.assertIn('no Strict, uma ou duas linhas com a alternativa rejeitada e o motivo', (SKILLS/'sdd-spec/templates/spec.md').read_text())

    def test_reference_details(self):
        self.assertIn('omitClaudeMd', (SKILLS/'sdd-doctor/references/compatibility.md').read_text())


if __name__ == '__main__':
    if sys.argv[1:] == ['--update-normative']:
        NORMATIVE.write_text('\n'.join(normative()) + '\n')
    else:
        unittest.main()
