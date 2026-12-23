# Aplicações e AGENTS.md hierárquico

Contrato de `apps/`. Leia somente quando o projeto declarar aplicações, for Greenfield ou o usuário pedir.

## Layout

- Greenfield: toda aplicação fica em `apps/<nome>/`, na raiz do repositório, mesmo com uma só aplicação. Nomes vêm do HLD aprovado; não exija backend, frontend ou agents nem imponha microserviços.
- Brownfield: preserve a estrutura. Detecte aplicações por arquivos de dependências (`package.json`, `composer.json`, `pom.xml`, `pyproject.toml`, `go.mod` etc.) onde estiverem. Não mova código, não exija `apps/`; reorganizar exige aprovação própria.
- Greenfield vazio: use a stack do HLD. Sem HLD e sem arquivos de dependências, pergunte; não invente stack, versão ou comando.

## Declaração

O AGENTS.md raiz declara as aplicações em seção própria, que o `sdd-doctor` lê:

```
## Aplicações

Modo: Greenfield|Brownfield

- `apps/<nome>` — responsabilidade em uma linha
```

O HLD é a fonte da lista; atualize a seção quando decisão arquitetural aprovada mudar as aplicações.

## Divisão de conteúdo

- AGENTS.md raiz (dono): SDD, perfil, gates G0–G4, Git, TDD/Ponytail, revisões, journals, regras compartilhadas, Docker/Compose global.
- `apps/<nome>/AGENTS.md` (dono): linguagem, framework e versões, arquitetura interna, convenções, comandos de build/teste/lint, ferramentas de qualidade, restrições e skills da stack. Só o que foi detectado ou aprovado.
- O local complementa o global e não redefine nem relaxa gates, perfil, Git ou journals. Cada informação tem um dono; o outro arquivo aponta, sem copiar.
- Brownfield: AGENTS.md existente é preservado; mudanças só por diff aprovado.

## Carregamento por agente

Fonte: documentação oficial (Context7, 2026-12-22), não execução. Confirme na versão instalada; comportamento por versão pode mudar.

- Claude Code: lê `AGENTS.md` da raiz e acima na partida; o de subdiretório é carregado ao ler arquivo ali, se esse subdiretório não tiver `CLAUDE.md`. Se existir `CLAUDE.md` na raiz ou acima, o `AGENTS.md` deixa de ser lido: use `CLAUDE.md` com `@AGENTS.md` na raiz. Não crie `CLAUDE.md` por aplicação (impediria o carregamento do `AGENTS.md` dela).
- OpenCode (v2): `AGENTS.md` aninhado é carregado quando a área é lida; sem `AGENTS.md` no diretório, usa `CLAUDE.md`. Versões v1 podem parar no primeiro arquivo encontrado.
- Codex: carrega `AGENTS.md` da raiz do repositório até o diretório de trabalho; apps abaixo dele não são garantidos. Por isso `sdd-plan-task` e a implementação leem explicitamente o `AGENTS.md` de cada aplicação afetada.
- O doctor comprova apenas layout e referências. Carregamento efetivo é NÃO VERIFICADO até observação na sessão.

## Tarefas

Spec e tasks registram as aplicações afetadas (caminhos). Plano e implementação leem o AGENTS.md raiz e o de cada aplicação afetada antes de editar; tarefa multi-aplicação lê todos.
