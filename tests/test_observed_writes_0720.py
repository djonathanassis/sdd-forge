"""Content observation prevents no-op declarations; it does not prove semantics."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_inventory_baseline_0721 import open_earlier, regularize_earlier

SCRIPT = Path(__file__).resolve().parents[1] / "skills/sdd-implement/scripts/check-execution.py"


class ObservedWrites(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name)
        self.journal = self.state / "journal.jsonl"
        self.root = self.state / "project"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "app.php").write_text("original")
        (self.root / "test.php").write_text("original test")
        (self.root / ".gitignore").write_text("ignored.txt\n")
        open_earlier(self.root, self.journal, "--observe-writes", "--criterion", "CA1:new", "--ref", "plan")
        self.mark("tdd")

    def call(self, action, *args, expected=0, data=None):
        regularize_earlier(self.root, self.journal, action, args)
        p = subprocess.run([sys.executable, str(SCRIPT), action, str(self.journal), *args],
                           cwd=self.root, text=True, capture_output=True,
                           input=json.dumps(data) if data is not None else None)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def mark(self, action, *args, expected=0):
        return self.call(action, "--ref", "fixture", *args, expected=expected)

    def record_test_write(self, path="test.php", expected=0):
        return self.mark("test-write", "--ca", "CA1", "--path", path, expected=expected)

    def change(self, expected=0):
        return self.mark("change", "--ca", "CA1", "--material", "yes",
                         "--environment", "no", "--path", "app.php", expected=expected)

    def command(self, action, exit_code):
        self.call(action, "--ca", "CA1", "--ref", action, "--", sys.executable, "-c",
                  f"raise SystemExit({exit_code})", expected=exit_code)

    def test_missing_and_unchanged_test_cannot_be_recorded(self):
        before = self.journal.read_bytes()
        self.assertIn("nenhuma alteração", self.record_test_write("not-written.php", expected=2))
        self.assertIn("nenhuma alteração", self.record_test_write(expected=2))
        (self.root / "unrelated.md").write_text("changed elsewhere")
        self.record_test_write(expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        (self.root / "test.php").write_text("new assertion")
        self.record_test_write()
        before = self.journal.read_bytes()
        self.record_test_write(expected=2)
        self.assertEqual(before, self.journal.read_bytes())

    def test_noop_implementation_after_red_and_valid_completion(self):
        (self.root / "test.php").write_text("new assertion")
        self.record_test_write()
        self.command("red", 1)
        before = self.journal.read_bytes()
        self.assertIn("nenhuma alteração", self.change(expected=2))
        self.assertEqual(before, self.journal.read_bytes())
        (self.root / "app.php").write_text("implemented")
        self.change()
        self.command("green", 0)
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        self.call("review-pass", "--standards", "r1", "--spec", "r2", "--ref", "checked")
        self.mark("read", "--name", "verificacao")
        self.call("verify", "--ref", "suite", "--", sys.executable, "-c", "pass")
        self.mark("handoff")
        self.call("close", "ATENDIDO", "checked")
        self.call("check", "--historical")
        r = json.loads(self.call("report"))
        self.assertEqual(r["writes"], {"mode": "observed-content", "observed_events": 2})

    def test_no_legacy_bypass_or_declared_metadata(self):
        (self.root / "test.php").write_text("new assertion")
        event = {"kind": "test-write", "ids": ["CA1"], "ref": "fixture"}
        self.call("event", expected=2, data=event)
        self.call("event", expected=2, data=dict(event, write_delta={"test.php": {"before": None, "after": "a"*64}}))
        self.mark("test-write", "--ca", "CA1", expected=2)
        self.record_test_write()

    def test_invalid_ignored_and_symlink_paths(self):
        (self.root / "ignored.txt").write_text("ignored")
        (self.state / "outside").write_text("outside")
        (self.root / "link.php").symlink_to(self.state / "outside")
        for path in ("../outside", "/tmp/anything", ".git/config", "./test.php", "ignored.txt", "link.php"):
            with self.subTest(path=path):
                self.record_test_write(path, expected=2)

    def test_scaffold_checkpoint_does_not_count_generated_test_as_new_write(self):
        self.mark("read", "--name", "scaffolds")
        (self.root / "test.php").write_text("generated")
        self.mark("scaffold", "--environment", "no")
        self.record_test_write(expected=2)
        (self.root / "test.php").write_text("real new assertion")
        self.record_test_write()

    def test_historical_chain_rejects_inconsistent_delta(self):
        (self.root / "test.php").write_text("new assertion")
        self.record_test_write()
        rows = [json.loads(line) for line in self.journal.read_text().splitlines()]
        rows[-1]["event"]["write_delta"]["test.php"]["before"] = "a" * 64
        self.journal.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.assertIn("cadeia de escrita inválida", self.call("check", expected=2))


if __name__ == "__main__":
    unittest.main()
