"""MEL-130: the guard comes with a new project installation, and its absence is said instead of assumed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_distribution import ROOT, SKILLS
from test_guard_0722 import Guarded
from test_inventory_baseline_0721 import refusals_ack

STATUS = SKILLS / "sdd-implement/scripts/guard_status.py"
SETTINGS = {"claude-code": ".claude", "opencode": ".opencode"}


class Status(Guarded, unittest.TestCase):
    def install(self, agent="claude-code"):
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/guard.py"), "install", agent, str(self.root)],
                       check=True, capture_output=True)

    def status(self, agent="claude-code", **env):
        p = subprocess.run([sys.executable, "-I", "-B", str(STATUS), str(self.root / SETTINGS.get(agent, agent))],
                           text=True, capture_output=True, env=dict(os.environ, **env))
        self.assertEqual((0, ""), (p.returncode, p.stderr))
        return p.stdout

    def test_each_state_is_named_for_each_agent(self):
        for agent, script in (("claude-code", ".claude/hooks/sdd-guard.py"), ("opencode", ".opencode/plugins/sdd-guard.js")):
            with self.subTest(agent=agent):
                self.assertIn("ausente", self.status(agent))
                self.install(agent)
                self.assertIn("[OK] Guard ativo", self.status(agent))
                self.assertIn("desligado", self.status(agent, SDD_GUARD="off"))
                self.put(script, "alterado")
                self.assertIn("incorreto", self.status(agent))
                (self.root / script).unlink()
                self.assertIn("incorreto" if agent == "claude-code" else "ausente", self.status(agent))
        self.assertIn("sem adaptador", self.status(".codex"))

    def test_claude_settings_that_switch_the_hook_off(self):
        self.install()
        local = self.root / ".claude/settings.local.json"
        good = json.loads(local.read_text())
        user = Path(os.environ["CLAUDE_CONFIG_DIR"]) / "settings.json"
        user.parent.mkdir(exist_ok=True)
        user.write_text('{"disableAllHooks": true, "env": {"X": "segredo"}}')
        self.assertIn("desligado", self.status())
        self.put(".claude/settings.json", '{"disableAllHooks": false}')  # the project wins over the user
        self.assertIn("ativo", self.status())
        local.write_text(json.dumps(dict(good, disableAllHooks=True)))
        self.assertIn("desligado", self.status())
        good["hooks"]["PreToolUse"][0]["matcher"] = "Write"
        for text, state in ((json.dumps(good), "incorreto"), ('{"token": "segredo"', "incorreto"), ("{}", "incorreto"), ("[]", "incorreto"),
                            ("[" * 200000, "incorreto")):
            with self.subTest(text=text):
                local.write_text(text)
                out = self.status()
                self.assertIn(state, out)
                self.assertNotIn("segredo", out)


class Strict(Guarded, unittest.TestCase):
    """The verifier runs from the project's own skills, as an installed agent would call it."""

    def setUp(self):
        super().setUp()
        (self.root / ".git/info/exclude").write_text(".claude/\n")
        shutil.copytree(SKILLS / "sdd-implement", self.root / ".claude/skills/sdd-implement")
        self.script = self.root / ".claude/skills/sdd-implement/scripts/check-execution.py"
        self.guard("install")

    def guard(self, action):
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/guard.py"), action, "claude-code", str(self.root)],
                       check=True, capture_output=True)

    def begin(self, name, profile, *extra, expected=0):
        self.journal = self.state / "xdg/sdd-forge/journals" / name / "journal.jsonl"
        self.journal.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        return self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                         "--profile", profile, "--criterion", "CA1:manual", "--demand", name, "--ref", "plan", *extra, expected=expected)

    def test_strict_without_the_guard_needs_an_answer(self):
        answer = ("--guard-authorization", "pode, sem o guard")
        self.assertNotIn("Guard", self.begin("com", "strict"))
        self.assertIn("retire a opção", self.begin("sobra", "strict", *answer, expected=2))
        self.guard("remove")
        out = self.begin("sem", "strict", expected=2)
        for text in ("ausente", "--with-guard", "--guard-authorization"):
            self.assertIn(text, out)
        self.assertFalse(self.journal.exists())
        self.begin("sem", "strict", *answer)
        for profile in ("light", "standard"):
            self.assertIn("AVISO: guard ausente", self.begin(profile, profile))
            self.assertNotIn("guard", " ".join(json.loads(self.call("report", expected=1))["waivers"]))

    def test_degraded_work_stays_visible_and_needs_a_decision(self):
        self.guard("remove")
        self.begin("a", "strict", "--guard-authorization", "pode, sem o guard")
        self.assertIn("pode, sem o guard", " ".join(json.loads(self.call("report", expected=1))["waivers"]))
        self.review(proven=True)
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        self.mark("waiver-decision", "--waiver", "unlinked", "--answer", "sim")
        self.assertIn("no-guard", self.mark("handoff", expected=2))
        self.mark("waiver-decision", "--waiver", "no-guard", "--answer", "sim, visto")
        self.mark("handoff", *refusals_ack(self.root, self.journal))

    def test_guard_lost_before_the_review_is_said(self):
        self.begin("a", "strict")
        self.assertNotIn("guard", " ".join(json.loads(self.call("report", expected=1))["waivers"]))
        self.guard("remove")
        self.review(proven=True)
        self.assertIn("guard ausente na revisão", " ".join(json.loads(self.call("report", expected=1))["waivers"]))


