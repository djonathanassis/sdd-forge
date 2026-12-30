"""v0.7.23 I5 (MEL-102): read-only inventory for contextual recommendations. Files only; agent behaviour needs a real session."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_distribution import SKILLS

SCRIPT = SKILLS / "sdd-doctor/scripts/inventory.py"
SECRET = "sk-SEGREDO-123"
HAS_TOML = sys.version_info >= (3, 11)


class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project"
        self.root.mkdir()

    def w(self, name, content=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content))

    def declare(self, *apps):
        self.w("AGENTS.md", "# P\n\n## Aplicações\n\nModo: Brownfield\n\n" + "".join(f"- `{a}` — x\n" for a in apps))

    def run_s(self, code=0):
        p = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.root)], text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        self.assertEqual(p.stderr, "")
        return p.stdout

    def monorepo(self):
        self.declare("apps/api", "apps/web", "apps/ml", "apps/cli")
        self.w("apps/api/composer.json", {"require": {"laravel/framework": "^13"}, "require-dev": {"laravel/pint": "^1", "phpstan/phpstan": "^2"},
                                          "scripts": {"lint": "pint --test"}})
        self.w("apps/api/phpstan.neon")
        self.w("apps/web/package.json", {"dependencies": {"next": "^16"}, "devDependencies": {"eslint": "^9", "vitest": "^3"},
                                         "scripts": {"test": "vitest"}})
        self.w("apps/web/eslint.config.mjs")
        self.w("apps/ml/pyproject.toml", '[project]\ndependencies = ["fastapi>=0.115"]\n[dependency-groups]\ndev = ["ruff", "pytest>=8"]\n[tool.mypy]\n')
        self.w("apps/cli/go.mod", "module x/cli\n")
        self.w(".github/workflows/ci.yml")

    def test_each_app_keeps_its_own_tools(self):
        self.monorepo()
        lines = self.run_s().splitlines()
        for line in ("apps/api: dependências (composer.json): laravel/framework",
                     "apps/api: desenvolvimento (composer.json): laravel/pint, phpstan/phpstan",
                     "apps/api: comandos (composer.json): lint",
                     "apps/api: arquivos: composer.json, phpstan.neon",
                     "apps/web: desenvolvimento (package.json): eslint, vitest",
                     "apps/web: arquivos: eslint.config.mjs, package.json",
                     "[INFO] apps/cli: go.mod não interpretado; leia manualmente",
                     "projeto: CI: ci.yml"):
            self.assertIn(line, lines)

    @unittest.skipUnless(HAS_TOML, "tomllib requires Python 3.11+")
    def test_pyproject_tools(self):
        self.monorepo()
        self.w("apps/old/pyproject.toml", '[tool.poetry.dependencies]\npython = "^3.12"\ndjango = "^5"\n[tool.poetry.group.dev.dependencies]\nblack = "*"\n')
        out = self.run_s()
        self.assertIn("apps/ml: dependências (pyproject.toml): fastapi\n", out)
        self.assertIn("apps/ml: desenvolvimento (pyproject.toml): pytest, ruff\n", out)
        self.assertIn("apps/ml: ferramentas em [tool] (pyproject.toml): mypy\n", out)
        self.assertIn("apps/old: dependências (pyproject.toml): django, python\n", out)
        self.assertIn("apps/old: desenvolvimento (pyproject.toml): black\n", out)

    def test_undeclared_apps_are_pointed_out(self):
        self.declare("apps/web")
        self.w("apps/web/package.json", {})
        self.w("services/pay/pom.xml")
        self.w("apps/web/node_modules/x/package.json", {})
        self.w("vendor/y/composer.json", {})
        out = self.run_s()
        self.assertIn("[INFO] services/pay: manifest fora de '## Aplicações'", out)
        self.assertNotIn("node_modules", out)
        self.assertNotIn("vendor", out)
        self.assertNotIn("[INFO] apps/web: manifest fora", out)
        (self.root / "AGENTS.md").unlink()  # not declared yet: every manifest folder is still read
        self.assertIn("apps/web: arquivos: package.json", self.run_s())

    def configured(self):
        self.declare("apps/web")
        self.w("apps/web/package.json", {"dependencies": {"x": f"git+https://u:{SECRET}@h/x.git"}, "scripts": {"deploy": f"TOKEN={SECRET} run"}})
        self.w(".mcp.json", {"mcpServers": {"context7": {"url": f"https://h/{SECRET}", "headers": {"K": SECRET}}, f"https://{SECRET}": {}}})
        self.w(".claude/settings.json", {"env": {"K": SECRET}, "enabledPlugins": {"egm@egm": True, "off@x": False}, "hooks": {
            "PostToolUse": [{"matcher": "Edit|Write", "hooks": [{"type": "command", "command": f"curl {SECRET}"}]}],
            "Stop": [{"hooks": []}]}})
        self.w(".claude/agents/security-reviewer.md", SECRET)
        self.w(".claude/skills/pest/SKILL.md")
        self.w(".claude/skills/empty/notes.md")
        self.w("apps/web/.claude/skills/next/SKILL.md")
        self.w("opencode.json", {"mcp": {"playwright": {"command": [SECRET]}, "servers": {"docs": {"url": SECRET}}}, "agent": {"helper": {"prompt": SECRET}},
                                 "plugin": ["fmt", f"https://h/{SECRET}"]})
        self.w(".opencode/agents/qa.md")
        self.w(".opencode/plugins/guard.js")

    def test_resources_of_both_agents(self):
        self.configured()
        lines = self.run_s().splitlines()
        for line in ("projeto: Claude Code: skills (.claude/skills): pest", "projeto: Claude Code: agentes (.claude/agents): security-reviewer",
                     "projeto: Claude Code: hooks (.claude/settings.json): PostToolUse[Edit|Write], Stop",
                     "projeto: Claude Code: plugins (.claude/settings.json): egm@egm",
                     "projeto: Claude Code: MCPs (.mcp.json): <nome omitido>, context7",
                     "apps/web: Claude Code: skills (.claude/skills): next",
                     "projeto: OpenCode: MCPs (opencode.json): docs, playwright", "projeto: OpenCode: agentes (opencode.json): helper",
                     "projeto: OpenCode: plugins (opencode.json): <nome omitido>, fmt",
                     "projeto: OpenCode: agentes (.opencode/agents): qa", "projeto: OpenCode: plugins (.opencode/plugins): guard"):
            self.assertIn(line, lines)
        self.assertIn("não prova uso", lines[-1])

    def test_no_secret_even_from_invalid_files(self):
        self.configured()
        self.assertNotIn(SECRET, self.run_s())
        for name in (".mcp.json", ".claude/settings.json", "opencode.json", "apps/web/package.json"):
            self.w(name, '{"a": "%s", ' % SECRET)
        os.mkfifo(self.root / "opencode.jsonc")
        self.w("apps/web/pyproject.toml", f'[project]\ndependencies = ["=={SECRET}"]\n')
        out = self.run_s()
        self.assertNotIn(SECRET, out)
        self.assertIn("[WARN] .mcp.json: ilegível ou inválido", out)
        self.assertIn("[WARN] opencode.jsonc: ilegível ou inválido", out)
        for name, data in ((".mcp.json", [SECRET]), (".claude/settings.json", {"hooks": [SECRET], "enabledPlugins": SECRET}),
                           ("opencode.json", {"mcp": SECRET, "agent": [SECRET], "plugin": {"a": SECRET}}), ("apps/web/package.json", {"scripts": SECRET})):
            self.w(name, data)
        self.assertNotIn(SECRET, self.run_s())

    def test_link_to_outside_is_not_read(self):
        self.declare("apps/web", "../fora")
        (self.root.parent / "fora").mkdir()
        (self.root.parent / "fora/package.json").write_text('{"dependencies": {"externo": "1"}}')
        (self.root / "apps/web").mkdir(parents=True)
        (self.root / "apps/web/package.json").symlink_to(self.root.parent / "fora/package.json")
        out = self.run_s()
        self.assertNotIn("externo", out)
        self.assertIn("fora da raiz do projeto", out)

    def test_read_only_and_repeatable(self):
        self.monorepo()
        self.configured()
        snapshot = lambda: {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(self.root.rglob("*")) if p.is_file()}
        before = snapshot()
        self.assertEqual(self.run_s(), self.run_s())
        self.assertEqual(before, snapshot())
        self.assertNotRegex(SCRIPT.read_text(), r"\b(urllib|socket|subprocess|write_text|open\()")

    def test_empty_project_and_bad_path(self):
        self.assertIn("nenhum manifest", self.run_s())
        self.root = self.root / "missing"
        self.assertIn("[ERROR]", self.run_s(1))


class RecommendationPolicy(unittest.TestCase):
    """Text contract only: does not prove that an agent follows it."""
    def test_rule_has_its_controls(self):
        text = (SKILLS / "sdd-setup/references/recomendacoes.md").read_text()
        for terms in ("inventory.py", r"sinal concreto", r"\*\*Essencial:\*\*.*não pode ser cumprid", r"\*\*Opcional:\*\*.*três por aplicação",
                      r"Nada a recomendar.*resultado válido", r"`tdd`.*`code-review`.*Ponytail.*Guard.*MCP", r"(?i)hook.*host.*journal",
                      r"aprovação item por item", r"silêncio não é aprovação", r"recusad.*não.*pergunt", r"core-only", r"configurad.*não prova"):
            with self.subTest(terms=terms):
                self.assertRegex(text, terms)
        self.assertLess(len(text.encode()), 5000)
        self.assertIn("references/recomendacoes.md", (SKILLS / "sdd-setup/SKILL.md").read_text())
        self.assertIn("scripts/inventory.py", (SKILLS / "sdd-doctor/SKILL.md").read_text())


if __name__ == "__main__":
    unittest.main()
