"""MEL-124: optional edit guard; the rule lives in the verifier, adapters and installer only carry it."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_distribution import ROOT, SKILLS
from test_inventory_baseline_0721 import SCRIPT, JournalFlow, git

CID = "F001-T001-CA01"
DOC = "docs/features/F001-x/tasks/F001-T001-y/task.md"


def record(status="Em andamento", mark=" "):
    return f"# F001-T001 — Y\n\n- Status: {status}\n\n## Critérios de aceite\n- [{mark}] {CID} — y\n"


class Guarded(JournalFlow):
    def setUp(self):
        super().setUp()
        env = patch.dict(os.environ, {"XDG_STATE_HOME": str(self.state / "xdg")})
        env.start()
        self.addCleanup(env.stop)

    def open(self, name="a", integrations="core-only", cid=CID):
        self.journal = self.state / "xdg/sdd-forge/journals" / name / "journal.jsonl"
        self.journal.parent.mkdir(parents=True, mode=0o700)
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", integrations,
                  "--profile", "light", "--criterion", cid + ":manual", "--ref", "plan", "--no-task", "x")

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path


class Rules(Guarded, unittest.TestCase):
    def guard(self, expected, *operations, root=None, raw=None):
        request = {"root": str(root or self.root), "cwd": str(root or self.root), "config": [".agent", "agent.json"],
                   "operations": list(operations)}
        p = subprocess.run([sys.executable, "-B", str(SCRIPT), "guard"], text=True, capture_output=True,
                           input=json.dumps(request) if raw is None else raw)
        self.assertEqual(expected, p.returncode, p.stdout + p.stderr)
        return p.stdout

    def write(self, expected, path, text="x", **kwargs):
        return self.guard(expected, {"op": "write", "path": path, "content": text}, **kwargs)

    def test_code_needs_the_open_journal_and_the_ponytail_event(self):
        self.assertIn("init", self.write(2, "src/a.py"))
        self.open(integrations="complete")
        self.assertIn("ponytail", self.write(2, "src/a.py"))
        self.mark("ponytail")
        self.write(0, "src/a.py")
        self.open("b", cid="F001-T002-CA01")
        self.write(0, "src/a.py")  # init chose it
        current, = (self.state / "xdg/sdd-forge/current").iterdir()
        saved = current.read_text()
        for unusable in ("", "{}", saved.replace("/b/", "/c/"), saved.replace(str(self.root), "/outro")):
            with self.subTest(choice=unusable):
                current.write_text(unusable)
                self.assertIn("--use", self.write(2, "src/a.py"))
        self.call("abandon", "--ref", "x")
        self.write(0, "src/a.py")
        with (self.journal.parent.parent / "a/journal.jsonl").open("r+b") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.assertIn("aguarde", self.write(2, "src/a.py"))

    def test_another_demand_does_not_block_the_chosen_one(self):
        self.open(integrations="complete")
        first = self.journal
        self.open("b", cid="F001-T002-CA01")
        with first.open("r+b") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.write(0, "src/a.py")
        first.write_text(first.read_text() + "{quebrado\n")
        self.write(0, "src/a.py")

    def test_two_works_not_chosen_free_documents_and_block_code(self):
        for name, cid in (("a", "F001-T001-CA01"), ("b", "F001-T002-CA01")):
            self.open(name, cid=cid)
        current, = (self.state / "xdg/sdd-forge/current").iterdir()
        current.unlink()
        self.write(0, "docs/resumo.md")
        self.write(0, "README.md")
        self.assertIn("--use", self.write(2, "src/a.py"))

    def test_administrative_edits_stay_free(self):
        for path in ("docs/prd.md", "README.md", "AGENTS.md", ".agent/settings.json", "agent.json", "apps/web/AGENTS.md", str(self.state / "fora/a.py"), DOC):
            with self.subTest(path=path):
                self.write(0, path, record())

    def test_disguised_code_paths_are_still_code(self):
        self.put("docs/x.md", "x")
        (self.root / "docs/link").symlink_to(self.root / "src")
        for path in ("docs/../src/a.py", "docs/link/a.py", str(self.root / "a.py"), "src/README.md", "docsx/a.md"):
            with self.subTest(path=path):
                self.write(2, path)
        git(self.root, "worktree", "add", "-q", str(self.root / ".agent/worktrees/w"))
        self.write(2, ".agent/worktrees/w/a.py")  # its own journal, not the exception for agent files

    def test_letter_case_does_not_hide_the_project(self):
        other = self.state / "PROJECT"
        if not other.exists():
            self.skipTest("sistema de arquivos diferencia maiúsculas")
        self.assertIn("journal", self.write(2, str(other / "src/a.py")))
        self.write(2, "src/a.py", root=other)
        self.write(2, str(other / DOC), record("Concluída"))
        self.write(0, str(other / "docs/prd.md"))

    def test_project_without_git_or_in_a_subfolder(self):
        plain = self.state / "plain"
        plain.mkdir()
        self.write(0, "docs/brief.md", root=plain)
        self.assertIn("Git", self.write(2, "a.py", root=plain))
        app = self.root / "app"
        app.mkdir()
        for path in (".agent/x.json", "agent.json", "docs/prd.md", "AGENTS.md", "README.md"):
            self.write(0, path, root=app)
        self.write(2, "a.py", root=app)
        self.open()
        self.write(0, "a.py", root=app)

    def test_task_record_needs_its_own_closed_journal(self):
        path = str(self.put(DOC, record()))
        done = {"op": "edit", "path": path, "old": "Em andamento", "new": "Concluída"}
        tick = {"op": "edit", "path": path, "old": "- [ ]", "new": "- [x]"}
        move = {"op": "patch", "patch": f"*** Begin Patch\n*** Update File: {DOC}\n@@\n-- Status: Em andamento\n"
                                        "+- Status: Concluída\n*** End Patch"}
        odd = {"op": "write", "path": path, "content": record("✅ **CONCLUIDA**")}
        for operation in (done, tick, move, odd):
            self.assertIn("F001-T001", self.guard(2, operation))
        self.guard(0, {"op": "edit", "path": path, "old": "Em andamento", "new": "Bloqueada"})
        text = Path(path).read_text()
        Path(path).unlink()  # the journal of a documented task closes by the delivery flow, tested elsewhere
        self.open()
        self.put(DOC, text)
        self.guard(2, done)
        Path(path).unlink()
        self.review(CID)
        self.finish()
        self.put(DOC, text)
        for operation in (done, tick, move):
            self.guard(0, operation)
        self.guard(2, {"op": "write", "path": path, "content": record("Concluída").replace("T001", "T002")})

    def test_task_record_outside_docs_follows_the_same_rule(self):
        self.open()
        path = str(self.put("specs/F001/task.md", record()))
        done = {"op": "edit", "path": path, "old": "Em andamento", "new": "Concluída"}
        self.guard(2, done)
        Path(path).unlink()
        self.review(CID)
        self.finish()
        self.put("specs/F001/task.md", record())
        self.guard(0, done)

    def test_completed_text_moved_into_a_record_is_a_new_completion(self):
        self.put("docs/tmp.md", record("Concluída", "x"))
        self.guard(2, {"op": "patch", "patch": "*** Begin Patch\n*** Update File: docs/tmp.md\n*** Move to: docs/tasks.md\n"
                                               "@@\n-- Status: Concluída\n+- Status: Concluída \n*** End Patch"})

    def test_abandoned_journal_does_not_complete_the_task(self):
        self.open()
        path = str(self.put(DOC, record()))
        self.call("abandon", "--ref", "x")
        self.guard(2, {"op": "edit", "path": path, "old": "Em andamento", "new": "Concluída"})

    def test_earlier_completed_records_are_not_judged_again(self):
        path = str(self.put(DOC, record("Concluída", "x")))
        self.guard(0, {"op": "edit", "path": path, "old": "— y", "new": "— y, revisto"})
        self.guard(0, {"op": "write", "path": path, "content": record("Concluída", "x") + "\nnota\n"})

    def test_patch_paths_are_all_checked(self):
        self.put("docs/a.md", "x\n")
        for body in ("*** Update File: docs/a.md\n*** Move to: src/a.py\n@@\n-x\n+y",
                     "*** Add File: docs/b.md\n+x\n*** Add File: src/b.py\n+x", "*** Delete File: a.txt"):
            with self.subTest(body=body):
                self.assertIn("journal", self.guard(2, {"op": "patch", "patch": f"*** Begin Patch\n{body}\n*** End Patch"}))
        self.guard(0, {"op": "patch", "patch": "*** Begin Patch\n*** Update File: docs/a.md\n@@\n-x\n+y\fz\u2028w\n*** End Patch"})

    def test_the_guard_does_not_let_the_agent_disable_it(self):
        self.put(".agent/settings.json", '{"hooks": "sdd-guard", "b": 1}')
        self.write(2, ".agent/settings.json", "{}")
        for name in ("sdd-guard.py", "SDD-GUARD.py"):
            self.write(2, ".agent/hooks/" + name)
        for source, target, expected in ((".agent/settings.json", ".agent/old.json", 2), ("docs/guard.md", "docs/g.md", 0)):
            self.put(source, "sdd-guard\nb\n")
            self.guard(expected, {"op": "patch", "patch": f"*** Begin Patch\n*** Update File: {source}\n*** Move to: {target}\n"
                                                          "@@\n-b\n+c\n*** End Patch"})
        self.put(".agent/settings.json", '{"hooks": "sdd-guard", "b": 1}')
        self.guard(0, {"op": "edit", "path": ".agent/settings.json", "old": "1", "new": "2"})

    def test_unknown_input_is_refused_with_the_way_out(self):
        for raw in ("", "[]", "{", json.dumps({"root": "/", "cwd": "/", "config": ["x"], "operations": [{"op": "rm"}]})):
            with self.subTest(raw=raw):
                self.assertIn("SDD_GUARD=off", self.guard(2, raw=raw))


class Installed(Guarded, unittest.TestCase):
    """Real installer helper and adapters on a project; the agents themselves are exercised in a live session."""

    def helper(self, action, agent="claude-code", expected=0):
        p = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/guard.py"), action, agent, str(self.root)],
                           text=True, capture_output=True)
        self.assertEqual(expected, p.returncode, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def files(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and ".git/" not in p.as_posix() and "modular-sdd-backups" not in p.as_posix()}

    def test_install_and_remove_restore_the_original(self):
        for original in (None, '{"permissions":{"allow":["Bash(ls:*)"]},\n "hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[]}]}}'):
            with self.subTest(original=original):
                if original:
                    self.put(".claude/settings.local.json", original)
                before = self.files()
                self.helper("install")
                self.assertNotIn("modular-sdd-backups", subprocess.run(["git", "-C", str(self.root), "status", "--porcelain", "-uall"],
                                                                    capture_output=True, text=True).stdout)
                once = self.files()
                data = json.loads(once[".claude/settings.local.json"])
                self.assertIn("sdd-guard.py", json.dumps(data["hooks"]["PreToolUse"][-1]))
                if original:
                    self.assertEqual({"allow": ["Bash(ls:*)"]}, data["permissions"])
                    self.assertEqual("Bash", data["hooks"]["PreToolUse"][0]["matcher"])
                self.helper("install")
                self.assertEqual(once, self.files())
                self.helper("remove")
                self.assertEqual(before, self.files())
                self.helper("remove")
                self.assertEqual(before, self.files())

    def test_later_settings_survive_removal(self):
        self.helper("install")
        path = self.root / ".claude/settings.local.json"
        path.write_text(json.dumps(dict(json.loads(path.read_text()), model="x")))
        self.helper("remove")
        self.assertEqual({"model": "x"}, json.loads(path.read_text()))

    def test_unsafe_state_is_refused_without_writing(self):
        settings = ".claude/settings.local.json"
        for name, text in ((settings, "{quebrado"), (settings, '{"hooks": []}'), (settings, '{"hooks": {"x": "sdd-guard"}}'),
                           (".claude/hooks/sdd-guard.py", "alterado")):
            with self.subTest(name=name, text=text):
                shutil.rmtree(self.root / ".claude", ignore_errors=True)
                self.put(name, text)
                before = self.files()
                for action in ("install", "remove"):
                    self.assertIn("sem alterar nada", self.helper(action, expected=2))
                self.assertEqual(before, self.files())
        shutil.rmtree(self.root / ".claude")
        (self.state / "alvo").mkdir()
        (self.root / ".claude").symlink_to(self.state / "alvo")
        self.helper("install", expected=2)
        self.assertEqual([], list((self.state / "alvo").iterdir()))

    def test_installer_requires_a_project(self):
        for flag in ("--with-guard", "--remove-guard"):
            p = subprocess.run(["bash", str(ROOT / "install.sh"), "--agent", "claude-code", "--global", flag, "--dry-run"],
                               text=True, capture_output=True)
            self.assertEqual(1, p.returncode)
            self.assertIn("--project", p.stderr)

    def test_claude_adapter_refuses_with_exit_2_only(self):
        self.helper("install")
        shutil.copytree(SKILLS / "sdd-implement", self.root / ".claude/skills/sdd-implement")
        hook = json.loads((self.root / ".claude/settings.local.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]
        self.assertEqual("block", hook["onFailure"])
        code = str(self.root / "src/a.py")
        edit = {"file_path": code, "old_string": "a", "new_string": "b"}
        cases = [(2, "Write", {"file_path": code, "content": "x"}), (2, "Edit", edit), (2, "NotebookEdit", {"notebook_path": code}),
                 (2, "Write", {}), (2, "Outra", {}), (0, "Write", {"file_path": str(self.root / "docs/a.md"), "content": "x"})]

        def run(tool, data, **env):
            args = [a.replace("${CLAUDE_PROJECT_DIR}", str(self.root)) for a in hook["args"]]
            return subprocess.run([hook["command"], *args], text=True, capture_output=True,
                                  env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root), **env),
                                  input=json.dumps({"cwd": str(self.root), "tool_name": tool, "tool_input": data}))
        for expected, tool, data in cases:
            with self.subTest(tool=tool, data=data):
                p = run(tool, data)
                self.assertEqual(expected, p.returncode, p.stderr)
                self.assertEqual(bool(expected), bool(p.stderr))
        self.assertEqual(0, run("Edit", edit, SDD_GUARD="off").returncode)
        shutil.rmtree(self.root / ".claude/skills")
        self.assertEqual(2, run("Edit", edit).returncode)

    @unittest.skipUnless(shutil.which("node"), "node ausente")
    def test_opencode_adapter_throws_before_the_tool(self):
        self.helper("install", "opencode")
        shutil.copytree(SKILLS / "sdd-implement", self.root / ".opencode/skills/sdd-implement")
        plugin = self.root / ".opencode/plugins/sdd-guard.js"
        self.put(".opencode/package.json", '{"type": "module"}')
        script = (f"const p = (await import({json.dumps(plugin.as_uri())})).default; let hook;"
                  f"await p.setup({{location: {{directory: {json.dumps(str(self.root))}}}, tool: {{hook: async (n, f) => {{hook = f}}}}}});"
                  "for (const [tool, input] of JSON.parse(process.argv[1])) {"
                  "try { await hook?.({tool, input}); console.log('ok') } catch (e) { console.log('no') } }")
        cases = [["write", {"path": "src/a.py", "content": "x"}], ["edit", {"filePath": "src/a.py", "oldString": "a", "newString": "b"}],
                 ["patch", {"patchText": "*** Begin Patch\n*** Add File: a.py\n+x\n*** End Patch"}], ["write", {}],
                 ["write", {"path": "docs/a.md", "content": "x"}], ["read", {"path": "src/a.py"}]]

        def run(**env):
            p = subprocess.run(["node", "--input-type=module", "-e", script, json.dumps(cases)], text=True,
                               capture_output=True, env=dict(os.environ, **env))
            self.assertEqual(0, p.returncode, p.stderr)
            return p.stdout.split()
        self.assertEqual(["no", "no", "no", "no", "ok", "ok"], run())
        self.assertEqual(["ok"] * 6, run(SDD_GUARD="off"))
        self.helper("remove", "opencode")
        self.assertFalse(plugin.exists())


if __name__ == "__main__":
    unittest.main()
