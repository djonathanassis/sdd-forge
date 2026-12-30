# Atualizador de versões (MEL-023/024)

A v0.7.23 está preparada para publicação; os comandos abaixo só funcionam depois que a tag `v0.7.23` aparecer em releases. A última publicada antes dela é a v0.7.22, no escopo Claude Code supervisionado. Da v0.7.22 para a v0.7.23, o ensaio usou os pacotes, instaladores e atualizadores reais, com o download do GitHub simulado: a atualização pela release real não está validada. Da v0.7.21 para a v0.7.22, ela foi validada no macOS, por projeto e global, nos destinos do Claude Code e do OpenCode, com os comandos dos agentes simulados. No Linux, só houve ensaio; o WSL não foi testado. Abrir uma sessão real depois de atualizar não foi conferido. OpenCode permanece experimental. O comando update não cria releases nem modifica o checkout da distribuição. Requer Bash, Python 3.10+ e GitHub CLI autenticado (`gh auth login`). As releases vêm de `djonathanassis/sdd-forge`. Não requer sudo. Execute a partir do repositório da distribuição.

```bash
gh auth status
./update.sh --agent claude-code --project "$HOME/code/sdd-test-hello-world" --check --prerelease
# Use uma cópia isolada:
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.23 --dry-run
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.23
```

Use `--agent opencode --global` para OpenCode global. Agente e escopo são explícitos. `--latest` seleciona a maior versão numérica estável; `--prerelease` inclui pré-releases; uma tag explícita também autoriza selecionar a pré-release correspondente. Releases em rascunho são excluídas. `--check` apenas consulta e compara marcadores instalados; `--dry-run` baixa e valida a distribuição e verifica o conteúdo local, sem executar o instalador.

O download usa o SHA do commit resolvido pela tag, com extração restrita a arquivos regulares e diretórios. Confere VERSION, os marcadores das 11 skills e arquivos necessários. Isso não é verificação criptográfica de assinatura de release. Execute somente releases de origem confiável. O pacote é temporário.

O atualizador não cria nem altera a configuração MCPDoc (`.mcp.json`, `opencode.json`, `docs/agents/mcpdoc.json`); após atualizar, `mcpdoc.py check` aponta entrada diferente da desta versão e `render` gera a nova entrada para aprovação.

O preflight compara o conteúdo completo de cada skill com a distribuição e snapshots anteriores. Conflitos, symlinks e downgrades bloqueiam o conjunto antes da instalação. Marcadores desconhecidos não são aceitos como prova de compatibilidade; snapshots conhecidos podem comprovar migração legada. O atualizador não remove `sdd-design` automaticamente. Não reinstala Matt ou EGM: chama `install.sh --core-only`, com diagnóstico habilitado. O instalador continua responsável por backups e migrações; não há rollback transacional nem proteção contra alterações concorrentes externas. Não execute instalações simultâneas.

Códigos: 0 sucesso da operação solicitada; 1 erro; 2 conflito/instalação ou diagnóstico pendente. Reinicie o agente após atualizar e confirme a versão realmente carregada, não só o conteúdo no disco.

## Validação e pendências

v0.7.19: atualização real v0.7.18 → v0.7.19 **aprovada** em projeto Claude Code no macOS, com o `update.sh` da tag v0.7.18 e a release publicada: 11 skills e 11 backups íntegros, preservação, repetição sem alterações e, diante de um conflito, nenhum arquivo alterado. Detalhes em VALIDATION.md. A migração por `install.sh` v0.7.19 em projeto Claude Code foi exercitada no TEST-0719-05; nela, um conflito deixou o `sdd-workflow` na versão antiga. Na candidata v0.7.20, o preflight do núcleo recusa conflitos detectáveis antes de escrever; não é rollback transacional. Naquelas versões, OpenCode, escopo global, Linux e WSL ficaram sem validação com release publicada.

Histórico da v0.7.18:

UPD-03: 86/86 casos offline aprovados em duas execuções reportadas pelo autor antes da sincronização final (16 do atualizador, 8 de descoberta, 3 de integração isolada com instalador real e 59 regressões). CLIs e rede simulados; doctor desativado na integração focalizada. UPD-04: revalidação da candidata sincronizada aprovada (86/86, 100,396 s, commit 57b69c4). TEST-UPD-01: migração real v0.7.17 → v0.7.18 aprovada por projeto Claude Code, 11 skills e 11 backups íntegros, dry-run reproduzido duas vezes sem alterações, Doctor core-only sem erros/avisos, preservação da skill externa e configuração, repetição idempotente e Doctor carregado na sessão. OpenCode, escopo global e carregamento efetivo das demais skills permanecem pendentes. Para outros ambientes, valide primeiro em cópia isolada. Consulte VALIDATION.md e TEST-RESULTS.txt.

