"""D6: a file that becomes ignored during the task leaves the inventory only if its bytes are unchanged."""
import json
import os
import shutil
import unittest

from test_inventory_baseline_0721 import JournalFlow, SKILLS, git

SECRET = "TOKEN=valor-sentinela\n"


class Ignored(JournalFlow, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.env = self.root / "conf/.env"
        self.env.parent.mkdir()
        self.env.write_text(SECRET)
        self.journal.unlink()
        self.call("init", "--observe-writes", "--review-verdicts", "--target-evidence", "--integrations", "core-only",
                  "--profile", "light", "--criterion", "CA1:manual", "--ref", "plan")

    def ignore(self):
        (self.root / ".gitignore").write_text("ignored.txt\n.env\n")
        self.mark("change", "--ca", "CA1", "--material", "yes", "--environment", "no", "--path", ".gitignore")

    def transition(self, expected=0):
        return self.mark("ignored", "--path", "conf/.env", expected=expected)

    def test_unchanged_file_leaves_the_inventory_and_the_task_closes(self):
        self.ignore()
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        out = self.mark("review-start", expected=2)
        self.assertIn("conf/.env", out)
        self.assertIn("ignored --path", out)
        self.transition()
        self.review()
        self.finish()
        self.assertIn('"ignored_files"', self.call("report"))
        for path in self.state.glob("*.*"):
            self.assertNotIn("valor-sentinela", path.read_text(errors="replace"), path.name)

    def refused(self, reason):
        before = self.journal.read_bytes()
        out = self.transition(expected=2)
        self.assertIn(reason, out)
        self.assertNotIn("valor-sentinela", out)
        self.assertEqual(before, self.journal.read_bytes())

    def test_anything_but_the_same_ignored_file_is_refused(self):
        self.refused("não está ignorado")
        self.ignore()
        original = self.env.stat().st_mode
        self.env.write_text("TOKEN=outro\n")
        self.refused("conteúdo ou permissão mudou")
        self.env.write_text(SECRET)
        self.env.chmod(0o755)
        self.refused("conteúdo ou permissão mudou")
        self.env.chmod(original)
        self.env.unlink()
        self.refused("removido ou substituído por diretório")
        self.env.mkdir()
        self.refused("removido ou substituído por diretório")
        self.env.rmdir()
        outside = self.state / "fora"
        outside.mkdir()
        for target in (outside / ".env", self.root / "conf/copia"):  # same bytes, still a link
            target.write_text(SECRET)
            self.env.symlink_to(target)
            self.refused("ENTRADA INVÁLIDA")
            self.env.unlink()
        self.env.parent.rename(self.state / "conf-real")
        (self.state / "conf-real/.env").write_text(SECRET)
        self.env.parent.symlink_to(self.state / "conf-real")
        self.refused("ENTRADA INVÁLIDA")
        self.env.parent.unlink()
        self.env.parent.mkdir()
        self.env.write_text(SECRET)
        self.env.chmod(original)
        git(self.root, "add", "-f", "conf/.env")
        self.refused("ainda rastreado")
        git(self.root, "rm", "-q", "--cached", "conf/.env")
        self.transition()
        self.refused("fora do inventário deste journal")

    def test_absence_from_git_listing_is_not_an_ignore_rule(self):
        git(self.root, "init", "-q", "conf")  # nested repository: Git stops listing its files
        self.refused("não está ignorado")
        shutil.rmtree(self.root / "conf/.git")
        if os.geteuid():  # root reads anything
            self.addCleanup(self.env.parent.chmod, 0o755)
            self.env.parent.chmod(0o311)
            self.refused("não está ignorado")

    def test_open_round_journal_without_target_evidence_and_partial_list_are_refused(self):
        self.mark("manual", "--ca", "CA1")
        self.mark("read", "--name", "revisao")
        self.mark("review-start")
        (self.root / ".gitignore").write_text("ignored.txt\n.env\n")
        self.refused("rodada de revisão aberta")
        before = self.journal.read_bytes()
        self.mark("ignored", "--path", "conf/.env", "--path", "a.txt", expected=2)
        self.assertEqual(before, self.journal.read_bytes())
        self.journal.unlink()
        self.earlier("--observe-writes", "--criterion", "CA1:manual", "--ref", "plan")
        self.refused("--target-evidence")

    def test_forged_transition_does_not_replay(self):
        self.ignore()
        self.call("event", data={"kind": "ignored", "ref": "x", "write_ignored": {"conf/.env": "0" * 64}}, expected=2)
        row = {"type": "event", "event": {"kind": "ignored", "ref": "x", "write_ignored": {"conf/.env": "0" * 64}}}
        with self.journal.open("a") as stream:
            stream.write(json.dumps(row) + "\n")
        self.assertIn("arquivo inalterado do inventário", self.call("check", expected=2))

    def test_contract_tells_when_and_how(self):
        text = "".join(p.read_text() for p in sorted((SKILLS / "sdd-implement/references").glob("evidencias*.md")))
        self.assertIn("ignored --path", text)
        self.assertIn("deixa de ser vigiado", text)


if __name__ == "__main__":
    unittest.main()
