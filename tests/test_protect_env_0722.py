"""I6-R3: --protect-env only adds Claude Code's own read rule to the local settings, and gives them back."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RULES = ["Read(.env)", "Read(.env.local)", "Read(.env.*.local)"]


class ProtectEnv(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project"
        self.settings = self.root / ".claude/settings.local.json"
        self.settings.parent.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def run_installer(self, *args, expected=0, scope=None, agent="claude-code"):
        p = subprocess.run(["bash", str(ROOT / "install.sh"), "--agent", agent, *(scope or ("--project", str(self.root))), *args],
                           text=True, capture_output=True)
        self.assertEqual(expected, p.returncode, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def files(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in (self.root / ".claude").rglob("*")
                if p.is_file() and "modular-sdd-backups" not in p.as_posix()}

    def deny(self):
        return json.loads(self.settings.read_text())["permissions"]["deny"]

    def test_install_repeat_and_remove_restore_the_original(self):
        for original in (None, '{"permissions": {"allow": ["Bash(ls:*)"],\n "deny": ["Read(.env)", "Read(x)"]}, "model": "m"}'):
            with self.subTest(original=original):
                if original:
                    self.settings.write_text(original)
                before = self.files()
                self.run_installer("--protect-env")
                once = self.files()
                self.assertEqual([*(["Read(.env)", "Read(x)", *RULES[1:]] if original else RULES)], self.deny())
                self.assertEqual([".claude/settings.local.json"], list(once))  # nothing else is installed
                status = subprocess.run(["git", "-C", str(self.root), "status", "--porcelain", "-uall"], capture_output=True, text=True)
                self.assertNotIn("modular-sdd-backups", status.stdout)
                self.run_installer("--protect-env")
                self.assertEqual(once, self.files())
                self.run_installer("--unprotect-env")
                self.assertEqual(before, self.files())
                self.assertIn("não estava", self.run_installer("--unprotect-env"))
                self.assertEqual(before, self.files())

    def test_installation_stopped_before_the_settings_changed_can_be_repeated_or_undone(self):
        for original in (None, '{"model":  "m"}'):
            for retry in (("--protect-env", "--unprotect-env"), ("--unprotect-env",)):
                with self.subTest(original=original, retry=retry):
                    self.settings.unlink(missing_ok=True)
                    if original:
                        self.settings.write_text(original)
                    before = self.files()
                    self.run_installer("--protect-env")
                    self.settings.unlink()  # the record exists, the settings are still the original
                    if original:
                        self.settings.write_text(original)
                    for flag in retry:
                        self.run_installer(flag)
                    self.assertEqual(before, self.files())
                    self.assertIn("não estava", self.run_installer("--unprotect-env"))

    def test_rules_removed_by_hand_are_not_put_back(self):
        self.run_installer("--protect-env")
        self.settings.write_text('{"model": "x"}')
        self.assertIn("removidas à mão", self.run_installer("--protect-env", expected=2))
        self.assertEqual({"model": "x"}, json.loads(self.settings.read_text()))

    def test_later_settings_and_the_users_own_rule_survive_removal(self):
        self.settings.write_text('{"permissions": {"deny": ["Read(.env)"]}}')
        self.assertIn("continuam ativas", self.run_installer("--unprotect-env"))
        self.run_installer("--protect-env")
        self.settings.write_text(json.dumps(dict(json.loads(self.settings.read_text()), model="x")))
        self.run_installer("--unprotect-env")
        self.assertEqual({"permissions": {"deny": ["Read(.env)"]}, "model": "x"}, json.loads(self.settings.read_text()))

    def test_unsafe_state_is_refused_without_writing(self):
        for text in ("{quebrado", "[]", '{"x": "\\ud83d"}', '{"permissions": []}', '{"permissions": {"deny": "Read(x)"}}'):
            self.settings.write_text(text)
            for flag in ("--protect-env", "--unprotect-env"):
                with self.subTest(text=text, flag=flag):
                    self.assertIn("sem alterar nada", self.run_installer(flag, expected=2))
                    self.assertEqual({".claude/settings.local.json": text.encode()}, self.files())
                    self.assertFalse((self.settings.parent / "modular-sdd-backups").exists())
        self.settings.unlink()
        target = self.root / "alvo.json"
        target.write_text("{}")
        self.settings.symlink_to(target)
        self.run_installer("--protect-env", expected=2)
        self.assertEqual("{}", target.read_text())

    def test_only_a_claude_code_project_and_dry_run_writes_nothing(self):
        for flag in ("--protect-env", "--unprotect-env"):
            self.assertIn("--project", self.run_installer(flag, "--dry-run", scope=("--global",), expected=1))
            self.assertIn("OpenCode", self.run_installer(flag, agent="opencode", expected=1))
            self.assertIn("Nenhuma escrita", self.run_installer(flag, "--dry-run"))
        self.assertEqual({}, self.files())


if __name__ == "__main__":
    unittest.main()
