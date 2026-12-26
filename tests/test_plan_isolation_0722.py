"""MEL-118/015/120: textual contracts only; agents need the real-session matrix."""
import unittest

from test_distribution import SKILLS


class Contracts(unittest.TestCase):
    def has(self, name, *terms):
        body = (SKILLS / name).read_text()
        for term in terms:
            with self.subTest(file=name, term=term):
                self.assertIn(term, body)

    def test_scaffold_plan_is_derived_from_the_build(self):
        self.has("sdd-plan-task/references/planejar.md", "entradas exigidas pelo build", "configuração de cada ferramenta",
                 "formatação, lint, tipos, testes e build", "N/A justificado", "zero testes não passe como sucesso",
                 "arquivos de teste")
        self.has("sdd-plan-task/templates/plan.md", "Matriz de qualidade por aplicação")

    def test_isolation_starts_at_first_red(self):
        self.has("sdd-setup/references/ambiente.md", "desde o primeiro comando da tarefa, inclusive o Red",
                 "tags de imagem", "volume já inicializado")
        self.has("sdd-implement/references/scaffolds.md", "Antes do handoff", "liste os projetos Compose")

    def test_credentials(self):
        self.has("sdd-setup/references/preparacao.md", "`.env`", "`!.env.example`")
        self.has("sdd-implement/references/evidencias.md", "credenciais descartáveis", "argumentos de processo",
                 "antes de entregar log a revisor", "não edite nem apague o log", "troque a credencial")


if __name__ == "__main__":
    unittest.main()
