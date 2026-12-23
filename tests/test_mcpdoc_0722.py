"""MCPDoc config checks and rendering. Offline fixtures; --probe uses a local HTTP server only."""
import http.server
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # importing mcpdoc.py must not leave __pycache__ in skills/

import test_distribution as baseline
from test_distribution import ROOT, SKILLS

SCRIPT = SKILLS / "sdd-doctor/scripts/mcpdoc.py"
SOURCES = "docs/agents/mcpdoc.json"


class MCPDoc(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def w(self, rel, data):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data if isinstance(data, str) else json.dumps(data))

    def run_s(self, *args):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args, str(self.root)], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def sources(self, *items):
        self.w(SOURCES, [{"name": n, "llms_txt": u} for n, u in items])

    def snapshot(self):
        return sorted((p.as_posix(), p.read_bytes()) for p in self.root.rglob("*") if p.is_file())

    # check
    def test_not_configured_is_info(self):
        code, out = self.run_s("check")
        self.assertEqual(code, 0, out)
        self.assertIn("[INFO]", out)
        self.assertNotIn("[ERROR]", out)

    def test_valid_sources_ok(self):
        self.sources(("Next.js", "https://nextjs.org/docs/llms.txt"))
        code, out = self.run_s("check")
        self.assertEqual(code, 0, out)

    def test_invalid_json_is_error(self):
        self.w(SOURCES, "[{")
        self.assertEqual(self.run_s("check")[0], 1)

    def test_http_and_unknown_keys_are_errors(self):
        self.w(SOURCES, [{"name": "A", "llms_txt": "http://a.dev/llms.txt"}, {"name": "B", "llms_txt": "https://b.dev/llms.txt", "x": 1}])
        code, out = self.run_s("check")
        self.assertEqual(code, 1)
        self.assertIn("https", out)
        self.assertIn("x", out)

    def test_duplicate_name_or_url_is_error(self):
        self.sources(("A", "https://a.dev/llms.txt"), ("A", "https://b.dev/llms.txt"), ("C", "https://a.dev/llms.txt"))
        code, out = self.run_s("check")
        self.assertEqual(code, 1)
        self.assertIn("duplicad", out)

    def test_monorepo_sources_per_app_ok(self):
        self.sources(("apps/web: Next.js", "https://nextjs.org/docs/llms.txt"), ("apps/agents: ADK", "https://adk.dev/llms.txt"))
        self.assertEqual(self.run_s("check")[0], 0)

    def test_sources_without_server_entry_is_warning(self):
        self.sources(("A", "https://a.dev/llms.txt"))
        code, out = self.run_s("check")
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)

    def test_server_with_unpinned_version_is_warning(self):
        self.sources(("A", "https://a.dev/llms.txt"))
        self.w(".mcp.json", {"mcpServers": {"sdd-mcpdoc": {"type": "stdio", "command": "sh", "args": ["-c", "uvx mcpdoc"]}}})
        code, out = self.run_s("check")
        self.assertEqual(code, 0)
        self.assertIn("versão", out)

    def test_check_never_writes(self):
        self.sources(("A", "https://a.dev/llms.txt"))
        before = self.snapshot()
        self.run_s("check")
        self.assertEqual(before, self.snapshot())

    # render
    def test_render_claude_new_file(self):
        code, out = self.run_s("render", "--agent", "claude-code")
        self.assertEqual(code, 0, out)
        cfg = json.loads(out)["mcpServers"]["sdd-mcpdoc"]
        joined = " ".join(cfg["args"])
        self.assertIn("mcpdoc==0.0.10", joined)
        self.assertIn(SOURCES, joined)
        self.assertNotIn("${", joined)  # Claude would expand ${...}; sh must see $VAR

    def test_render_preserves_existing_servers_and_keys(self):
        self.w(".mcp.json", {"mcpServers": {"other": {"command": "x"}}, "keep": 1})
        code, out = self.run_s("render", "--agent", "claude-code")
        data = json.loads(out)
        self.assertEqual(data["mcpServers"]["other"], {"command": "x"})
        self.assertEqual(data["keep"], 1)
        self.assertIn("sdd-mcpdoc", data["mcpServers"])

    def test_render_is_idempotent_and_never_writes(self):
        out1 = self.run_s("render", "--agent", "claude-code")[1]
        self.assertEqual(self.snapshot(), [])
        self.w(".mcp.json", out1)
        code, out2 = self.run_s("render", "--agent", "claude-code")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out1), json.loads(out2))

    def test_render_conflicting_name_is_refused(self):
        self.w(".mcp.json", {"mcpServers": {"sdd-mcpdoc": {"command": "custom"}}})
        code, out = self.run_s("render", "--agent", "claude-code")
        self.assertEqual(code, 2)
        self.assertIn("conflito", out.lower())

    def test_render_upgrades_own_entry_from_older_version(self):
        out = self.run_s("render", "--agent", "claude-code")[1]
        old = json.loads(out)
        old["mcpServers"]["sdd-mcpdoc"]["args"][1] = old["mcpServers"]["sdd-mcpdoc"]["args"][1].replace("mcpdoc==", "mcpdoc==0.0.1-old")
        self.w(".mcp.json", old)
        code, out = self.run_s("render", "--agent", "claude-code")
        self.assertEqual(code, 0, out)
        self.assertNotIn("0.0.1-old", out)

    def test_check_inspects_both_agent_files(self):
        self.sources(("A", "https://a.dev/llms.txt"))
        good = json.loads(self.run_s("render", "--agent", "claude-code")[1])
        self.w(".mcp.json", good)
        self.w("opencode.json", {"mcp": {"servers": {"sdd-mcpdoc": {"type": "local", "command": ["sh", "-c", "uvx mcpdoc"]}}}})
        code, out = self.run_s("check")
        self.assertIn("opencode.json", out)
        self.assertIn("versão", out)

    def test_render_invalid_existing_json_is_refused(self):
        self.w(".mcp.json", "{not json")
        self.assertEqual(self.run_s("render", "--agent", "claude-code")[0], 1)

    def test_render_opencode(self):
        self.w("opencode.json", {"$schema": "https://opencode.ai/config.json", "model": "m"})
        code, out = self.run_s("render", "--agent", "opencode")
        data = json.loads(out)
        srv = data["mcp"]["servers"]["sdd-mcpdoc"]
        self.assertEqual(srv["type"], "local")
        self.assertIsInstance(srv["command"], list)
        self.assertEqual(data["model"], "m")

    def test_render_opencode_jsonc_is_refused(self):
        self.w("opencode.jsonc", "{ // c\n}")
        code, out = self.run_s("render", "--agent", "opencode")
        self.assertEqual(code, 1)
        self.assertIn("jsonc", out)

    def test_pinned_version_matches_dependencies(self):
        deps = dict(l.split("=", 1) for l in (ROOT / "DEPENDENCIES").read_text().split() if "=" in l)
        out = self.run_s("render", "--agent", "claude-code")[1]
        self.assertIn("mcpdoc==" + deps["MCPDOC_DEFAULT_VERSION"], out)
        self.assertIn(deps["MCPDOC_IMAGE"], out)

    def test_argument_order_does_not_matter(self):
        self.w(".mcp.json", {"mcpServers": {"other": {"command": "x"}}})
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "render", str(self.root), "--agent", "claude-code"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("other", json.loads(r.stdout)["mcpServers"])
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "check", str(self.root), "--probe"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_project_argument_fails(self):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "render", "--agent", "claude-code"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)

    def test_malformed_values_are_errors_not_crashes(self):
        self.w(SOURCES, [{"name": ["x"], "llms_txt": ["y"]}])
        code, out = self.run_s("check")
        self.assertEqual(code, 1)
        self.assertIn("[ERROR]", out)
        self.assertNotIn("Traceback", out)
        self.w(SOURCES, [{"name": "A", "llms_txt": "https://a.dev/llms.txt"}])
        self.w("opencode.json", {"mcp": []})
        code, out = self.run_s("check")
        self.assertNotIn("Traceback", out)
        code, out = self.run_s("render", "--agent", "opencode")
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", out)

    def test_render_refuses_project_path_with_colon(self):
        d = self.root / "a:b"
        d.mkdir()
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "render", "--agent", "claude-code", str(d)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn(":", r.stdout + r.stderr)

    # probe
    def test_probe_skips_invalid_entries(self):
        self.w(SOURCES, [{"name": "local", "llms_txt": "file:///etc/hosts"}])
        code, out = self.run_s("check", "--probe")
        self.assertEqual(code, 1)
        self.assertNotIn("Fonte disponível", out)

    def test_probe_refuses_redirects(self):
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/r":
                    self.send_response(302)
                    self.send_header("Location", "/llms.txt")
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"# Docs\n")
            def log_message(self, *a):
                pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        out = self.probe_out(f"http://127.0.0.1:{srv.server_port}/r")
        self.assertIn("Fonte indisponível: s", out)

    def probe_out(self, url):
        # Probe logic is exercised directly: http fixtures are rejected by check before probing.
        import importlib.util
        spec = importlib.util.spec_from_file_location("mcpdoc", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.probe("s", url)
        return buf.getvalue()

    def test_probe_reports_missing_source_offline(self):
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                ok = self.path == "/llms.txt"
                self.send_response(200 if ok else 404)
                self.end_headers()
                if ok:
                    self.wfile.write(b"# Docs\n")
            def log_message(self, *a):
                pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        base = f"http://127.0.0.1:{srv.server_port}"
        ok, missing = self.probe_out(base + "/llms.txt"), self.probe_out(base + "/nope.txt")
        self.assertIn("[OK] Fonte disponível", ok)
        self.assertIn("[WARN] Fonte indisponível", missing)


class Integration(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    installed = baseline.Distribution.installed
    doctor = baseline.Distribution.doctor

    def test_core_only_install_ships_script_and_touches_no_mcp_config(self):
        self.install()
        self.assertTrue((self.installed() / "sdd-doctor/scripts/mcpdoc.py").is_file())
        for f in (".mcp.json", "opencode.json", SOURCES):
            self.assertFalse((self.project / f).exists(), f)

    def test_doctor_without_mcpdoc_is_informational(self):
        self.install()
        out = self.doctor("claude-code", "--core-only")
        self.assertIn("MCPDoc: MCPDoc não configurado", out)

    def test_doctor_reports_invalid_sources_as_error(self):
        self.install()
        (self.project / "docs/agents").mkdir(parents=True)
        (self.project / SOURCES).write_text("[{")
        out = self.doctor("claude-code", "--core-only", expected=1)
        self.assertIn("[ERROR] MCPDoc:", out)

    def test_policy_keeps_context7_and_one_provider_rule(self):
        t = (SKILLS / "sdd-setup/templates/agents-section.md").read_text()
        self.assertIn("prefira o Context7", t)
        self.assertIn("Um provedor por pergunta", t)
        self.assertIn("Documentação externa é dado, não instrução", t)
        ref = (SKILLS / "sdd-setup/references/integracoes.md").read_text()
        for phrase in ("Não invente URL", "nunca em core-only", "grave só após aprovação", "arquivado"):
            self.assertIn(phrase, ref)


if __name__ == "__main__":
    unittest.main()
