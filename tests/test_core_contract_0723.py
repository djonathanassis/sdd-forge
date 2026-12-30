"""v0.7.23 I4: contract of the five files every implementation loads.

The wording may change. What may not: a critical control, a documented command the verifier refuses, a citation that
leads nowhere, or the mandatory reading growing back.
"""
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_distribution import SKILLS

WORKFLOW, IMPLEMENT = "sdd-workflow/SKILL.md", "sdd-implement/SKILL.md"
EVIDENCE, REVIEW, VERIFY = (f"sdd-implement/references/{n}.md" for n in ("evidencias", "revisao", "verificacao"))
CORE = (WORKFLOW, IMPLEMENT, EVIDENCE, REVIEW, VERIFY)
LIMIT = 84_000  # bytes; it was 119,837 in v0.7.22

# owner file, control, terms that must appear in this order inside one paragraph, list item or table row
CONTROLS = (
    (WORKFLOW, "silence is not approval", "aprovação explícita.*silêncio não é aprovação"),
    (WORKFLOW, "criteria and plan before code", "Não implemente código antes.*critérios.*plano"),
    (WORKFLOW, "Ponytail and Untangle by default", "Ponytail é obrigatório.*untangle-codebase.*core-only"),
    (WORKFLOW, "Standard/Strict approvals stay", "Não dispense aprovação.*Standard/Strict"),
    (WORKFLOW, "never the application runtime on the host", "Runtime da aplicação nunca roda no host"),
    (WORKFLOW, "Brownfield analysis before G0", "Antes de fechar G0.*análise estrutural obrigatória"),
    (WORKFLOW, "Strict for money, auth and data", "Strict para dinheiro.*autenticação.*dados sensíveis.*migração destrutiva"),
    (WORKFLOW, "Strict is never lowered", "nunca rebaixe Strict"),
    (WORKFLOW, "shared decisions first", "resolvidas na fonte dona.*antes de fechar G1.*brief, HLD/LLD e roadmap aprovados antes do PRD/spec"),
    (WORKFLOW, "one eligible feature and task", "confirme funcionalidade elegível, ID, escopo"),
    (WORKFLOW, "plan only the next task", "planeje só a próxima tarefa elegível.*Ondas não autorizam paralelismo"),
    (WORKFLOW, "architecture before the roadmap", "Produto novo, mesmo com um único MVP.*arquitetura.*sdd-roadmap.*primeira spec"),
    (WORKFLOW, "Light criteria before init", "G0; cada CA com ID estável, categoria.*prova prevista.*antes do init"),
    (WORKFLOW, "Light keeps the process", "todos os perfis.*Light.*não dispensa a skill, o journal, o Ponytail.*TDD ou revisão"),
    (WORKFLOW, "reading is not invoking", "Ler SKILL.md.*não equivale a invocá-la"),
    (WORKFLOW, "G2 needs independence", "confirmação independente de Major/Blocker"),
    (WORKFLOW, "G2 before the Strict breakdown", r"\| G2 .*obrigatório e vigente antes da decomposição Strict"),
    (WORKFLOW, "Strict plan approved", r"\| G3 .*plano na revisão atual explicitamente aprovado antes de codificar"),
    (WORKFLOW, "G4 without open proof", r"\| G4 .*sem bloqueio ou verificação obrigatória pendente"),
    (WORKFLOW, "partial approval", "Aprovação parcial não libera decisão omitida"),
    (WORKFLOW, "generic answers are not Git", "`continue`, `prosseguir`, `ok` ou silêncio não autorizam commit"),
    (WORKFLOW, "push, PR and merge apart", "Push, publicação de PR e merge sempre dependem de autorização específica"),
    (WORKFLOW, "close needs evidence", "ATENDIDO só com evidências válidas.*sem reconstruir Red, aprovação ou revisão"),
    (WORKFLOW, "blocked rounds are reported", "cada rodada BLOCKED.*nunca conta como PASS"),
    (WORKFLOW, "no G4, no commit", "Sem G4 ATENDIDO, não solicite commit nem avance"),
    (WORKFLOW, "crossed input classes in the plan", "Cruze classes literalmente nomeadas.*não pelo custo"),
    (IMPLEMENT, "no journal, no implementation", "Sem journal não há implementação.*sem close não há tarefa Concluída"),
    (IMPLEMENT, "test before code", "Só então escreva: teste e depois código"),
    (IMPLEMENT, "Strict preconditions", r"\*\*Strict:\*\*.*explicitamente aprovado.*G1/G2/G3"),
    (IMPLEMENT, "no faked skill or reviewer", "não simule skill, revisão independente ou testes"),
    (IMPLEMENT, "no fallback to the host", "não rodam no host.*sem fallback nativo"),
    (IMPLEMENT, "volumes are kept", "`down -v`, prune.*exigem autorização específica"),
    (IMPLEMENT, "no fabricated Red", "não remova código funcional, não fabrique falha"),
    (IMPLEMENT, "criteria are not bent", "Não edite critérios nem plano para justificar código"),
    (IMPLEMENT, "only the workflow sets G4", "Só o workflow registra G4"),
    (IMPLEMENT, "generic answers are not Git", "`continue`, `prosseguir`, `ok` ou silêncio não são autorização Git"),
    (IMPLEMENT, "exact staged list", "git diff --cached --name-only --no-renames.*interrompe e exige nova autorização"),
    (EVIDENCE, "records are not rewritten", "Não edite, apague nem migre journals.*não reconstrua evidência"),
    (EVIDENCE, "secrets stay out", "credenciais descartáveis.*não em argumento de processo, URL impressa ou `--ref`"),
    (EVIDENCE, "leaked log is kept", "não edite nem apague o log.*troque a credencial"),
    (EVIDENCE, "missing Ponytail stops the work", "Skill indisponível.*pause a implementação.*sem rebaixar o perfil"),
    (EVIDENCE, "a hook is not an invocation", "hook isolado ou leitura de SKILL.md não comprova invocação"),
    (EVIDENCE, "Ponytail is no excuse", "não use simplificação para omitir TDD aplicável, revisão de código"),
    (EVIDENCE, "first Red is mandatory", "Red → change → Green é obrigatório para CA `new`"),
    (EVIDENCE, "Red marker declared before", "Antes de executar, declare `--failure-kind.*não copiado de uma falha"),
    (EVIDENCE, "existing work is never undone", "nunca desfaça, restaure, remova.*`git stash`.*pergunte como seguir"),
    (EVIDENCE, "weakened tests are shown", "inclua os avisos nos pedidos dos dois revisores"),
    (EVIDENCE, "unproven report blocks Strict", "`unproven-review`, que bloqueia handoff e close"),
    (EVIDENCE, "manual close is exceptional", "`close-manual.*exige autorização explícita e evidência equivalente"),
    (REVIEW, "two fresh reviewers", "dois subagentes distintos, novos e de contexto fresco, um por eixo"),
    (REVIEW, "read-only reviewers", "revisores somente leitura"),
    (REVIEW, "axes do not talk", "nenhum parecer, parcial ou final, de um eixo compartilhado"),
    (REVIEW, "wait for both", "aguardar ambos.*nenhuma edição do alvo.*verify, handoff ou G4"),
    (REVIEW, "neutral request", "Não envie histórico do implementador.*veredito desejado"),
    (REVIEW, "bad evidence is not hidden", "Não esconda evidência desfavorável"),
    (REVIEW, "verdict by the reviewer", "não escreva o veredito pelo revisor"),
    (REVIEW, "any delta needs a new round", "Delta depois do review-start.*exige nova rodada independente, com os dois eixos"),
    (REVIEW, "missing case blocks", "Caso obrigatório sem prova é bloqueio, não sugestão"),
    (REVIEW, "origin before dispatch", "Origem antes do despacho.*não despache"),
    (VERIFY, "requirement to proof", "requisito original → CA → cenário/prova e resultado real"),
    (VERIFY, "zero tests is not a suite", "Zero testes, testes ignorados.*não equivalem a suíte completa"),
    (VERIFY, "native run does not count", "Execução nativa não cumpre a política"),
    (VERIFY, "clean first run repeated", "repita a primeira execução limpa completa.*teste focalizado não substitui"),
    (VERIFY, "final run is not the preflight", "não reutilize preflight como verify"),
    (VERIFY, "no masked failure", r"sem `\|\| true`.*cleanup que mascare"),
    (VERIFY, "exit is not proof", "recibo não comprova o requisito, mesmo com exit 0"),
    (VERIFY, "approved plan is not rewritten", "Não reescreva plano aprovado"),
)


