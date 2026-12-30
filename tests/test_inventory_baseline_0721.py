"""Fingerprint stability across stage and commit of legitimate removals and renames.

New journals record "inventory": "present" and hash only files on disk; journals
without it (original verifier) keep the original fingerprint. Not semantic review.
"""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
from test_distribution import SKILLS

SCRIPT = SKILLS / "sdd-implement/scripts/check-execution.py"
# Verifier released before this change (8aaa4f1); it produces the historical journals.
# Versioned copy, so a shallow CI checkout runs these tests instead of skipping them.
ORIGINAL = Path(__file__).resolve().parent / "check-execution-0721-original.py"
ORIGINAL_SHA256 = "947ce3eec5d436572a8c30304da75f2a908f20e6bdc4ef6665981735bc4d60dc"


def original_verifier():
    if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
        raise AssertionError("fixture do verificador original alterada: " + ORIGINAL.name)
    return ORIGINAL


def open_earlier(root, journal, *args, data=None):
    """Journal opened before --integrations and --profile were required, with the 0.7.21 inventory mode."""
    subprocess.run([sys.executable, str(original_verifier()), "init", str(journal), *args], cwd=root, check=True,
                   capture_output=True, text=True, input=json.dumps(data) if data is not None else None)
    journal.write_text(json.dumps(json.loads(journal.read_text()) | {"inventory": "present"}) + "\n")
    journal.chmod(0o600)


def refusals_ack(root, journal, script=SCRIPT):
    """Handoff option for a journal that kept refusals on purpose; nothing for a clean or an earlier one."""
    if '"attempt_evidence": true' not in journal.read_text().splitlines()[0]:
        return []
    report = subprocess.run([sys.executable, str(script), "report", str(journal)], cwd=root, text=True, capture_output=True)
    refused = json.loads(report.stdout)["rejections"]["snapshot"]
    return ["--ack-rejections", refused["sha256"]] if refused["count"] else []


def regularize_earlier(root, journal, action, args):
    """A journal opened before --profile and --integrations closes only after an explicit regularization."""
    text = journal.read_text() if action == "close" and args[0] == "ATENDIDO" else ""
    if text and "integrations" not in json.loads(text.splitlines()[0]) and '"type": "regularize"' not in text:
        subprocess.run([sys.executable, str(SCRIPT), "regularize", str(journal), "--profile", "light", "--integrations",
                        "core-only", "--authorization", "fixture", "--ref", "fixture"], cwd=root, check=True, capture_output=True)


ORIGIN = ("--standards-origin", "subagent", "--spec-origin", "subagent")


def signed(started, text):
    """A reviewer's report naming the target that review-start printed."""
    return text.replace("SDD-REVIEW:", "SDD-TARGET: " + started.split("ALVO SHA-256: ")[1].split()[0] + "\nSDD-REVIEW:")


def load_verifier():
    spec = importlib.util.spec_from_file_location("check_execution_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ce = load_verifier()

# Reference values produced by the verifier before this change, for the same
# contents. Without "inventory": "present" the fingerprint must remain identical.
GOLDEN = {
    "clean": "e880533170aaea17",
    "content_change": "e759de212d4a0c7d",
    "untracked_new": "e418b935bb95f56c",
    "ignored_present": "e880533170aaea17",
    "removed_unstaged": "5b44d83b4d883a31",
}


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def committed_repo(root):
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "fixture")
    (root / "a.txt").write_text("alpha\n")
    (root / "b.txt").write_text("beta\n")
    (root / ".gitignore").write_text("ignored.txt\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")


