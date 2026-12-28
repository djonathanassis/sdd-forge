"""MEL-121 single journal writer and MEL-109 close bound to the canonical task."""
import json
import os
import signal
import subprocess
import sys
import time
import unittest

from test_inventory_baseline_0721 import JournalFlow, SCRIPT, regularize_earlier


class Writer(JournalFlow, unittest.TestCase):
    def hold(self):
        ready = self.state / "ready"
        code = f"import pathlib,time; pathlib.Path({str(ready)!r}).touch(); time.sleep(60)"
        p = subprocess.Popen([sys.executable, str(SCRIPT), "prepare", str(self.journal), "--ref", "slow",
                              "--", sys.executable, "-c", code], cwd=self.root,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.addCleanup(p.wait)
        self.addCleanup(lambda: p.poll() is None and os.killpg(p.pid, signal.SIGKILL))
        limit = time.monotonic() + 30
        while not ready.exists():
            self.assertLess(time.monotonic(), limit, "holder did not start")
            time.sleep(0.05)
        return p

    def test_second_writer_is_refused_and_journal_stays_valid(self):
        holder = self.hold()
        before = self.journal.read_bytes()
        out = self.call("prepare", "--ref", "second", "--", sys.executable, "-c", "pass", expected=2)
        self.assertIn("outro comando está usando este journal", out)
        self.assertEqual(before, self.journal.read_bytes())
        self.assertFalse((self.state / "rejections.jsonl").exists())
        self.call("report", expected=1)  # readers are never blocked
        os.killpg(holder.pid, signal.SIGKILL)
        holder.wait()
        # The lock dies with the process; the journal keeps its real pending state.
        self.assertIn("comando interrompido", self.mark("tdd", expected=2))

    def test_unreadable_journal_is_reported_without_traceback(self):
        if os.geteuid() == 0:
            self.skipTest("root ignora permissões")
        self.journal.chmod(0)
        self.addCleanup(self.journal.chmod, 0o600)
        self.assertNotIn("Traceback", self.mark("tdd", expected=2))

    def test_filesystem_without_lock_is_a_clear_refusal(self):
        code = ("import errno,fcntl,runpy,sys\n"
                "def fail(*_): raise OSError(errno.ENOLCK, 'No locks available')\n"
                f"fcntl.flock = fail; sys.argv = {[str(SCRIPT), 'tdd', str(self.journal), '--ref', 'x']!r}\n"
                "runpy.run_path(sys.argv[0], run_name='__main__')")
        before = self.journal.read_bytes()
        p = subprocess.run([sys.executable, "-B", "-c", code], cwd=self.root, text=True, capture_output=True)
        self.assertEqual(2, p.returncode, p.stdout + p.stderr)
        self.assertIn("não foi possível travar", p.stdout)
        self.assertNotIn("Traceback", p.stderr)
        self.assertEqual(before, self.journal.read_bytes())

    def test_directory_instead_of_journal_is_reported_without_traceback(self):
        self.journal = self.state / "dir"
        self.journal.mkdir(mode=0o700)
        self.assertNotIn("Traceback", self.mark("tdd", expected=2))

    def test_lock_is_released_after_each_command(self):
        self.mark("tdd")
        self.mark("manual", "--ca", "CA1")


class CanonicalClose(JournalFlow, unittest.TestCase):
    cid = "F001-T002-CA01"

    def start(self, document=True):
        self.journal.unlink()
        self.earlier("--observe-writes", "--review-verdicts", "--target-evidence",
                     "--criterion", self.cid + ":manual", "--ref", "plan")
        paths = None
        if document:
            task = self.root / "docs/features/F001-x/tasks/F001-T002-y/task.md"
            task.parent.mkdir(parents=True)
            task.write_text(f"# F001-T002 — Y\n\n- Status: Em andamento\n\n## Critérios de aceite\n"
                            f"- [ ] {self.cid} — y (Origem: técnica)\n\n## Evidências e bloqueios\n- CA01: conferido.\n")
            paths = task.relative_to(self.root).as_posix()
            self.mark("change", "--ca", self.cid, "--material", "no", "--environment", "no", "--path", paths)
        self.prove()
        return paths

    def prove(self):
        self.mark("manual", "--ca", self.cid)
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        a, b = self.state / "a.txt", self.state / "b.txt"
        a.write_text("A\nSDD-REVIEW: PASS\n")
        b.write_text("B\nSDD-REVIEW: PASS\n")
        self.call("review-result", "--standards", "a", "--spec", "b", "--standards-file", str(a),
                  "--spec-file", str(b), "--ref", "r")
        self.mark("read", "--name", "verificacao")
        self.finish(close=False)

    def test_canonical_task_requires_snapshot(self):
        path = self.start()
        regularize_earlier(self.root, self.journal, "close", ["ATENDIDO"])
        before = self.journal.read_bytes()
        out = self.call("close", "ATENDIDO", "checked", expected=2)
        self.assertIn(path, out)
        self.assertIn("--delivery-file", out)
        self.assertEqual(before, self.journal.read_bytes())
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002", "--delivery-file", path)
        self.call("check")

    def test_close_cannot_deliver_another_task(self):
        path = self.start()
        other = self.root / "docs/features/F001-x/tasks/F001-T009-z/task.md"
        other.parent.mkdir()
        other.write_text((self.root / path).read_text().replace("F001-T002", "F001-T009"))
        self.mark("change", "--ca", self.cid, "--material", "no", "--environment", "no",
                  "--path", other.relative_to(self.root).as_posix(), expected=2)  # handoff already issued
        self.call("reopen", "outra tarefa criada")
        self.mark("change", "--ca", self.cid, "--material", "no", "--environment", "no",
                  "--path", other.relative_to(self.root).as_posix())
        self.prove()
        regularize_earlier(self.root, self.journal, "close", ["ATENDIDO"])
        before = self.journal.read_bytes()
        out = self.call("close", "ATENDIDO", "checked", "--task", "F001-T009",
                        "--delivery-file", other.relative_to(self.root).as_posix(), expected=2)
        self.assertIn("F001-T002", out)
        self.assertEqual(before, self.journal.read_bytes())
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002", "--delivery-file", path)

    def test_explicit_reason_is_recorded(self):
        self.start()
        self.call("close", "ATENDIDO", "checked", "--no-delivery", " ", expected=2)
        self.call("close", "ATENDIDO", "checked", "--no-delivery", "registro mantido no tracker externo")
        self.assertEqual("registro mantido no tracker externo",
                         json.loads(self.journal.read_text().splitlines()[-1])["no_delivery"])
        for args in ((), ("--historical",)):
            self.assertIn("registro mantido no tracker externo", self.call("check", *args))
        for args in ((), ("--resume",), ("--historical",)):
            self.assertIn("registro mantido no tracker externo",
                          " ".join(json.loads(self.call("report", *args))["waivers"]))

    def test_reason_and_snapshot_are_exclusive(self):
        path = self.start()
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002", "--delivery-file", path,
                  "--no-delivery", "motivo", expected=2)

    def test_task_without_document_closes_as_before(self):
        self.start(document=False)
        self.call("close", "ATENDIDO", "checked")

    def test_pending_decision_needs_no_snapshot(self):
        self.start()
        self.call("close", "PENDENTE", "missing", expected=1)