def blocks(text):
    """Paragraphs, list items and table rows, so that terms of different rules do not add up to a control."""
    return [re.sub(r"\s+", " ", block) for block in re.split(r"\n(?=\s*(?:[-*|]|\d+\.) |\s*\n)", text)]


def missing(texts):
    return [f"{name}: {control}" for name, control, terms in CONTROLS
            if not any(re.search(terms, block) for block in blocks(texts[name]))]


class CoreContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {name: (SKILLS / name).read_text() for name in CORE}

    def test_every_control_has_its_owner(self):
        self.assertEqual([], missing(self.texts))

    def test_removing_any_control_is_noticed(self):
        for name, control, terms in CONTROLS:
            with self.subTest(control=control):
                kept = "\n\n".join(b for b in blocks(self.texts[name]) if not re.search(terms, b))
                self.assertIn(f"{name}: {control}", missing({**self.texts, name: kept}))

    def test_mandatory_reading_stays_short(self):
        total = sum(len(text.encode()) for text in self.texts.values())
        self.assertLessEqual(total, LIMIT, "move the rare case to a reference read on demand, or cut a repetition")

    def test_documented_commands_are_accepted(self):
        """The real parser reads each example; the missing journal folder stops it before anything is written or run."""
        lines = []
        for name in (*CORE, "sdd-implement/references/evidencias-casos.md"):
            text = (SKILLS / name).read_text()
            fenced = "\n".join(re.findall(r"(?ms)^(?:~~~|```)(?:sh|bash)\n(.*?)^(?:~~~|```)", text)).replace("\\\n", " ")
            lines += [line for line in fenced.splitlines() if line.lstrip().startswith('python3 "$S"')]
            lines += re.findall(r'`(python3 "\$S" [^`]+)`', text)
        self.assertGreater(len(lines), 25)
        with tempfile.TemporaryDirectory() as temp:
            script = SKILLS / "sdd-implement/scripts/check-execution.py"
            for line in sorted(set(lines)):
                if "<" in line or "CAMINHO" in line or "active" in line:
                    continue
                with self.subTest(command=line):
                    argv = shlex.split(line.replace('"$S"', shlex.quote(str(script))).replace('"$J"', temp + "/none/journal.jsonl"), comments=True)
                    argv[0] = sys.executable
                    p = subprocess.run(argv, cwd=temp, capture_output=True, text=True)
                    self.assertNotIn("usage:", p.stderr, p.stderr)
                    self.assertFalse((Path(temp) / "none").exists())

    def test_citations_lead_somewhere(self):
        for name in CORE:
            for cited in set(re.findall(r"`(references/[\w-]+\.md|templates/[\w-]+\.md|scripts/[\w-]+\.py)`", self.texts[name])):
                with self.subTest(file=name, cited=cited):
                    self.assertTrue((SKILLS / name.split("/")[0] / cited).is_file())
        cases = re.findall(r"(?m)^#+ (.+)$", (SKILLS / "sdd-implement/references/evidencias-casos.md").read_text())
        table = self.texts[EVIDENCE].split("| Situação | Seção |", 1)[1].split("\n\n", 1)[0]
        for row in table.splitlines()[2:]:
            for section in row.strip("| ").rsplit("|", 1)[1].split(";"):
                section = section.strip().removesuffix(": casos")
                with self.subTest(section=section):
                    self.assertTrue(any(title.startswith(section) for title in cases))


if __name__ == "__main__":
    unittest.main()
