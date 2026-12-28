"""Typed journal interface uses the existing schema 3 and validation engine."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_inventory_baseline_0721 import open_earlier, regularize_earlier

SCRIPT = Path(__file__).resolve().parents[1] / "skills/sdd-implement/scripts/check-execution.py"


class TypedJournal(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "journal.jsonl"
        self.root = Path(temp.name) / "project"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "app.txt").write_text("initial")

    def call(self, action, *args, expected=0, data=None):
        regularize_earlier(self.root, self.path, action, args)
        result = subprocess.run([sys.executable, str(SCRIPT), action, str(self.path), *args],
                                cwd=self.root, capture_output=True, text=True,
                                input=json.dumps(data) if data is not None else None)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def init(self):
        open_earlier(self.root, self.path, "--criterion", "CA1:new", "--criterion", "CA2:manual", "--ref", "plan")

    def mark(self, action, *args, expected=0):
        return self.call(action, "--ref", "fixture", *args, expected=expected)

    def captured(self, action, code, *args):
        self.call(action, "--ref", "fixture", *args, "--", sys.executable, "-c",
                  f"raise SystemExit({code})", expected=code)

    def test_typed_complete_journal_and_history(self):
        self.init()
        self.mark("read", "--name", "scaffolds")
        self.mark("scaffold", "--environment", "no")
        self.mark("tdd")
        self.mark("test-write", "--ca", "CA1")
        self.captured("red", 1, "--ca", "CA1")
        (self.root / "app.txt").write_text("implemented")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no")
        self.captured("green", 0, "--ca", "CA1")
        self.mark("manual", "--ca", "CA2")
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        self.call("review-pass", "--standards", "report1", "--spec", "report2", "--ref", "checked")
        self.mark("read", "--name", "verificacao")
        self.captured("verify", 0)
        self.mark("handoff")
        self.call("check")
        self.call("close", "ATENDIDO", "workflow checked")
        self.call("check", "--historical")
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertEqual(rows[0]["schema"], 3)
        self.assertEqual([r["exit"] for r in rows if r["type"] == "result"], [1, 0, 0])

    def test_invalid_transition_preserves_journal(self):
        self.init()
        before = self.path.read_bytes()
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", expected=2)
        self.assertEqual(self.path.read_bytes(), before)
        self.mark("handoff", expected=2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_init_and_manual_inputs(self):
        self.call("init", "--ref", "plan", expected=2)
        self.call("init", "--criterion", "CA1:wrong", "--ref", "plan", expected=2)
        self.call("init", "--criterion", "CA1:new", "--criterion", "CA1:manual", "--ref", "plan", expected=2)
        self.assertFalse(self.path.exists())
        self.init()
        before = self.path.read_bytes()
        self.mark("manual", "--ca", "CA1,CA2", expected=2)
        self.mark("test-write", "--ca", "CA1,", expected=2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_legacy_init_and_events_still_work(self):
        open_earlier(self.root, self.path, data={"criteria": [{"id": "CA1", "kind": "new"}], "ref": "plan"})
        self.call("event", data={"kind": "tdd", "ref": "legacy"})
        self.mark("test-write", "--ca", "CA1")
        self.captured("red", 1, "--ca", "CA1")
        self.mark("red-reject", "--ca", "CA1")
        rows = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertEqual(rows[-1]["event"], {"kind": "red-reject", "ref": "fixture", "ids": ["CA1"]})


if __name__ == "__main__":
    unittest.main()
