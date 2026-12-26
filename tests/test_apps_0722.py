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

    def wire_claude(self, *dirs):
        for d in ("", *dirs):
            self.w(f"{d}/CLAUDE.md".lstrip("/"), "@AGENTS.md\n")

    def test_claude_shims_present_no_warning(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        self.wire_claude("apps/api")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("[WARN]", out)

    def test_app_without_claude_shim_is_warning(self):
        # Claude Code 2.1.356 só carrega o AGENTS.md da app via CLAUDE.md local (VALIDATION.md, MEL-114).
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        self.wire_claude()
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("[WARN] apps/api: CLAUDE.md sem linha @AGENTS.md", out)

    def test_root_without_claude_shim_is_warning(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.w("apps/api/AGENTS.md")
        self.wire_claude("apps/api")
        (self.root / "CLAUDE.md").unlink()
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("[WARN] raiz: CLAUDE.md sem linha @AGENTS.md", out)

    def test_claude_without_agents_import_is_warning(self):
        self.w("AGENTS.md", root_md("Brownfield", "legacy"))
        self.w("legacy/AGENTS.md")
        self.wire_claude()
        self.w("legacy/CLAUDE.md", "# regras próprias\n")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("[WARN] legacy: CLAUDE.md sem linha @AGENTS.md", out)

    def test_claude_shim_variants_accepted(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api", "apps/web"))
        self.wire_claude()
        self.w("apps/api/AGENTS.md")
        self.w("apps/api/CLAUDE.md", "@./AGENTS.md\n")
        self.w("apps/web/AGENTS.md")
        (self.root / "apps/web/CLAUDE.md").symlink_to("AGENTS.md")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("[WARN]", out)

    def test_unreadable_claude_is_explicit_warning(self):
        self.w("AGENTS.md", root_md("Greenfield", "apps/api"))
        self.wire_claude()
        self.w("apps/api/AGENTS.md")
        (self.root / "apps/api/CLAUDE.md").write_bytes(b"\xff\xfe@AGENTS.md\n")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("[WARN] apps/api: CLAUDE.md ilegível", out)
        self.assertNotIn("sem linha", out)

    def test_contract_requires_claude_shim_per_app(self):
        text = (SCRIPT.parents[2] / "sdd-setup/references/apps.md").read_text()
        self.assertNotIn("Não crie `CLAUDE.md` por aplicação", text)
        self.assertIn("`apps/<nome>/CLAUDE.md` com `@AGENTS.md`", text)
        setup = (SCRIPT.parents[2] / "sdd-setup/SKILL.md").read_text()
        self.assertNotIn("`@AGENTS.md` se necessário", setup)
        self.assertIn("no Claude Code, o ponteiro `@AGENTS.md` é obrigatório (raiz e cada aplicação, `references/apps.md`)", setup)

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

    def test_doctor_claude_shim_warning_only_for_claude_code(self):
        self.install()
        agents = self.project / "AGENTS.md"
        agents.write_text(agents.read_text() + "\n" + root_md("Greenfield", "apps/api").split("\n", 2)[2])
        (self.project / "apps/api").mkdir(parents=True)
        (self.project / "apps/api/AGENTS.md").write_text("x\n")
        doctor = ("bash", str(SKILLS / "sdd-doctor/scripts/doctor.sh"), "--project", str(self.project), "--core-only")
        out = self.run_cmd(*doctor, "--agent", "opencode", expected=0)
        self.assertIn("CLAUDE.md sem linha @AGENTS.md", out)
        out = self.run_cmd(*doctor, "--agent", "claude-code", expected=2)
        self.assertIn("CLAUDE.md sem linha @AGENTS.md", out)


if __name__ == "__main__":
    unittest.main()
