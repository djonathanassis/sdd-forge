"""Exercise evidence order, not LLM compliance."""
import json
import subprocess
import sys
import unittest
import test_distribution as baseline
from test_distribution import SKILLS

SCRIPT = SKILLS / "sdd-implement/scripts/check-execution.py"


def event(kind, **kw):
    return dict(kind=kind, ref="fixture evidence", **kw)


def fixture():
    return dict(criteria=[dict(id="CA1", kind="new")], events=[
        event("plan"), event("scaffold", environment=True), event("tdd"),
        event("red", id="CA1", exit=1),
        event("change", ids=["CA1"], material=True, environment=False),
        event("green", id="CA1", exit=0), event("review", axes=["Standards", "Spec"]),
        event("bootstrap", exit=0), event("verify", exit=0), event("handoff")])


class Execution(unittest.TestCase):
    def run_record(self, record, expected):
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(record),
                           text=True, capture_output=True)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def test_valid(self):
        self.assertIn("REGISTRO CONSISTENTE", self.run_record(fixture(), 0))

    def test_missing_steps(self):
        for kind in ("plan", "tdd", "red", "green", "review", "bootstrap", "verify", "handoff"):
            with self.subTest(kind=kind):
                f = fixture()
                f["events"] = [e for e in f["events"] if e["kind"] != kind]
                self.run_record(f, 1)

    def test_test_after_code(self):
        f = fixture()
        f["events"][3], f["events"][4] = f["events"][4], f["events"][3]
        self.run_record(f, 1)

    def test_material_delta_requires_review_and_bootstrap(self):
        f = fixture()
        f["events"].insert(8, event("change", ids=[], material=True, environment=True))
        self.run_record(f, 1)
        f["events"][9:9] = [event("review", axes=["Standards", "Spec"]), event("bootstrap", exit=0)]
        self.run_record(f, 0)

    def test_regression_and_manual(self):
        f = dict(criteria=[dict(id="R", kind="regression"), dict(id="M", kind="manual")],
                 events=[event("plan"), event("tdd"), event("green", id="R", exit=0),
                         event("manual", id="M"), event("review", axes=["Standards", "Spec"]),
                         event("verify", exit=0), event("handoff")])
        self.run_record(f, 0)

    def test_invalid_or_unapproved(self):
        f = fixture()
        f["events"][2] = event("tdd-manual")
        self.run_record(f, 1)
        f = fixture()
        f["events"][6]["axes"] = ["Spec"]
        self.run_record(f, 1)
        f = fixture()
        f["events"][8]["exit"] = True
        self.run_record(f, 1)
        self.run_record({}, 2)


class InstallPreparation(unittest.TestCase):
    setUp = baseline.Distribution.setUp
    run_cmd = baseline.Distribution.run_cmd
    install = baseline.Distribution.install
    doctor = baseline.Distribution.doctor
    installed = baseline.Distribution.installed
    plugin = baseline.Distribution.plugin

    def test_namespaced_origin_warning_is_not_install_failure(self):
        self.install()
        self.plugin('mattpocock-skills@market', 'tdd', version='1')
        p = self.installed() / 'tdd'
        p.mkdir()
        (p / 'SKILL.md').write_text('---\nname: tdd\n---\nlocal')
        out = self.install()
        self.assertIn('namespace distinto', out)
        self.assertIn('avisos de preparação/origem', out)
        self.doctor('claude-code', '--core-only', expected=2)

    def test_fresh_project_preparation_is_not_install_failure(self):
        (self.project / "AGENTS.md").unlink()
        out = self.install()
        self.assertIn("avisos de preparação/origem", out)
        self.doctor("claude-code", "--core-only", expected=2)
        self.assertIn("Conflito preservado", self.install_after_conflict())

    def install_after_conflict(self):
        p = self.installed() / "sdd-workflow/SKILL.md"
        p.write_text(p.read_text() + "\nlocal edit\n")
        return self.install(expected=2)
