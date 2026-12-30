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
- `apps/<nome>/AGENTS.md` (dono): linguagem, framework e versões, arquitetura interna, convenções, comandos de build/teste/lint, ferramentas de qualidade, restrições, skills da stack e recomendações recusadas (recomendacoes.md). Só o que foi detectado ou aprovado.
- O local complementa o global e não redefine nem relaxa gates, perfil, Git ou journals. Cada informação tem um dono; o outro arquivo aponta, sem copiar.
- Brownfield: AGENTS.md existente é preservado; mudanças só por diff aprovado.

## Carregamento por agente

Fonte: documentação oficial (Context7, 2026-12-22); Claude Code observado em execução real (2.1.356, VALIDATION.md, MEL-114). Confirme na versão instalada; comportamento por versão pode mudar.

- Claude Code: não lê `AGENTS.md` por conta própria, nem na raiz nem em subdiretório. Use `CLAUDE.md` com `@AGENTS.md` na raiz e `apps/<nome>/CLAUDE.md` com `@AGENTS.md` em cada aplicação; o local é carregado ao ler arquivo da aplicação. O ponteiro contém só a importação; conteúdo fica no `AGENTS.md`. Em Brownfield com `CLAUDE.md` próprio, proponha acrescentar a linha `@AGENTS.md` por diff aprovado. Observado em 2.1.356: pasta não confiável não carregou instruções de projeto.
- OpenCode (v2): `AGENTS.md` aninhado é carregado quando a área é lida; sem `AGENTS.md` no diretório, usa `CLAUDE.md`, logo o ponteiro não duplica conteúdo. Versões v1 podem parar no primeiro arquivo encontrado.
- Codex: carrega `AGENTS.md` da raiz do repositório até o diretório de trabalho; apps abaixo dele não são garantidos. Por isso `sdd-plan-task` e a implementação leem explicitamente o `AGENTS.md` de cada aplicação afetada.
- O doctor comprova apenas layout e referências e avisa quando falta o ponteiro `CLAUDE.md` da raiz ou de uma aplicação. Carregamento efetivo é NÃO VERIFICADO até observação na sessão.

## Tarefas

Spec e tasks registram as aplicações afetadas (caminhos). Plano e implementação leem o AGENTS.md raiz e o de cada aplicação afetada antes de editar; tarefa multi-aplicação lê todos.