class FingerprintInventory(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = (Path(temp.name) / "project").resolve()
        committed_repo(self.root)

    def fp(self, present=True):
        return ce.fingerprint(self.root, present=present)

    def test_removal_is_stable_unstaged_staged_and_committed(self):
        (self.root / "a.txt").unlink()
        unstaged = self.fp()
        git(self.root, "add", "-A")
        staged = self.fp()
        git(self.root, "commit", "-q", "-m", "remove")
        committed = self.fp()
        self.assertEqual(unstaged, staged)
        self.assertEqual(unstaged, committed)

    def test_rename_is_stable_unstaged_staged_and_committed(self):
        (self.root / "a.txt").rename(self.root / "c.txt")
        unstaged = self.fp()
        git(self.root, "add", "-A")
        staged = self.fp()
        git(self.root, "commit", "-q", "-m", "rename")
        committed = self.fp()
        self.assertEqual(unstaged, staged)
        self.assertEqual(unstaged, committed)

    def test_new_file_keeps_current_behavior(self):
        clean = self.fp()
        (self.root / "n.txt").write_text("new\n")
        untracked = self.fp()
        git(self.root, "add", "-A")
        staged = self.fp()
        git(self.root, "commit", "-q", "-m", "add")
        committed = self.fp()
        self.assertNotEqual(clean, untracked)
        self.assertEqual(untracked, staged)
        self.assertEqual(untracked, committed)

    def test_real_content_change_after_commit_is_detected(self):
        before = self.fp()
        (self.root / "b.txt").write_text("beta changed\n")
        self.assertNotEqual(before, self.fp())

    def test_removal_after_review_is_detected(self):
        reviewed = self.fp()
        (self.root / "a.txt").unlink()
        self.assertNotEqual(reviewed, self.fp())

    def test_restoration_of_removed_file_after_review_is_detected(self):
        (self.root / "a.txt").unlink()
        reviewed = self.fp()
        (self.root / "a.txt").write_text("alpha\n")
        self.assertNotEqual(reviewed, self.fp())

    def test_rename_with_content_change_is_detected(self):
        (self.root / "a.txt").rename(self.root / "c.txt")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "rename")
        reviewed = self.fp()
        (self.root / "c.txt").write_text("changed content\n")
        self.assertNotEqual(reviewed, self.fp())

    def test_without_write_baseline_fingerprint_is_unchanged(self):
        self.assertEqual(GOLDEN["clean"], self.fp(present=False)[:16])
        (self.root / "b.txt").write_text("beta changed\n")
        self.assertEqual(GOLDEN["content_change"], self.fp(present=False)[:16])

    def test_baseline_without_deletions_keeps_reference_value(self):
        self.assertEqual(GOLDEN["clean"], self.fp()[:16])

    def test_untracked_file_never_committed_is_not_marked(self):
        (self.root / "draft.txt").write_text("draft\n")
        (self.root / "draft.txt").unlink()
        self.assertEqual(self.fp(present=False), self.fp())

    def test_ignored_file_keeps_semantics(self):
        (self.root / "ignored.txt").write_text("secret\n")
        self.assertEqual(GOLDEN["ignored_present"], self.fp()[:16])


