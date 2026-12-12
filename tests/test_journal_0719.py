"""Journal command capture and closure, not proof of agent compliance."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_distribution import SKILLS

SCRIPT = SKILLS / "sdd-implement/scripts/check-execution.py"


class Journal(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "journal.jsonl"
        self.root = Path(temp.name) / "project"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "app.txt").write_text("initial")
        self.call("init", data={"criteria": [{"id": "CA1", "kind": "new"}], "ref": "plan"})

    def call(self, action, *args, data=None, expected=0):
        p = subprocess.run([sys.executable, str(SCRIPT), action, str(self.path), *args],
                           input=json.dumps(data) if data is not None else None,
                           text=True, capture_output=True, cwd=self.root)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def event(self, kind, expected=0, **kw):
        return self.call("event", data=dict(kind=kind, ref="fixture", **kw), expected=expected)

    def run_command(self, code=0):
        return self.call("run", "--", sys.executable, "-c",
                         f"print('fixture output'); raise SystemExit({code})", expected=code)

    def through_review(self):
        self.event("read", name="scaffolds")
        self.run_command()
        self.event("prepare")
        self.event("scaffold", environment=True)
        self.event("tdd")
        self.run_command(1)
        self.event("red", id="CA1")
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.run_command()
        self.event("green", id="CA1")
        self.event("read", name="revisao")
        self.event("review-start")
        self.review_result()

    def review_result(self, expected=0):
        self.event("review", axes=["Standards", "Spec"],
                   reports={"Standards": "report1", "Spec": "report2"}, blocking=False, expected=expected)

    def finish(self):
        self.event("read", name="verificacao")
        self.run_command()
        self.run_command()
        self.event("bootstrap")
        self.run_command()
        self.event("verify")
        self.event("handoff")

    def test_capture_and_close(self):
        self.through_review()
        self.finish()
        self.assertIn("JOURNAL CONSISTENTE", self.call("check"))
        self.assertIn("G4 ATENDIDO", self.call("close", "ATENDIDO", "workflow checked"))
        self.call("check")
        self.event("manual", id="CA1", expected=2)
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertEqual([r["exit"] for r in rows if r["type"] == "result"], [0, 1, 0, 0, 0, 0])
        self.assertIn("fixture output", (self.path.parent / "command-0001.log").read_text())

    def test_no_declared_exit_or_missing_receipt(self):
        self.event("tdd")
        self.event("red", id="CA1", exit=1, expected=2)
        self.event("red", id="CA1", expected=2)
        self.call("close", "ATENDIDO", "not done", expected=1)

    def test_failed_group_cannot_be_masked_by_cleanup(self):
        self.through_review()
        self.event("read", name="verificacao")
        self.run_command(7)
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("discard", "failed attempt")
        self.run_command()
        self.event("bootstrap")
        self.call("check", expected=1)

    def test_missing_reference_and_review_reports(self):
        self.event("scaffold", environment=True, expected=2)
        self.event("read", name="revisao")
        self.event("review", axes=["Standards", "Spec"], expected=2)
        self.event("review", axes=["Standards", "Spec"],
                   reports={"Standards": "same", "Spec": "same"}, blocking=False, expected=2)

    def test_log_changed(self):
        self.run_command(1)
        (self.path.parent / "command-0001.log").write_text("altered")
        self.call("check", expected=2)

    def test_interrupted_command(self):
        with self.path.open("a") as f:
            f.write(json.dumps({"type": "start", "seq": 1, "argv": ["test"], "cwd": "/"}) + "\n")
        self.call("check", expected=1)
        self.event("tdd", expected=2)

    def test_reopen_and_pending(self):
        self.through_review()
        self.finish()
        self.assertIn("G4 PENDENTE", self.call("close", "PENDENTE", "missing evidence", expected=1))
        self.call("reopen", "review found issue")
        self.call("check", expected=1)
        self.event("handoff")
        self.call("close", "ATENDIDO", "checked again")

    def test_bootstrap_before_reference_rejected(self):
        self.through_review()
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("check", expected=1)

    def test_launch_error_is_not_red(self):
        self.event("tdd")
        self.call("run", "--", str(self.path.parent / "missing-executable"), expected=127)
        self.event("red", id="CA1", expected=2)
        self.call("discard", "launch error")
        self.run_command(1)
        self.event("red", id="CA1")

    def test_review_target_changed_during_review(self):
        self.through_review()
        self.event("review-start")
        (self.root / "app.txt").write_text("changed after reviewer started")
        self.review_result(expected=2)
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_unreported_change_after_review_blocks_verification(self):
        self.through_review()
        (self.root / "app.txt").write_text("unreviewed")
        self.event("read", name="verificacao")
        self.run_command()
        self.event("bootstrap", expected=2)
        self.call("discard", "stale target")
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_untracked_change_after_handoff_blocks_close(self):
        self.through_review()
        self.finish()
        (self.root / "new.txt").write_text("not reviewed")
        self.call("check", expected=1)
        self.call("close", "ATENDIDO", "stale", expected=1)

    def test_change_during_verification_blocks_receipt(self):
        self.through_review()
        self.event("read", name="verificacao")
        self.call("run", "--", sys.executable, "-c",
                  "from pathlib import Path; Path('app.txt').write_text('changed')")
        self.event("bootstrap", expected=2)

    def test_ignored_file_not_part_of_target(self):
        (self.root / ".gitignore").write_text("cache/\n")
        self.through_review()
        (self.root / "cache").mkdir()
        (self.root / "cache" / "tmp").write_text("ignored")
        self.finish()
        self.call("close", "ATENDIDO", "checked")

    def test_regression_after_green(self):
        self.through_review()
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.run_command()
        self.event("green", id="CA1", expected=2)
        self.event("regression", ids=["CA1"])
        self.event("review-start")
        self.review_result()
        self.finish()

    def test_prepare_and_rejection_audit(self):
        self.event("read", name="scaffolds")
        self.run_command()
        self.event("prepare")
        self.event("scaffold", environment=True)
        self.event("tdd")
        self.event("red", id="CA1", expected=2)
        rows = [json.loads(line) for line in (self.path.parent / "rejections.jsonl").read_text().splitlines()]
        self.assertEqual(rows[-1]["action"], "event")
        self.assertIn("evento sem comandos capturados", rows[-1]["reason"])
        self.assertIn("at", rows[-1])
        self.assertIn("at", json.loads(self.path.read_text().splitlines()[0]))

    def test_agent_cannot_supply_fingerprint(self):
        self.through_review()
        self.event("review-start", target="a" * 64, expected=2)
        self.event("review-start")
        self.review_result()

    def test_scaffold_requires_preparation(self):
        self.event("read", name="scaffolds")
        self.event("scaffold", environment=True, expected=2)

    def test_regression_cannot_replace_initial_green(self):
        self.event("tdd")
        self.run_command()
        self.event("regression", ids=["CA1"], expected=2)

    def test_tracked_deletion_after_handoff(self):
        subprocess.run(["git", "add", "app.txt"], cwd=self.root, check=True)
        self.through_review()
        self.finish()
        (self.root / "app.txt").unlink()
        self.call("check", expected=1)

    def test_symlink_fails_closed(self):
        self.through_review()
        (self.root / "link").symlink_to(self.root / "app.txt")
        self.event("review-start", expected=2)

    def test_review_start_requires_regression_after_change(self):
        self.through_review()
        self.event("change", ids=["CA1"], material=True, environment=False)
        self.event("review-start", expected=2)

