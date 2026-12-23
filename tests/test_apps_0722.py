"""Structural checks for apps/ governance; evidence is file layout only, not agent loading."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_distribution as baseline
from test_distribution import SKILLS

SCRIPT = Path(__file__).resolve().parents[1] / "skills/sdd-doctor/scripts/check-apps.py"


def root_md(mode, *apps):
    lines = "\n".join(f"- `{a}` — app" for a in apps)
    return f"# Projeto\n\n## Aplicações\n\nModo: {mode}\n\n{lines}\n"


class Apps(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def w(self, rel, text="x\n"):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def run_check(self):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.root)], capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_greenfield_single_app_ok(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)

    def test_greenfield_multi_stack_with_claude_pointers(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/backend", "apps/frontend", "apps/agents"))
        for a in ("backend", "frontend", "agents"):
            self.w(f"apps/{a}/AGENTS.md")
            self.w(f"apps/{a}/CLAUDE.md", "@AGENTS.md\n")
        self.assertEqual(self.run_check()[0], 0)

    def test_missing_global_agents_is_error(self):
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("[ERROR]", out)

    def test_greenfield_app_without_agents_is_error(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        (self.root / "apps/api").mkdir(parents=True)
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("apps/api", out)

    def test_greenfield_app_outside_apps_is_error(self):
        self.w("AGENTS.md", root_md("Greenfield", "backend"))
        self.w("backend/AGENTS.md")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("fora de apps/", out)

    def test_brownfield_without_apps_dir_ok(self):
        self.w("AGENTS.md", root_md("Brownfield", "services/billing"))
        self.w("services/billing/AGENTS.md", "custom\n")
        self.assertEqual(self.run_check()[0], 0)

    def test_brownfield_app_without_agents_is_warning_only(self):
        self.w("AGENTS.md", root_md("Brownfield", "legacy"))
        (self.root / "legacy").mkdir()
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)

    def test_broken_reference_is_error(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        self.w("apps/api/CLAUDE.md", "@AGENTS.md\n@missing.md\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("missing.md", out)

    def test_undeclared_app_agents_is_warning(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        self.w("apps/web/AGENTS.md")
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("apps/web", out)

    def test_no_declaration_is_info_not_failure(self):
        self.w("AGENTS.md", "# Projeto existente\n")
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("[INFO]", out)

    def test_does_not_modify_and_is_idempotent(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        before = sorted((p, p.read_bytes()) for p in self.root.rglob("*") if p.is_file())
        a, b = self.run_check(), self.run_check()
        self.assertEqual(a, b)
        self.assertEqual(before, sorted((p, p.read_bytes()) for p in self.root.rglob("*") if p.is_file()))


class Packaging(unittest.TestCase):
    """Clean install, upgrade and doctor integration, reusing the distribution helpers."""
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed
    copy_old = baseline.Distribution.copy_old

    def test_clean_install_ships_apps_contract_and_checker(self):
        self.install()
        self.assertTrue((self.installed() / "sdd-setup/references/apps.md").is_file())
        self.assertTrue((self.installed() / "sdd-doctor/scripts/check-apps.py").is_file())

    def test_upgrade_keeps_project_agents_and_adds_contract(self):
        self.copy_old("v0.7.20")
        (self.project / "apps/api").mkdir(parents=True)
        (self.project / "apps/api/AGENTS.md").write_text("custom\n")
        agents = (self.project / "AGENTS.md").read_bytes()
        self.install()
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), agents)
        self.assertEqual((self.project / "apps/api/AGENTS.md").read_text(), "custom\n")
        self.assertTrue((self.installed() / "sdd-setup/references/apps.md").is_file())

    def test_doctor_reports_greenfield_app_outside_apps(self):
        (self.project / "AGENTS.md").write_text("## Modular SDD\nPerfil: Strict\n\n" + root_md("Greenfield", "backend").split("\n", 2)[2])
        out = self.run_cmd("bash", str(SKILLS / "sdd-doctor/scripts/doctor.sh"), "--agent", "claude-code",
                           "--project", str(self.project), "--core-only", expected=1)
        self.assertIn("fora de apps/", out)

    def test_doctor_no_apps_error_without_declaration(self):
        self.install()
        out = self.run_cmd("bash", str(SKILLS / "sdd-doctor/scripts/doctor.sh"), "--agent", "claude-code",
                           "--project", str(self.project), "--core-only", expected=0)
        self.assertIn("verificação de apps/ não aplicável", out)
        self.assertNotIn("[ERROR]", out)


if __name__ == "__main__":
    unittest.main()