class Binding(JournalFlow, unittest.TestCase):
    """A2: short or mixed criterion IDs never switch the task checks off silently."""

    def begin(self, *ids, extra=(), expected=0):
        self.journal.unlink(missing_ok=True)
        return self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--ref", "plan",
                         "--integrations", "core-only", "--profile", "light",
                         *[x for i in ids for x in ("--criterion", i + ":manual")], *extra, expected=expected)

    def document(self, raw=None):
        path = self.root / "docs/features/F001-x/tasks.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw or b"# Tarefas\n\n### F001-T001 \xe2\x80\x94 Y\n")

    def test_mixed_ids_are_refused(self):
        for ids in (("F001-T001-CA01", "CA2"), ("F001-T001-CA01", "F001-T002-CA01")):
            with self.subTest(ids=ids):
                self.assertIn("mesma tarefa", self.begin(*ids, expected=2))
                self.assertFalse(self.journal.exists())

    def test_short_ids_in_documented_project_need_a_reason(self):
        self.document()
        self.assertIn("F001-T001-CA01", self.begin("CA1", expected=2))
        self.begin("CA1", extra=("--no-task", " "), expected=2)
        self.begin("CA1", extra=("--no-task", "correção Light sem tarefa"))
        self.assertIn("correção Light sem tarefa", " ".join(json.loads(self.call("report", expected=1))["waivers"]))

    def test_unknown_task_is_refused_and_no_task_cannot_hide_a_document(self):
        self.document()
        self.begin("F001-T007-CA01", expected=2)
        self.begin("F001-T001-CA01", extra=("--no-task", "motivo"), expected=2)
        self.begin("F001-T001-CA1")

    def test_project_without_tasks_keeps_short_ids(self):
        self.begin("CA1")


if __name__ == "__main__":
    unittest.main()