## Ao passar para a v0.7.23

Quem vem da v0.7.21 ou anterior deve ler também a seção seguinte.

- **Encerre as tarefas abertas antes de atualizar.** Os journals fechados não mudam. Um journal aberto continua utilizável, mas pede `tool-update` autorizado, nova revisão e nova verificação. Na instalação por projeto, as skills trocadas e os backups também entram no inventário dele: declare cada caminho com `change --path` antes da revisão. No ensaio foram mais de cem arquivos.
- `init` exige só `--integrations` e `--profile`; as demais opções de evidência ficam sempre ligadas. Comandos antigos continuam aceitos.
- "CA01: pendente" deixa de valer como evidência na abertura da revisão, exceto em critério manual.
- O guard fica como estava: ligado continua ligado, removido continua removido.
- MCPDoc já configurado é preservado. `mcpdoc.py check` avisa que a entrada mudou; aprove a nova gerada por `render`. Em projeto novo, ele só é proposto se você pedir.
- Com EGM, o G2 passa a usar três revisores por padrão. O atualizador não instala nem atualiza o plugin; a referência é a 0.2.0.

## Ao passar para a v0.7.22

Leia os limites conhecidos no README antes de atualizar.

- Encerre as tarefas abertas antes de atualizar; journals antigos continuam legíveis e seguem as próprias regras. Se um ficar aberto e tiver sido criado com `--tool-evidence`, ele avisa que a skill mudou: autorize e registre `tool-update` para continuar.
- `init` passa a exigir `--integrations`, `--profile`, `--observe-writes`, `--review-verdicts` e `--target-evidence`, e lê o `AGENTS.md`: deixe um valor só em cada linha (`- Perfil padrão: strict.`, `- Modo de integrações: completo.`).
- O parecer de revisão termina com `SDD-TARGET` e `SDD-REVIEW`, e `review-result` pede a origem de cada revisor.
- O guard de edição vem ligado só na primeira instalação de um projeto. O atualizador não o instala nem o remove; em projeto existente, use `install.sh --with-guard`, também depois de atualizar.
- No Strict, `init` recusa projeto sem o guard ativo, Codex e instalação global, salvo com sua resposta citada em `--guard-authorization`.
- Trabalho abandonado com pendências: `init` com outra descrição pede `--replaces` ou sua resposta citada em `--independent`.
- A proteção de `.env` no Claude Code também é opcional e separada: `install.sh --protect-env`.
- Journal aberto de versão anterior, sem perfil ou integrações, exige `regularize` antes de `close ATENDIDO`; os fechados não mudam.
- No Strict, parecer sem transcrição conferida exige decisão humana registrada antes do handoff.
- Projeto existente: em tarefa documentada, a linha `- Status: ` aceita só A fazer, Em andamento, Bloqueada ou Concluída, e o mesmo ID de tarefa só pode estar em um documento dentro de `docs/features`. Mova versões antigas para fora dessa pasta, sem apagar.

## Dependências fixadas do MCPDoc

A imagem (`MCPDOC_IMAGE`, por digest) e os pacotes (`MCPDOC_EXCLUDE_NEWER`, por data) não recebem correções sozinhos. Quem mantém o SDD Forge revisa os dois a cada versão publicada e sempre que surgir vulnerabilidade em um deles:

1. Consulte o digest atual da mesma tag com `docker buildx imagetools inspect ghcr.io/astral-sh/uv:python3.13-trixie-slim` e escolha a nova data.
2. Altere os dois valores em `DEPENDENCIES` e rode `python3 scripts/sync-version.py`.
3. Confira vulnerabilidades conhecidas das versões resolvidas (por exemplo, no OSV).
4. Rode `test_mcpdoc_0722` e suba o servidor real: conexão, uma consulta e as recusas de domínio, arquivo local e redirecionamento.

Se a versão fixada deixar de subir ou tiver vulnerabilidade sem correção, avalie retirar a integração: o upstream está arquivado. Nos projetos, a mudança chega ao atualizar o SDD Forge e aprovar o novo `render`.

## Preparação de futuras versões

Antes de sincronizar VERSION e marcadores, preserve a árvore intacta de `skills/` da tag anterior em `migration/vX.Y.Z/`. Não é mais necessário enumerar versões no instalador. Não crie snapshots a partir de instalações personalizadas. `v0.6` mantém o fluxo especial de remoção legada; o atualizador continua bloqueando `sdd-design` ativo para revisão manual. Não há rollback transacional.

```bash
python3 -m unittest discover -s tests -p 'test_migration*.py' -v
python3 -m unittest discover -s tests -p test_update.py -v
python3 -m unittest discover -s tests -v
```