class Setup(Guarded, unittest.TestCase):
    def test_environment_files_of_the_setup_wait_for_the_journal(self):
        """The guard now comes before sdd-setup, which writes these; opening the journal is the way, not an exception."""
        self.journal.unlink()
        request = lambda name: json.dumps({"root": str(self.root), "cwd": str(self.root), "config": [".claude"],
                                           "operations": [{"op": "write", "path": name, "content": "x"}]})
        guard = lambda name: subprocess.run([sys.executable, "-B", str(SKILLS / "sdd-implement/scripts/check-execution.py"), "guard"],
                                            input=request(name), text=True, capture_output=True).returncode
        files = (".gitignore", ".github/workflows/ci.yml", "docker-compose.yml")
        self.assertEqual([2, 2, 2, 0, 0], [guard(name) for name in (*files, "AGENTS.md", "docs/agents/domain.md")])
        self.open("setup")
        self.assertEqual([0, 0, 0], [guard(name) for name in files])


class Installer(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.project = home / "project"
        self.project.mkdir()
        (home / "bin").mkdir()
        for name in ("claude", "opencode"):
            (home / "bin" / name).write_text("#!/bin/sh\necho 9.9.9\n")
            (home / "bin" / name).chmod(0o755)
        self.env = dict(os.environ, HOME=str(home), CLAUDE_CONFIG_DIR=str(home / ".claude"), XDG_CONFIG_HOME=str(home / ".config"),
                        XDG_DATA_HOME=str(home / ".share"), PATH=str(home / "bin") + os.pathsep + os.environ["PATH"])

    def run_script(self, script, *args, agent="claude-code", expected=0):
        p = subprocess.run(["bash", str(script), "--agent", agent, "--project", str(self.project), "--core-only", *args],
                           text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=self.env)
        self.assertEqual(expected, p.returncode, p.stdout)
        return p.stdout

    def install(self, *args, **kwargs):
        return self.run_script(ROOT / "install.sh", *args, **kwargs)

    def scripts(self):
        return [p.relative_to(self.project).as_posix() for p in self.project.rglob("sdd-guard.*")]

    def test_new_installation_brings_the_guard(self):
        for agent, script in (("claude-code", ".claude/hooks/sdd-guard.py"), ("opencode", ".opencode/plugins/sdd-guard.js")):
            with self.subTest(agent=agent):
                self.assertIn("Guard: seria instalado", self.install("--dry-run", agent=agent))
                self.assertEqual([], self.scripts())
                self.install("--no-doctor", agent=agent)
                self.assertEqual([script], self.scripts())
                (self.project / script).unlink()
        edit = {"cwd": str(self.project), "tool_name": "Edit",  # the edit of the I6-R6 session that nothing refused
                "tool_input": {"file_path": str(self.project / "tests/test_pedido.py"), "old_string": "a", "new_string": "b"}}
        shutil.rmtree(self.project / ".claude")
        self.install("--no-doctor")
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        p = subprocess.run([sys.executable, "-B", str(self.project / ".claude/hooks/sdd-guard.py")], input=json.dumps(edit), text=True,
                           capture_output=True, env=dict(self.env, CLAUDE_PROJECT_DIR=str(self.project), XDG_STATE_HOME=str(self.project)))
        self.assertEqual(2, p.returncode)
        self.assertIn("abra o journal", p.stderr)

    def test_guard_is_left_out_when_refused_or_when_light_is_fixed(self):
        self.install("--no-doctor", "--without-guard")
        self.assertEqual([], self.scripts())
        self.assertIn("--with-guard", self.install("--no-doctor"))  # already installed: said, never added
        self.assertEqual([], self.scripts())
        self.install("--no-doctor", "--with-guard")
        self.assertEqual(1, len(self.scripts()))
        shutil.rmtree(self.project / ".claude")
        for policy, expected in (("Light", 0), ("Strict", 1), ("seleção por risco", 1), ("Light e nunca Strict", 1)):
            with self.subTest(policy=policy):
                (self.project / "AGENTS.md").write_text(f"- Perfil padrão: {policy}.\n")
                self.install("--no-doctor")
                self.assertEqual(expected, len(self.scripts()))
                shutil.rmtree(self.project / ".claude")

    def test_unusable_settings_do_not_stop_the_installation(self):
        settings = self.project / ".claude/settings.local.json"
        settings.parent.mkdir()
        settings.write_text("{quebrado")
        out = self.install("--no-doctor", expected=2)
        self.assertIn("guard recusado", out)
        self.assertIn("repita com --with-guard", out)
        self.assertTrue((self.project / ".claude/skills/sdd-implement/SKILL.md").is_file())
        self.assertEqual("{quebrado", settings.read_text())

    def test_doctor_says_when_the_guard_does_not_act(self):
        doctor = SKILLS / "sdd-doctor/scripts/doctor.sh"
        self.assertIn("Guard ativo", self.install())
        settings = self.project / ".claude/settings.local.json"
        settings.write_text(json.dumps(dict(json.loads(settings.read_text()), disableAllHooks=True)))
        self.assertIn("[WARN] Guard desligado", self.run_script(doctor, expected=2))
        shutil.rmtree(self.project / ".claude")
        out = self.install("--without-guard")
        self.assertIn("[INFO] Guard ausente", out)
        (self.project / "AGENTS.md").write_text("- Perfil padrão: Strict.\n")
        self.assertIn("[WARN] Guard ausente", self.run_script(doctor, expected=2))


if __name__ == "__main__":
    unittest.main()