class JournalFlow:
    """Verifier CLI with observed writes and delivery; shared by the journal tests."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name).resolve()
        env = patch.dict(os.environ, {"XDG_STATE_HOME": str(self.state)})
        env.start()
        self.addCleanup(env.stop)
        self.journal = self.state / "sdd-forge/journals/j/journal.jsonl"
        self.journal.parent.mkdir(parents=True, mode=0o700)
        self.root = self.state / "project"
        env = patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.state / "claude")})
        env.start()
        self.addCleanup(env.stop)
        committed_repo(self.root)
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                  "--profile", "light", "--criterion", "CA1:manual", "--ref", "plan")

    script = SCRIPT
    regularizes = True  # False where the test is about the regularization itself

    def earlier(self, *args):
        open_earlier(self.root, self.journal, *args)

    def earlier_for_delivery(self):
        """delivery() documents the task after init with a short ID; journals with a mode refuse that."""
        self.journal.unlink()
        self.earlier("--observe-writes", "--review-verdicts", "--target-evidence", "--criterion", "CA1:manual", "--ref", "plan")

    def call(self, action, *args, expected=0, data=None):
        if action == "init" and "strict" in args and self.script == SCRIPT:
            self.install_guarded()
        if self.regularizes and self.script in (SCRIPT, self.guarded):  # the original verifier does not know the event
            regularize_earlier(self.root, self.journal, action, args)
        p = subprocess.run([sys.executable, str(self.script), action, str(self.journal), *args],
                           cwd=self.root, text=True, capture_output=True,
                           input=json.dumps(data) if data is not None else None)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    guarded = None

    def install_guarded(self):
        """Strict asks for the guard: use the verifier from an ignored project installation, as an agent would."""
        with (self.root / ".git/info/exclude").open("a") as stream:
            stream.write(".claude/\n")
        shutil.copytree(SCRIPT.parents[1], self.root / ".claude/skills/sdd-implement")
        subprocess.run([sys.executable, "-B", str(SCRIPT.parents[3] / "scripts/guard.py"), "install", "claude-code", str(self.root)],
                       check=True, capture_output=True)
        self.guarded = self.script = self.root / ".claude/skills/sdd-implement/scripts/check-execution.py"

    def mark(self, action, *args, expected=0):
        return self.call(action, "--ref", "fixture", *args, expected=expected)

    def transcript(self, axis, *blocks, agent=None, **row):
        """A subagent transcript as Claude Code stores it, one assistant message per block."""
        path = self.state / f"claude/projects/p/s/subagents/agent-{axis}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = [{"type": "user"}] + [
            {"type": "assistant", "isSidechain": True, "agentId": agent or "agent-" + axis, "cwd": str(self.root),
             "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "message": {
                 "id": str(n), "content": [block if isinstance(block, dict) else {"type": "text", "text": block}]}, **row}
            for n, block in enumerate(blocks)]
        path.write_text("\n".join(map(json.dumps, rows)))
        return path

    def review(self, cid="CA1", proven=False):
        self.mark("manual", "--ca", cid)
        self.mark("read", "--name", "revisao")
        started = self.mark("review-start")
        a, b = self.state / "standards.txt", self.state / "spec.txt"
        a.write_text(signed(started, "Standards\nSDD-REVIEW: PASS\n"))
        b.write_text(signed(started, "Spec\nSDD-REVIEW: PASS\n"))
        for path in (a, b):
            self.transcript(path.stem, path.read_text())
        self.call("review-result", "--standards", "a", "--spec", "b", "--ref", "review",
                  *(("--standards-transcript", "standards", "--spec-transcript", "spec") if proven else
                    ("--standards-file", str(a), "--spec-file", str(b))),
                  *(ORIGIN if "reviewer_origin" in self.journal.read_text() else ()))
        self.mark("read", "--name", "verificacao")

    def finish(self, close=True):
        self.call("verify", "--ref", "verify", "--", sys.executable, "-c", "pass")
        report = subprocess.run([sys.executable, str(self.script), "report", str(self.journal)],
                                cwd=self.root, text=True, capture_output=True)
        notices = json.loads(report.stdout).get("notices") or {}  # a removed file has to be acknowledged
        for item in notices.get("items", []):
            self.assertRegex(item, "^arquivo excluído: ")
        self.mark("handoff", *(["--ack-notices", notices["sha256"]] if notices.get("items") else []),
                  *refusals_ack(self.root, self.journal, self.script))
        if close:
            self.call("close", "ATENDIDO", "checked")

    def delivery(self, changed=()):
        directory = self.root / "docs/features/F001-categorias"
        directory.mkdir(parents=True)
        task = directory / "task.md"
        task.write_text("# F001-T002 — Edição\n\n- Status: Em andamento\n- O que entrega / escopo: editar\n"
                        "- Bloqueada por: F001-T001\n\n## Critérios de aceite\n"
                        "- [ ] F001-T002-CA01 — editar (Origem: CA-002)\n\n"
                        "## Evidências e bloqueios\nNenhuma ainda.\n")
        roadmap = self.root / "docs/roadmap.md"
        roadmap.write_text("| ID | Funcionalidade / valor | Prioridade | Dependências | Status | Documentação |\n"
                           "| --- | --- | --- | --- | --- | --- |\n"
                           "| F001 | Categorias | Alta | Nenhuma | Em andamento | spec |\n")
        paths = [task.relative_to(self.root).as_posix(), roadmap.relative_to(self.root).as_posix(), *changed]
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no",
                  *[x for path in paths for x in ("--path", path)])
        return task, roadmap

    def deliver(self, task, roadmap):
        self.review()
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002",
                  "--delivery-file", task.relative_to(self.root).as_posix(),
                  "--delivery-file", roadmap.relative_to(self.root).as_posix())
        task.write_text(task.read_text().replace("Em andamento", "Concluída")
                        .replace("- [ ]", "- [x]").replace("Nenhuma ainda.", "removido e comitado."))
        roadmap.write_text(roadmap.read_text().replace("Em andamento", "Concluída"))
        self.call("record-delivery", "--ref", "entrega com remoção")


class JournalInventory(JournalFlow, unittest.TestCase):
    """End-to-end through the verifier CLI with observed writes and delivery."""

    def test_removal_before_stage_stage_and_commit_passes_check(self):
        (self.root / "a.txt").unlink()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.review()
        self.finish()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "remove")
        self.call("check")
        self.call("check", "--historical")

    def test_removal_after_review_is_still_detected(self):
        self.review()
        self.finish()
        (self.root / "a.txt").unlink()
        self.call("check", expected=1)

    def test_restoration_after_review_is_still_detected(self):
        (self.root / "a.txt").unlink()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.review()
        self.finish()
        (self.root / "a.txt").write_text("alpha\n")
        self.call("check", expected=1)

    def test_delivery_with_removal_then_commit_passes(self):
        self.earlier_for_delivery()
        (self.root / "a.txt").unlink()
        task, roadmap = self.delivery(changed=("a.txt",))
        self.deliver(task, roadmap)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "deliver with removal")
        self.call("check")
        self.call("check", "--historical")

    def test_delivery_with_rename_then_commit_passes(self):
        self.earlier_for_delivery()
        (self.root / "b.txt").rename(self.root / "c.txt")
        task, roadmap = self.delivery(changed=("b.txt", "c.txt"))
        self.deliver(task, roadmap)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "deliver with rename")
        self.call("check")
        self.call("check", "--historical")

    def test_delivery_removal_of_delivery_file_is_refused(self):
        self.earlier_for_delivery()
        task, roadmap = self.delivery()
        self.review()
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002",
                  "--delivery-file", task.relative_to(self.root).as_posix(),
                  "--delivery-file", roadmap.relative_to(self.root).as_posix())
        task.unlink()
        self.call("record-delivery", "--ref", "removed", expected=2)

    def test_file_created_and_removed_before_review_leaves_no_trace(self):
        (self.root / "n.txt").write_text("temporary\n")
        (self.root / "n.txt").unlink()
        self.review()
        self.finish()
        self.call("check")

    def test_file_created_reviewed_then_removed_after_review_is_detected(self):
        # Its removal after review is a real change of the target and must be revalidated.
        (self.root / "n.txt").write_text("temporary\n")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "n.txt")
        self.review()
        self.finish()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "add n")
        (self.root / "n.txt").unlink()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "remove after review")
        self.call("check", expected=1)


class LegacyJournal(unittest.TestCase):
    """Journals produced by the original verifier keep its semantics."""

    def test_legacy_removal_after_commit_still_fails_closed(self):
        # ST-04: real review, commit and check on a journal from the original verifier.
        case = AuditR1("test_historical_staged_removal_remains_valid")
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.legacy_journal()
        (case.root / "a.txt").unlink()
        case.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        case.review()
        case.finish()
        case.script = SCRIPT
        case.call("check")
        git(case.root, "add", "-A")
        git(case.root, "commit", "-q", "-m", "remove")
        out = case.call("check", expected=1)
        self.assertIn("worktree mudou", out)


class AuditR1(JournalFlow, unittest.TestCase):
    """Regressions reproduced by the independent audit (ST-01..04, SP-01..03)."""

    def reinit(self, prepare, commit=True):
        self.journal.unlink()
        prepare()
        if commit:
            git(self.root, "add", "-A")
            git(self.root, "commit", "-q", "-m", "fixture")
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                  "--profile", "light", "--criterion", "CA1:manual", "--ref", "plan")

    def tracked_ignored(self, name):
        def prepare():
            (self.root / ".gitignore").write_text("ignored.txt\n" + name + "\n")
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text("kept on disk\n")
            git(self.root, "add", "-f", name)
        self.reinit(prepare)

    def legacy_journal(self):
        self.script = original_verifier()
        self.journal.unlink()
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence",
                  "--criterion", "CA1:manual", "--ref", "plan")

    def untracked_must_fail(self, name):
        self.tracked_ignored(name)
        self.review()
        self.finish()
        self.call("check")
        git(self.root, "rm", "-q", "--cached", name)
        self.assertTrue((self.root / name).is_file())
        self.call("check", expected=1)
        git(self.root, "commit", "-q", "-m", "untrack")
        self.call("check", expected=1)

    def test_untracked_ignored_code_cannot_keep_g4(self):
        self.untracked_must_fail("vendor/code.py")  # ST-01

    def test_untracked_ignored_canonical_doc_cannot_keep_g4(self):
        self.untracked_must_fail("docs/roadmap.md")  # SP-01

    def test_index_only_file_at_init_removed_then_committed_passes(self):
        # ST-02: tracked only by the index at init, never committed.
        self.reinit(lambda: ((self.root / "staged.txt").write_text("staged\n"),
                             git(self.root, "add", "staged.txt")), commit=False)
        (self.root / "staged.txt").unlink()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "staged.txt")
        self.review()
        self.finish()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "remove staged")
        self.call("check")
        self.call("check", "--historical")

    def test_file_to_directory_rename_survives_commit(self):
        # SP-02: a.txt -> a.txt/inner.txt, unstaged during review.
        (self.root / "a.txt").unlink()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        (self.root / "a.txt").mkdir()
        (self.root / "a.txt/inner.txt").write_text("alpha\n")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt/inner.txt")
        self.review()
        self.finish()
        self.call("check")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "file to dir")
        self.call("check")
        (self.root / "a.txt/inner.txt").write_text("changed\n")
        self.call("check", expected=1)

    def test_directory_to_file_rename_survives_commit(self):
        # SP-02: d/x.txt -> d, unstaged during review.
        def prepare():
            (self.root / "d").mkdir()
            (self.root / "d/x.txt").write_text("x\n")
        self.reinit(prepare)
        (self.root / "d/x.txt").unlink()
        (self.root / "d").rmdir()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "d/x.txt")
        (self.root / "d").write_text("x\n")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "d")
        self.review()
        self.finish()
        self.call("check")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "dir to file")
        self.call("check")
        (self.root / "d").write_text("changed\n")
        self.call("check", expected=1)

    def test_historical_staged_removal_remains_valid(self):
        # ST-03/SP-03: journal written by the original verifier stays valid.
        self.legacy_journal()
        git(self.root, "rm", "-q", "a.txt")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", "a.txt")
        self.review()
        self.finish()
        git(self.root, "commit", "-q", "-m", "remove")
        self.script = SCRIPT
        self.call("check")
        self.call("check", "--historical")
        (self.root / "b.txt").write_text("changed\n")
        self.call("check", expected=1)

    def test_record_delivery_refuses_inventory_and_scope_changes(self):
        self.tracked_ignored("vendor/code.py")
        self.earlier_for_delivery()
        task, roadmap = self.delivery()
        self.review()
        self.finish(close=False)
        self.call("close", "ATENDIDO", "checked", "--task", "F001-T002",
                  "--delivery-file", task.relative_to(self.root).as_posix(),
                  "--delivery-file", roadmap.relative_to(self.root).as_posix())
        roadmap.write_text(roadmap.read_text().replace("Em andamento", "Concluída"))
        git(self.root, "rm", "-q", "--cached", "vendor/code.py")
        self.call("record-delivery", "--ref", "untracked", expected=2)
        git(self.root, "add", "-f", "vendor/code.py")
        (self.root / "extra.txt").write_text("out of scope\n")
        self.call("record-delivery", "--ref", "extra", expected=2)
        (self.root / "extra.txt").unlink()
        self.call("record-delivery", "--ref", "entrega")
        self.call("check")


class AuditR2(JournalFlow, unittest.TestCase):
    """SP-02 (R2): file <-> directory replacement must not depend on the Git index."""

    reinit = AuditR1.reinit

    def change(self, *paths, expected=0):
        return self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no",
                  *[x for path in paths for x in ("--path", path)], expected=expected)

    def to_directory(self, name):
        (self.root / name).unlink()
        (self.root / name).mkdir()
        (self.root / name / "inner.txt").write_text("alpha\n")

    def close_commit_and_tamper(self, tampered):
        self.review()
        self.finish()
        self.call("check")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "swap")
        self.call("check")
        self.call("check", "--historical")
        (self.root / tampered).write_text("changed\n")
        self.call("check", expected=1)

    def file_to_directory(self, stage):
        self.to_directory("a.txt")
        if stage:
            git(self.root, "add", "-A")
        self.change("a.txt", "a.txt/inner.txt")
        self.close_commit_and_tamper("a.txt/inner.txt")

    def test_file_to_directory_before_stage(self):
        self.file_to_directory(stage=False)

    def test_file_to_directory_after_stage(self):
        self.file_to_directory(stage=True)

    def test_untracked_baseline_file_to_directory(self):
        self.reinit(lambda: (self.root / "u.txt").write_text("draft\n"), commit=False)
        self.to_directory("u.txt")
        self.change("u.txt", "u.txt/inner.txt")
        self.close_commit_and_tamper("u.txt/inner.txt")

    def directory_to_file(self, stage):
        def prepare():
            (self.root / "d").mkdir()
            (self.root / "d/x.txt").write_text("x\n")
        self.reinit(prepare)
        (self.root / "d/x.txt").unlink()
        (self.root / "d").rmdir()
        (self.root / "d").write_text("x\n")
        if stage:
            git(self.root, "add", "-A")
        self.change("d/x.txt", "d")
        self.close_commit_and_tamper("d")

    def test_directory_to_file_before_stage(self):
        self.directory_to_file(stage=False)

    def test_directory_to_file_after_stage(self):
        self.directory_to_file(stage=True)

    def test_undeclared_file_inside_new_directory_is_refused(self):
        self.to_directory("a.txt")
        git(self.root, "add", "-A")
        self.change("a.txt")
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.assertIn("alterações não registradas", self.mark("review-start", expected=2))

    def test_submodule_in_place_of_file_is_refused(self):
        sha = subprocess.run(["git", "-C", str(self.root), "rev-parse", "HEAD"],
                             check=True, capture_output=True, text=True).stdout.strip()
        git(self.root, "rm", "-q", "a.txt")
        (self.root / "a.txt").mkdir()
        git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{sha},a.txt")
        self.assertIn("arquivo regular", self.change("a.txt", expected=2))

    def test_symlink_in_place_of_file_is_refused(self):
        (self.root / "a.txt").unlink()
        (self.root / "target").mkdir()
        (self.root / "a.txt").symlink_to("target", target_is_directory=True)
        git(self.root, "add", "-A")
        self.assertIn("arquivo regular", self.change("a.txt", expected=2))


class AuditR3(unittest.TestCase):
    """SP-04 (R3): a gitlink in any conflict stage must never be skipped as file -> directory."""

    setUp = FingerprintInventory.setUp
    fp = FingerprintInventory.fp

    def head(self):
        return subprocess.run(["git", "-C", str(self.root), "rev-parse", "HEAD"],
                              check=True, capture_output=True, text=True).stdout.strip()

    def conflict(self, *entries):
        """Replace a.txt in the index by (mode, stage) entries, with a directory on disk."""
        blob = subprocess.run(["git", "-C", str(self.root), "rev-parse", "HEAD:a.txt"],
                              check=True, capture_output=True, text=True).stdout.strip()
        git(self.root, "rm", "-q", "--cached", "a.txt")
        info = "".join(f"{mode} {self.head() if mode == '160000' else blob} {stage}\ta.txt\n"
                       for mode, stage in entries)
        subprocess.run(["git", "-C", str(self.root), "update-index", "--index-info"],
                       input=info, text=True, check=True, capture_output=True)
        (self.root / "a.txt").unlink()
        (self.root / "a.txt").mkdir()

    def test_conflict_with_file_and_gitlink_is_refused(self):
        self.conflict(("100644", 1), ("160000", 2))
        self.assertEqual(ce.index_modes(self.root, "a.txt"), {b"100644", b"160000"})
        self.assertFalse(ce.replaced_by_directory(self.root, "a.txt"))
        with self.assertRaisesRegex(ce.JournalError, "submódulo"):
            self.fp()

    def test_conflict_between_regular_files_is_replacement(self):
        self.conflict(("100644", 2), ("100755", 3))
        self.assertTrue(ce.replaced_by_directory(self.root, "a.txt"))

    def test_isolated_gitlink_is_not_replacement(self):
        self.conflict(("160000", 0))
        self.assertFalse(ce.replaced_by_directory(self.root, "a.txt"))

    def test_regular_file_is_replacement(self):
        self.assertTrue(ce.replaced_by_directory(self.root, "a.txt"))

    def test_empty_index_is_not_replacement(self):
        self.assertFalse(ce.replaced_by_directory(self.root, "u.txt"))


if __name__ == "__main__":
    unittest.main()
