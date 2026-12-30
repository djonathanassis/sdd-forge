# SDD Forge v0.7.23

**From specification to software.**

A modular and adaptive Spec-Driven Development framework for AI coding agents, with quality gates and container-first development.

SDD Forge é o nome do produto; Modular SDD é a metodologia de desenvolvimento com os perfis Light, Standard e Strict. O núcleo contém 11 skills próprias para Claude Code e OpenCode. O OpenCode é uma integração **experimental**: instalação e setup foram exercitados, mas o workflow completo não está validado (ver VALIDATION.md).

**Status desta versão:** v0.7.23 está preparada para publicação. Só é uma release depois que a tag `v0.7.23` aparecer em [releases](https://github.com/djonathanassis/sdd-forge/releases); até lá, a estável publicada é a v0.7.22. O escopo é o uso supervisionado no Claude Code; OpenCode e MCPDoc são experimentais e o Codex não foi validado. O ciclo reduziu a leitura obrigatória da implementação, tornou o setup capaz de inventariar cada aplicação, validou o EGM 0.2.0 no Claude Code e estabilizou o MCPDoc (I1 a I8, no ROADMAP). Python 3.10 a 3.13 no Linux e 3.13 no macOS; no 3.10, a detecção de `pyproject.toml` do MCPDoc não está disponível. Com agentes reais, cinco tarefas em duas aplicações Laravel passaram em conferência independente, nos três perfis, com respostas humanas simuladas; quatro chegaram ao G4. Light e Standard custaram mais que as metas. O ensaio de atualização da v0.7.22 usou download simulado: a atualização pela release real não está validada. Leia os limites conhecidos abaixo e VALIDATION.md.

**Histórico estável:** a v0.7.22 (tag `v0.7.22`, 2026-12-29) foi publicada para uso supervisionado no Claude Code, no escopo validado; a v0.7.21 (2026-12-19) a precede. Consulte as [releases](https://github.com/djonathanassis/sdd-forge/releases) para confirmar a disponibilidade da tag publicada; o checkout por si só não é uma release. OpenCode permanece experimental. O critério C9 de fidelidade das declarações não foi satisfeito integralmente; a estabilidade não significa autonomia integral, autenticação de aprovações ou garantia de cumprimento de gates. Veja VALIDATION.md.


Instalador Bash para Linux, macOS e WSL. Requer o agente já instalado e Git para dependências externas. Não requer sudo. Sem Spec Kit. Não cria documentação de projeto durante a instalação.

```bash
./install.sh --agent opencode --global --dry-run
./install.sh --agent opencode --global
./install.sh --agent claude-code --global
./install.sh --agent opencode --project /caminho/projeto
./install.sh --agent opencode --global --core-only
```

`--core-only` instala apenas sdd-workflow e dez módulos próprios, sem rede. A instalação padrão baixa as skills selecionadas de Matt Pocock (incluindo dependências e setup) com Git. A referência padrão é o SHA `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`; use `--matt-ref REF` para selecionar outra revisão. O commit é mostrado no terminal. Os módulos sdd-hld, sdd-lld, sdd-roadmap, sdd-prd, sdd-spec, sdd-tasks e sdd-plan-task são próprios e inspirados na Full Cycle; substituem sdd-design, sem instalar as skills originais. sdd-implement coordena a execução de uma tarefa autorizada. Preserve a configuração do agente e reinicie a sessão para descobrir os módulos.

## v0.7.22 — A01: descoberta

Para produto novo, o workflow conduz a descoberta e submete o Concepts Brief à aprovação do usuário antes da arquitetura, do roadmap e da primeira spec. Um brief equivalente aprovado é reutilizado. Para mudança localizada, a descoberta é proporcional e permanece na fonte de requisitos existente.

EGM Brainstorm continua a primeira opção compatível. O fallback é a skill externa Product Brief da Full Cycle, com aprofundamento Matt (`grill-me`/`grill-with-docs` manuais ou primitivas invocáveis `grilling`/`domain-modeling`). Nenhuma entrevista é repetida por rotina. Se as integrações não estiverem selecionadas ou disponíveis, o workflow usa seu template nativo e o núcleo continua sem dependência de rede.

**Instalação opcional do Product Brief:** a integração não altera o instalador nem o doctor. Se quiser usá-la, prepare a cópia externa no escopo autorizado:
1. Consulte o commit fixado e os hashes dos arquivos no [contrato de descoberta](skills/sdd-workflow/references/descoberta.md).
2. Faça checkout da revisão fixada de devfullcycle/imersao-ia1 em um diretório temporário. Confira os blobs de SKILL.md e assets/product-brief.md com `git hash-object`.
3. Copie a pasta completa .claude/skills/product-brief para .claude/skills/product-brief (Claude Code) ou .opencode/skills/product-brief (OpenCode) do projeto, **somente se o destino não existir e não for symlink**. Preserve a licença MIT do repositório junto da cópia. Se houver conflito ou origem divergente, preserve os arquivos e use fallback nativo até resolução autorizada.
4. Abra uma sessão nova se necessário e confirme a origem efetivamente carregada pela invocação nativa. Configure a seleção local da skill apenas com autorização; core-only não a aciona. Passe o caminho docs/concepts_brief.md à entrevista, sem criar product-brief.md paralelo.

Na v0.7.22, não há registro de uso da descoberta com agente real.

## v0.7.22 — A02: requisitos e arquitetura

O workflow encadeia **Concepts Brief aprovado → requisitos gerais → HLD → LLD → revisão/aprovação da arquitetura → roadmap**. Para produto novo, mesmo com um único MVP, HLD e LLD proporcionais (ou equivalentes suficientes e aprovados) precedem o roadmap e a primeira spec. Os requisitos gerais permanecem no brief; requisitos e design detalhados de funcionalidades ficam em PRD/spec. HLD organiza o sistema; LLD explicita mecanismos e contratos compartilhados; ADRs registram apenas decisões significativas.

Em Brownfield, o workflow investiga a arquitetura real, reutiliza as fontes existentes e propõe apenas decisões compartilhadas afetadas. Dispensas são justificadas separadamente; uma correção localizada não força documentação global. A aprovação da arquitetura não libera G1–G4 nem implementação. Matt e Context7 continuam auxiliares conforme suas políticas. No modo completo, Ponytail é obrigatório na implementação e Untangle em refatoração estrutural Brownfield autorizada; o core-only continua funcional. Consulte o [contrato de arquitetura](skills/sdd-workflow/references/arquitetura.md). Na v0.7.22, a etapa foi exercitada só em parte com agente real, no Claude Code (I6).

## v0.7.22 — A03: roadmap de desenvolvimento

Depois do brief e da arquitetura aprovados, a entrada por sdd-workflow encaminha para sdd-roadmap todo produto novo, inclusive MVP único. Use docs/roadmap.md ou um backlog equivalente suficiente, com fases, IDs de funcionalidades, prioridades, dependências, fonte e status. Em Brownfield, preserve o planejamento existente; organize evoluções relevantes quando necessário e justifique dispensas em mudanças localizadas. Não crie specs, tarefas ou planos futuros para preencher o roadmap.

A skill valida a coerência do planejamento, mantém pendências bloqueantes e exige aprovação da revisão atual antes do handoff. O workflow seleciona a funcionalidade elegível respeitando prioridades, dependências comprovadas e condições de avanço. A seleção não autoriza implementação. Status da funcionalidade pertence ao roadmap/backlog e os estados das tarefas às fontes próprias. A tabela canônica de seis colunas continua compatível com o registro de entrega existente. Sem novo gate, checker ou dependência; a etapa foi exercitada só em parte com agente real, no Claude Code (I6).

## v0.7.22 — A04: especificação da funcionalidade

Com o brief, a arquitetura e o planejamento aplicáveis aprovados, o workflow confirma uma funcionalidade elegível, seu ID e escopo antes de acionar sdd-prd e sdd-spec. Pedido direto de criação/atualização também respeita essa entrada; uma consulta somente leitura não precisa reabrir gates. Se a feature não estiver no roadmap aplicável ou estiver bloqueada, retorne ao planejamento antes de gravar os documentos. Mudanças locais preservam a dispensa justificada em G0.

O PRD define requisitos de negócio; a spec registra o design e a estratégia de verificação da mesma funcionalidade. Requisitos possuem uma única fonte dona (PRD ou seção equivalente na spec), com rastreabilidade HU/RF/RN/CA. Reutilize fontes aprovadas, registre suas revisões e resolva conflitos de arquitetura na fonte dona antes de G1. Não crie pastas, specs ou tarefas antecipadas. G1 exige aprovação dos requisitos e design atuais; G2, G3 e G4 conservam suas regras. Na v0.7.22, a etapa foi exercitada só em parte com agente real, no Claude Code (I6).

## v0.7.22 — A05: criação e organização das tarefas

Depois de G1 e da revisão de design exigida no perfil, o workflow confirma a funcionalidade selecionada e a revisão vigente da spec. sdd-tasks propõe o conjunto completo de tarefas daquela funcionalidade, rastreando os critérios da fonte dona, dependências, decisões compartilhadas e fatias verticais verificáveis. Verifique a estrutura da proposta antes da aprovação em cópia isolada e repita a conferência após gravar; a cobertura por ID não substitui a análise semântica.

No Strict, a decomposição aprovada gera tasks.md como índice e um task.md para cada tarefa, sem duplicar status, requisitos ou evidências. Standard e Light mantêm a proporcionalidade existente. O plan.md individual é elaborado por sdd-plan-task sob demanda, somente para a tarefa selecionada e elegível; a aprovação da quebra não equivale a G3. Preserve histórico e aprovações ainda válidas; não crie planos vazios nem tarefas de funcionalidades futuras. Na v0.7.22, a etapa foi exercitada só em parte com agente real, no Claude Code (I6).


## v0.7.22 — A06: planejamento e implementação

O workflow seleciona uma única tarefa elegível da decomposição aprovada. sdd-plan-task confirma o ID, o caminho e as fontes vigentes, cria ou reutiliza seu plano individual (no Strict, plan.md ao lado de task.md), verifica cada critério e a estrutura antes do G3 e após gravar. A seção 2 contém apenas a tabela canônica; um resultado estrutural válido não comprova a seleção, dependências ou aprovação. Invocação direta respeita a entrada pelo workflow. Mudança material exige reaprovação apenas do afetado; retomada sem mudança material reutiliza a autorização válida.

sdd-implement confere novamente identidade, escopo e aprovações antes da primeira escrita, executa o trabalho autorizado com baseline Brownfield pertinente, Docker, TDD e journal existentes. O modo completo mantém os contratos de Ponytail e Untangle (MEL-112); core-only mantém o procedimento nativo. Testes de implementação ocorrem durante Red/Green/regressão; qualidade e revisão final continuam no G4, não substituem TDD. Sem alterar checker, schema ou gates. Exercitada com agente real no Claude Code, em duas tarefas Strict (I6-R8).

## v0.7.22 — A07: testes, qualidade e revisão

Na tarefa autorizada, sdd-implement confere cobertura e regressões antes de abrir revisão, selecionando verificações de qualidade conforme a stack, o risco e comandos já previstos pelo projeto. TDD continua durante a implementação; asserções, cenários, logs e resultados efetivos são conferidos, sem converter exit 0, zero testes ou skips obrigatórios em prova. Standards e Spec preservam independência e alvo estável; correções exigem evidência renovada e nova revisão quando o alvo mudar. Após revisão aprovada, a verificação completa em Docker permanece obrigatória, sem reutilizar preflight como verify. Evidências no task.md (ou equivalente) e journal privado, sem relatório permanente novo; workflow decide G4. Entrega e próxima tarefa são A08. O checker, as 11 skills e o modo core-only permanecem inalterados estruturalmente. Exercitada com agente real no Claude Code, em duas tarefas Strict (I6-R8).

## v0.7.22 — A08: entrega e próxima tarefa

O workflow decide G4 e confere, antes do close, quais registros canônicos terão status/evidências atualizados. Use o snapshot de entrega com --task e --delivery-file, altere apenas os metadados permitidos e confira record-delivery e check atual; no Strict, task.md é a fonte do status e plan.md aprovado permanece intacto. G4 atendido não significa entrega concluída se a condição acordada ainda falta. O roadmap só recebe a conclusão da feature após validação integrada e entrega de todas as tarefas necessárias. Mudanças locais sem roadmap preservam a fonte existente.

Git permanece sujeito a autorização: compare caminhos e conteúdo staged e, após commit autorizado, confira o commit real contra o alvo de entrega e o check atual. Se houver divergência, preserve evidências e mantenha a entrega pendente. Só depois da entrega aplicável, selecione a próxima tarefa elegível e acione sdd-plan-task para G3, sem implementação antecipada. Retome pela pendência real, sem repetir aprovações válidas. Sem novo gate, checker ou documento obrigatório.

## v0.7.21 — escopo candidato

As correções da candidata incluem origem/versão de integrações, Red focalizado por critério, evidência executável de ambiente, recuperação de referências, plano Light rastreável, retomada, deltas desde init e bootstrap em cópia vinculada. O Light não exige documentação formal nem testes artificiais de infraestrutura. As correções pós-R2 abrangem preparação manual capturada, diagnóstico de rejeições/retentativas, integridade focalizada da skill de implementação, cobertura e revisão neutra, fidelidade do handoff e trace híbrido. As skills coordenam as opções do journal; registros anteriores permanecem legíveis, sem reconstrução de provas. O mecanismo não intercepta escrita, não autentica o agente nem comprova semântica ou isolamento Docker. Veja VALIDATION.md para CI por SHA, limitações e matriz real. Instale o checkout fixado com install.sh em projeto descartável para validar, sem usar update.sh contra uma tag inexistente.

## v0.7.20 — escopo estável e limites

A distribuição contém o snapshot de migração da v0.7.19, a interface tipada de journal e o relatório `report`, observação de conteúdo e vereditos dos revisores (sempre ligados em novos journals), preservação das rodadas PASS/BLOCKED e um preflight experimental de autorização/entrega. Journals anteriores preservam o modo legado. CI 3/3 confirmado; migração macOS, regressão local e revisão focalizada reportadas em VALIDATION.md. O mecanismo não autentica autoria ou garante acionamento das skills. Valide em cópia isolada antes de atualizar projetos importantes. Confira a apresentação de critérios/plano antes da primeira escrita e as evidências e pareceres antes do encerramento; se faltar uma etapa, interrompa e retome corretamente. A autorização declarada não autentica o operador; o preflight não intercepta edições ou Git. Consulte `ROADMAP.md`, `VALIDATION.md` e `skills/sdd-workflow/references/preflight-experimental.md`. Na tag v0.7.20, a versão da distribuição e os marcadores das skills são 0.7.20; confirme a publicação da tag em Releases antes de usar update.sh.

### Entrada confiável no Claude Code

Após instalar ou atualizar, abra uma nova sessão no projeto e use `/sdd-setup` para aprovar ou atualizar a configuração canônica (inclusive entrada obrigatória por workflow e política de delegação de revisores). Não sobrescreva AGENTS.md/CLAUDE.md nem permissões; preserve o diff aprovado. A instalação não ativa a metodologia automaticamente. Em projeto preparado, pedidos naturais de mudança devem invocar sdd-workflow; a escolha automática é do agente e pode falhar. Para entrada previsível, use `/sdd-workflow <objetivo>` quando o comando estiver exposto. Se a skill não for invocada, interrompa antes de editar e use a entrada explícita. Revisores obrigatórios integram a execução autorizada quando a política e ferramenta permitem; restrições reais exigem ação explícita, não bypass. O guard por projeto cobre só parte das edições (seção Guard de edição); não há autenticação de aprovadores.

## Ponytail e Untangle

A instalação completa copia as skills oficiais `ponytail` (DietrichGebert/ponytail, SHA `c01848810e995f356b91dfcf5d1d24fa8c5dda67`) e `untangle-codebase` (caldoai/skills, SHA `d5b68dace378219890d821adb3685538e2c69b04`) no escopo e agente escolhidos; referências em DEPENDENCIES. Não instala ou ativa plugins/hooks do Ponytail, não executa código upstream e não altera o metadado manual-only do Untangle. Cópias locais divergentes e symlinks são preservados; download ou checkout inválido retorna instalação parcial (2). Um plugin Ponytail já ativo e compatível pode ser reutilizado, omitindo a cópia com `--no-ponytail`.

```bash
# Núcleo + Ponytail + Untangle, sem instalar Matt ou EGM:
./install.sh --agent claude-code --project /caminho/projeto --no-matt --no-egm
# Instalação somente do núcleo, sem rede:
./install.sh --agent opencode --project /caminho/projeto --core-only
```

Após instalação, reinicie o agente e confirme o modo em sdd-setup; o diagnóstico de arquivos do doctor não comprova invocação. **Modo completo:** Ponytail precisa ser efetivamente invocado na implementação, com origem compatível e sem reduzir TDD/revisão/gates. Untangle é obrigatório em refatoração estrutural Brownfield autorizada: planeje escopo, testes de preservação e aprovação antes da invocação manual. Se a integração exigida estiver indisponível ou não respeitar o escopo/controles, pause a etapa dependente. Em G0, análise somente leitura permanece obrigatória; use diagnóstico nativo se não houver interface externa compatível. **Core-only:** ambos dispensados e procedimentos nativos preservados, sem mudar perfis ou gates.

As opções `--no-ponytail` e `--no-untangle` pulam a cópia (por exemplo, se já instalada), não dispensam o uso obrigatório no modo completo. O atualizador de releases permanece core-only. Não há garantia mecânica de invocação/isolamento por estas regras. No Claude Code, o Ponytail foi exercitado nas rodadas do I6 e o Untangle em um caso; no OpenCode, a validação permanece pendente.

## Guard de edição

Bloqueia, antes de gravar, edição de código sem journal aberto (e, no modo completo, sem o Ponytail registrado) e conclusão de tarefa sem o journal dela fechado. Só por projeto. Vem ligado na primeira instalação em cada projeto, exceto com `--without-guard` ou quando o `AGENTS.md` fixa o perfil Light. Em projeto que já tinha o SDD Forge, nada é acrescentado: o instalador mostra o estado e você decide:

```bash
./install.sh --agent claude-code --project /caminho/projeto --with-guard
./install.sh --agent claude-code --project /caminho/projeto --remove-guard
```

No Strict, o journal só abre com o guard ativo ou com sua resposta citada (`--guard-authorization`), que aparece nos relatórios e pede confirmação no fechamento. O `sdd-doctor` diz se ele está ativo, ausente, desligado ou incorreto; isso vem dos arquivos de configuração e não prova que a sessão o carregou. Codex e instalação global não têm guard.

`--with-guard` faz a instalação normal do projeto e acrescenta o guard; `--remove-guard` só remove o guard.

- **Claude Code** (2.1.295+): um hook `PreToolUse` em `.claude/settings.local.json` e o script `.claude/hooks/sdd-guard.py`. Vale também para subagentes.
- **OpenCode** (2.x): o plugin local `.opencode/plugins/sdd-guard.js`, sem pacote novo.
- **Codex:** sem adaptador; a regra continua só documental.
- **Livre:** `docs/**`, Markdown da raiz, `AGENTS.md`/`CLAUDE.md` de qualquer pasta, configuração do próprio agente e arquivos fora do projeto (inclusive outro worktree fora da pasta).
- **Não coberto:** veja a lista em "O que é e o que não é coberto".
- **Desligar:** inicie o agente com `SDD_GUARD=off`. No OpenCode, a variável precisa estar no processo do servidor: use `--standalone` ou reinicie o serviço.

Hooks e configurações existentes são preservados, com cópia em `modular-sdd-backups`; se nada mais mudou, remover devolve o arquivo original. Configuração inválida ou guard alterado à mão é recusado sem gravar. É proteção contra esquecimento, não barreira de segurança.

### Leitura de `.env` (opcional, só Claude Code)

```bash
./install.sh --agent claude-code --project /caminho/projeto --protect-env
./install.sh --agent claude-code --project /caminho/projeto --unprotect-env
```

Acrescenta à configuração local do projeto (`.claude/settings.local.json`) a regra nativa que recusa a leitura de `.env`, `.env.local` e `.env.*.local`. Não instala nada, guarda cópia e a remoção preserva o resto. `.env.example` continua legível; `.env.production` e outros nomes não entram na regra. A mesma regra impede o agente de criar ou editar esses arquivos pelas ferramentas dele. A regra vale da pasta em que a sessão foi aberta para baixo: abra o agente na raiz do projeto. Se o agente precisar ler o `.env`, use `--unprotect-env`. No OpenCode, a leitura de `.env` já pede confirmação por padrão.

### O que é e o que não é coberto

| Situação | Guard | Proteção de `.env` |
| --- | --- | --- |
| Editar código pela ferramenta do agente sem journal | Recusa | — |
| Concluir tarefa sem o journal fechado | Recusa | — |
| Ler `.env` pela ferramenta do agente ou com `cat .env` | — | Recusa |
| Gravar ou apagar arquivo por comando de shell | Não cobre | — |
| Script, `grep -r` ou contêiner com volume que leia ou grave | Não cobre | Não cobre |
| Ordem do TDD | Não cobre: o verificador confere depois | — |
| `SDD_GUARD=off` | Desliga | Não muda |
| Codex | Sem adaptador | Não se aplica |

O que foi alterado ou apagado por shell aparece no journal, no registro seguinte: é detecção posterior, não bloqueio. Para limite real, use a sandbox do próprio agente.

## Limites conhecidos da v0.7.23

- **Guard não é sandbox.** Não vê gravação por shell; não cobre Codex nem instalação global; não impede que o agente edite a configuração que o desliga.
- **Links simbólicos e submódulos.** Repositório que os contém não abre journal e, com o guard ligado, o código fica bloqueado. A recusa diz o arquivo e a saída. No caso comum, troque o link `CLAUDE.md` por um arquivo com `@AGENTS.md`.
- **Instrução não é garantia.** As skills proíbem desfazer código existente para obter Red, mas nada impede tecnicamente um agente de fazer isso por shell. No reteste de 2026-12-29 isso não ocorreu em três sessões, com um só modelo (Haiku). Em uma delas, o agente alterou um teste sem carregar a skill `tdd` nem registrar a escrita, e parou antes da revisão. Faça commit ou cópia do que importa antes de uma sessão.
- **O journal não prova autoria.** Ele mostra comandos, resultados e pareceres. Não comprova quem respondeu, nem que os revisores eram independentes.
- **Exit 0 não é prova do requisito.** O verificador não interpreta o resultado dos testes, e duas rodadas de revisão já deixaram passar um teste frágil.
- **Custo de governança.** Na mesma tarefa pequena, o Light custou 4,3 vezes e o Standard 3,9 vezes o trabalho sem o SDD Forge, com código equivalente; é um par de cada, indício e não média. O Light também passou da meta de US$ 0,80 nas duas tarefas medidas (US$ 1,22 e 1,34). O Strict não teve comparação. Para mudança trivial, pese se o registro e a revisão compensam.
- **Pouca prova com agentes reais.** Cinco tarefas em duas aplicações Laravel e uma aplicação pequena anterior, só com modelos Claude e aprovações simuladas. O agente classificou como Light uma tarefa em que se esperava Standard, e o Standard só foi exercitado com o perfil fixado no pedido.
- **Defeitos menores conhecidos.** A10, na lista da auditoria, e os atritos I7-A1 a I7-A12, no BACKLOG.
- **OpenCode e MCPDoc são experimentais.** O OpenCode não passou por rodada completa com agente real desde a v0.7.21 (uma, core-only). A aprovação do MCPDoc em sessão interativa não foi exercitada.
- **Atualizar com tarefa aberta dá trabalho.** O journal aberto pede `tool-update` e, na instalação por projeto, a declaração das skills trocadas. Encerre as tarefas antes ([UPDATE.md](UPDATE.md)).

## MCPDoc (opcional, experimental)

Servidor MCP ([langchain-ai/mcpdoc](https://github.com/langchain-ai/mcpdoc), MIT, **repositório arquivado**) que serve arquivos `llms.txt` oficiais escolhidos por projeto. Não é instalado pelo `install.sh` nem no `--core-only`. O `sdd-setup` só o configura quando você pedir, com diff e aprovação; sem ele, a documentação sob demanda usa o Context7. Configuração existente é preservada.

- Fontes: `docs/agents/mcpdoc.json` (lista `{name, llms_txt, description?}`), uma por dependência e aplicação, só com URL oficial comprovada. O agente vê só `name` e a URL: ponha no `name` a versão e, se preciso, o padrão de endereço das páginas; `description` é nota para pessoas.
- Servidor: Docker com `mcpdoc==0.0.10`, a imagem uv por digest e a data-limite dos pacotes fixados em `DEPENDENCIES` (`mcp<2` vem no comando gerado), sem capacidades e com sistema de arquivos somente leitura; entrada `sdd-mcpdoc` em `.mcp.json` (Claude Code) ou `opencode.json` (OpenCode v2, `mcp.servers`). `opencode.jsonc` exige edição manual.
- Ferramentas: `python3 skills/sdd-doctor/scripts/mcpdoc.py detect PROJETO` lista, por aplicação, as dependências diretas (`composer.json`, `package.json`, `pyproject.toml`) com a versão declarada e a do lockfile (`lock=`), offline; `check [--probe] PROJETO` valida e `render --agent claude-code|opencode PROJETO` imprime a configuração mesclada, sem gravar.
- Política: um provedor por pergunta. Fonte declarada no MCPDoc primeiro; senão Context7; na falha, o agente diz qual falhou, tenta o outro uma vez e depois documentação oficial ou código instalado.
- Limitações: upstream sem manutenção; `fetch_docs` devolve páginas inteiras e só busca URLs no domínio de algum `llms_txt` da lista (links para outros domínios: "URL not allowed"); `detect` sem pnpm/yarn, sem lock de workspace na raiz e TOML só em Python 3.11+; imagem e pacotes fixados não recebem correções sozinhos e pedem atualização periódica ([UPDATE.md](UPDATE.md)); entrada gerada até a v0.7.22 precisa de novo `render` (o `check` avisa); primeira subida lenta (pré-aqueça); o mcpdoc apaga trechos com tags dos blocos de código, então exemplos de componentes Vue chegam vazios. Nas três perguntas comparadas, somou de 2 a 4,4 vezes mais contexto que o Context7, com respostas corretas nos dois. Validado em sessão real: Claude Code 2.1.358, só com Haiku e em modo não interativo (`list_doc_sources`/`fetch_docs`) e conexão no OpenCode v2.4.4 (consulta pelo modelo não executada); OpenCode v1 (`mcp.<nome>`) não é reconhecido.

## Atualização de versões

O atualizador explícito (MEL-023/024) requer Bash, Python 3.10+ e GitHub CLI autenticado (`gh auth login`). Execute a partir de um checkout que contenha `update.sh`. Não reinstala Matt Pocock, EGM, Ponytail ou Untangle Codebase.

```bash
gh auth status
./update.sh --agent claude-code --project /caminho/copia-isolada --check --prerelease
# Em cópia isolada:
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.23 --dry-run
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.23
```

Use `--agent opencode` ou substitua `--project PATH` por `--global` conforme o escopo. `--latest` seleciona a maior release estável; `--prerelease` inclui candidatas; uma tag explícita também pode selecionar uma pre-release. O preflight bloqueia conflitos e downgrade antes de instalar. Reinicie o agente e confirme a versão efetivamente carregada. Veja [UPDATE.md](UPDATE.md).

A atualização com `update.sh` da v0.7.18 para a v0.7.19 foi validada contra a release publicada, em projeto Claude Code no macOS; escopo global, OpenCode, Linux e WSL não foram exercitados naquela versão. Da v0.7.21 para a v0.7.22, a atualização pela release real foi validada no macOS, por projeto e global, nos destinos do Claude Code e do OpenCode, com os comandos dos agentes simulados. No Linux, só houve ensaio com o download simulado; o WSL não foi testado. O ensaio da v0.7.22 para a v0.7.23 cobriu os mesmos destinos no macOS e no Linux, também com o download simulado. Na v0.7.19, um conflito em `install.sh` podia deixar o núcleo misto. A v0.7.20 verifica todos os módulos próprios antes da instalação/migração; se detectar conflito, retorna 2 sem escrever e sem executar doctor. Também recusa a base de configuração (inclusive com barras finais ou `/.`), o diretório skills e o diretório de backups se forem symlinks. O `--dry-run` realiza o preflight do núcleo, retorna 2 diante de conflito e não escreve. A comparação continua exata: arquivos adicionais como `.DS_Store` e um `sdd-design` desconhecido bloqueiam a instalação inteira. Revise a origem e preserve alterações locais; em cópia descartável, remova somente metadados do Finder reconhecidos antes de repetir. Não há proteção contra todos os symlinks em ancestrais ou alterações concorrentes. Não há rollback transacional em caso de interrupção ou falha de I/O. O atualizador continua apontando para releases publicadas, não para branches de desenvolvimento.

Histórico da v0.7.18:

UPD-03: 86/86 testes offline aprovados em duas execuções reportadas pelo autor antes da sincronização final. UPD-04: candidata sincronizada revalidada com 86/86 testes (100,396 s, commit 57b69c4). TEST-UPD-01 real aprovado no escopo de projeto Claude Code: 11 skills e 11 backups íntegros, dry-run reproduzido sem alterações, configuração e skill externa preservadas, Doctor core-only sem erros/avisos, idempotência e carregamento representativo do Doctor. OpenCode, escopo global e carregamento individual das demais skills permanecem pendentes. Valide outros ambientes primeiro em cópia isolada.

## EGM

Integração opcional. Referência: **EGM 0.2.0**, commit `95a088f4348798a1e0053d026d27d9b4b81ec613` (registrada em `DEPENDENCIES`). A revisão completa da spec (etapas 5 a 8) foi exercitada em sessão com ela no Claude Code, em amostra pequena e com aprovações simuladas; o OpenCode não foi validado. Alcance e limites: seção I3 da v0.7.23 em [VALIDATION.md](VALIDATION.md).

**Claude Code: você instala e atualiza o plugin.** O `install.sh` não altera plugins, marketplaces nem ativação; apenas mostra os comandos e retorna 2, porque a integração fica pendente. Use `--no-egm` se já instalou ou não quer o EGM. O commit fixado requer Claude Code 2.1.324 ou posterior e evita a branch principal upstream, que também declara 0.2.0 com conteúdo diferente.

Antes, confira o que já existe:

```bash
claude plugin list --json
claude plugin marketplace list --json
```

Instalação, sem EGM anterior:

```bash
claude plugin marketplace add google/elephant-goldfish-model@95a088f4348798a1e0053d026d27d9b4b81ec613
claude plugin install egm@egm
```

Atualização ou troca de origem, com marketplace `egm` já registrado: execute antes `claude plugin marketplace remove egm`. Isso desinstala o plugin e apaga as opções salvas dele; `install` sempre o reativa. Se o plugin já está na referência e só desabilitado, basta `claude plugin enable egm@egm`. `marketplace add` substitui sem aviso um diretório `plugins/marketplaces/egm` não registrado: guarde antes o que for seu.

Conferência: em `claude plugin list --json`, `egm@egm` deve aparecer com `"enabled": true` e sem `errors`. O `sdd-doctor` compara o commit registrado com a referência. Se o plugin continuar desabilitado após instalar, o `settings.json` pode estar inválido; confira com `claude doctor`.

Sem EGM, o núcleo SDD funciona normalmente; no Strict, G2 usa a revisão humana registrada. No modo local, acrescente `--scope project` ou `--scope local` aos comandos, no diretório do projeto. Use Claude Code 2.1.271 ou posterior e verifique permissões/isolamento. Skills EGM podem exigir invocação explícita pelo usuário. Em execução sem interação (`claude -p`), libere a leitura das pastas `agents`, `docs`, `resources` e `skills` do plugin em `permissions.allow`, no formato `Read(//<caminho absoluto do plugin>/docs/**)`; o caminho é o `installPath` de `claude plugin list --json`. Não simule revisores.

OpenCode: a documentação do EGM descreve um adaptador experimental para **1.18.29**, não para V2. Não há downgrade automático. Se desejar testar esse candidato, revise e selecione o commit completo no repositório oficial e execute:

```bash
./install.sh --agent opencode --global --experimental-egm --egm-ref 95a088f4348798a1e0053d026d27d9b4b81ec613
```

Requer Python 3.10+. O pacote é criado em um diretório separado e o script imprime o comando de inicialização específico. Inspecione os manifests antes de iniciar. Não integra configurações automaticamente; a existência dos arquivos não demonstra isolamento nem compatibilidade do bootstrap. Use a alternativa manual ou revisão humana registrada se a integração não estiver disponível. Não trate uma revisão manual como EGM.

## Estratégia de testes deste repositório

- **Durante o desenvolvimento:** só os testes dos componentes alterados, por exemplo `cd tests && python3 -B -m unittest test_guard_0722`.
- **Antes da revisão:** os módulos afetados, no macOS, com paralelismo moderado. Se a mudança tocar shell, instalação ou compatibilidade de Python, rode-os também em Linux com Python 3.10.
- **Depois do push:** suíte completa no GitHub Actions, nos cinco ambientes (Ubuntu com 3.10, 3.11, 3.12 e 3.13; macOS com 3.13), com limite de 30 minutos por job.
- **Aceite final:** só com o CI verde no commit exato.
- **Suíte completa local:** só em situação excepcional, como CI indisponível ou falha que só aparece em um ambiente.
- **Reuso:** o resultado vale para o mesmo alvo e o mesmo ambiente. Não repita testes aprovados sem justificativa técnica.
- **Registro:** informe aprovados, falhas, erros e pulados em separado, com o motivo de cada pulado.

## Segurança e manutenção

Use um checkout limpo ou pacote íntegro para instalar: resíduos Python (`__pycache__`, `.pyc`, `.pyo`) nas skills próprias bloqueiam dry-run e instalação com código 2, antes de alterar destinos. O instalador não remove arquivos da fonte nem da instalação existente; o doctor sinaliza resíduos instalados. Para rodar regressões locais sem gerar bytecode, use `python3 -B -m unittest discover -s tests -v` (ou `PYTHONDONTWRITEBYTECODE=1`). O dry-run informa por módulo o estado reconhecido por igualdade de conteúdo, instalação/manutenção/arquivamento previstos e diretório de backups; não prova versão carregada nem reserva destinos. O instalador preserva destinos existentes e descobre automaticamente snapshots anteriores válidos em `migration/`, em ordem numérica decrescente, incluindo variantes v0.7.13 e o snapshot integral v0.7.17. O fluxo especial v0.6 permanece. Módulos reconhecidos são arquivados em `modular-sdd-backups`, fora de skills; cópias alteradas, symlinks e conflitos são preservados. Nenhuma configuração do projeto é migrada automaticamente. O diagnóstico roda por padrão após instalação; `--no-doctor` desativa. Na v0.7.20, conflitos detectados no preflight do núcleo interrompem a operação antes de qualquer escrita; use doctor separadamente para investigar. O atualizador é explícito, não roda em segundo plano; não há desinstalação ou rollback transacional automático. Código de saída: 0 sem pendências, 1 erro, 2 conflito, instalação parcial ou diagnóstico pendente. Não é validação ponta a ponta.

Fontes: https://opencode.ai/docs/skills/ ; https://github.com/mattpocock/skills ; https://github.com/devfullcycle/imersao-ia1 ; https://github.com/google/elephant-goldfish-model/blob/main/docs/opencode.md ; https://github.com/google/elephant-goldfish-model/blob/main/docs/claude.md

## Histórico: atualização v0.7.17 — Autonomia e reprodutibilidade

MEL-009 a MEL-022: prompt de produto sem repetir políticas, confirmação da versão carregada, instruções duráveis, alternativas de consulta, idioma, inventário de scaffolds, correções verificadas, bootstrap limpo isolado e Git inequivocamente autorizado. Portabilidade ainda requer testes reais. Mantém três perfis, 11 skills e Docker obrigatório.

Atualize com `./install.sh --agent claude-code --project /caminho/projeto --core-only` (ou `--agent opencode`). Cópias intactas v0.7.16 são arquivadas; modificadas preservadas. Confirme o release carregado, reinicie se necessário, execute `/sdd-setup` quando precisar revisar configuração. TEST-05 foi reportado posteriormente; veja ROADMAP.md. Não interprete `continue` como autorização Git.

## Histórico: atualização v0.7.16 — Confiabilidade

Reforça a evidência final do G2, o encerramento proporcional EGM, a verificação contextual de capacidades externas, o handoff do setup Matt, a releitura de documentos e o tratamento de instruções e artefatos de geradores/testes. Mantém Docker obrigatório, os três perfis, as 11 skills e a estrutura proporcional da v0.7.15. Veja `BACKLOG.md`, `ROADMAP.md` e `VALIDATION.md`. Nenhuma revisão externa é modificada.

Para atualizar, extraia o pacote e execute `./install.sh --agent claude-code --project /caminho/projeto --core-only` (ou `--agent opencode`). Reinicie o agente e use `/sdd-setup` para conferir configuração, depois `/sdd-workflow`. Cópias intactas da v0.7.15 são arquivadas; cópias modificadas ficam preservadas. Prefira uma cópia do projeto de validação anterior.

## Histórico de versões

As seções abaixo descrevem lançamentos anteriores; as instruções de atualização para a pre-release v0.7.19 estão na seção acima; as demais seções são históricas. Não use o projeto original de validação como destino para o próximo teste.

## Migração v0.6 → v0.7

```bash
./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only
```

Reinicie o agente. Verifique as oito skills próprias instaladas. Não é necessário reinstalar Matt Pocock para migrar o núcleo. Se o instalador indicar conflito, revise as cópias locais antes de desativar manualmente a antiga skill. O EGM e o setup Matt Pocock permanecem inalterados nesta versão.

## Atualização v0.7.1 — somente HLD

A sdd-hld foi reescrita com três modos: criar por entrevista, revisar sob solicitação e atualizar mudanças pontuais. As referências e templates são carregados conforme o modo. A adaptação mantém os perfis, fontes de verdade, caminhos existentes e gates do Modular SDD. O workflow foi alinhado; as outras seis skills permanecem idênticas à v0.7. Naquela versão, a sdd-lld ainda não possuía modos formais.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/hld (SKILL.md blob 10c8827157987825becf2a937bedaec49a2a1ddc). Adaptação própria inspirada na referência, não instalação da skill original.

Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Cópias intactas são arquivadas em modular-sdd-backups; alterações locais preservadas. Em caso de falha após arquivamento, recupere o backup indicado. Reinicie o agente. EGM, setup Matt e validação real no agente continuam pendentes.

## Atualização v0.7.2 — LLD

A sdd-lld possui criar, revisar e atualizar, com mapa de fontes proprietárias, situações de itens, diagramas e ADRs compatíveis com HLD. O LLD é global; PRD/spec continuam donos das regras e design da feature. HLD e workflow foram alinhados para encaminhamento bilateral sem ciclos. As outras cinco skills próprias permanecem intactas. Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/lld (SKILL.md blob 2c694440ebe6a607e130dfe8fc21040d8f0e94d4). Adaptação original, não instalação da skill upstream.

Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente. Backups de versões reconhecidas são mantidos fora de skills. Conflitos locais não são sobrescritos; uma instalação parcial pode misturar versões e deve ser reconciliada antes de usar o workflow. EGM, setup Matt e validação real no agente permanecem fora desta atualização.

## Atualização v0.7.3 — Roadmap

A sdd-roadmap usa como base os dois arquivos fornecidos pelo usuário (`SKILL(8).md` e `roadmap(2).md`). A fonte padrão passou a ser `docs/concepts_brief.md` (Concepts Brief), com reaproveitamento de documentos equivalentes existentes. O template fica em `templates/roadmap.md`, conforme os demais módulos. Mantém entrevista por seção, criar/revisar/atualizar, fases, critérios de avanço, riscos e questões em aberto. Acrescenta a tabela de funcionalidades com IDs, valor, prioridade, dependências, status e documentação, alinhada ao workflow. Gates de produto não substituem G1–G4.

Apenas sdd-roadmap e sdd-workflow foram modificados entre os módulos; HLD, LLD e demais skills permanecem intactos. Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. O instalador arquiva módulos reconhecidos e preserva modificações locais. Reinicie o agente. EGM, setup Matt e validação real no agente permanecem fora do escopo.

## Atualização v0.7.4 — PRD

A sdd-prd incorpora descoberta, personas, histórias, critérios verificáveis, riscos de produto e avaliação de IA quando aplicável. Usa `docs/concepts_brief.md`, roadmap/backlog e glossário existentes; mantém PRD por feature como fonte de verdade padrão. Inclui criar, revisar e atualizar com referências por modo e template próprio. Publicação no tracker é opcional; aprovação do PRD não substitui G1–G4. Preserva os perfis e o escopo técnico da spec.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/prd (SKILL.md blob 8b2e2ccc6a19c58e100d3a9e1046c8efeb35f063). Adaptação própria; não instalação literal da skill original.

Somente sdd-prd e sdd-workflow foram alterados entre os módulos; os outros seis permanecem idênticos. Migração com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente. EGM e setup Matt permanecem fora do escopo.

## Atualização v0.7.5 — Spec

A sdd-spec sintetiza requisitos e decisões existentes, sem reiniciar descoberta; inspeciona código e testes, propõe e confirma Test Seams e registra design técnico e rastreabilidade. Possui criar, revisar e atualizar com referências por modo. Quando houver PRD, referencia seus IDs; sem PRD, guarda os requisitos verificáveis. O arquivo spec.md permanece fonte padrão, tracker opcional. Não copia o `disable-model-invocation` da upstream: a skill continua orquestrável. Preserva G1–G4, revisão independente/humana registrada no Strict e aprovação do plano individual.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/to-spec (SKILL.md blob 21e6987ff64eba0c4d857d9b31193372460d4d26). Adaptação própria, não instalação literal da skill original.

Somente sdd-spec e sdd-workflow foram alterados entre os módulos. Migração com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente; conflitos locais são preservados. EGM, setup Matt e validação real no agente continuam fora do escopo.

## Atualização v0.7.6 — Tasks

A sdd-tasks passa a decompor specs aprovadas em fatias verticais tracer bullet, com prefactoring justificado, expandir–migrar–contrair para refatorações amplas, dependências explícitas, decisões compartilhadas com uma proprietária, ondas topológicas e critérios estáveis. Inclui criar, revisar e atualizar, com referências e templates próprios. A decomposição requer confirmação humana; no Strict ocorre depois de G2 e não substitui G3. O tracker é opcional e não recebe ready-for-agent automaticamente. O Standard conserva tasks.md como fonte de tarefas não individualizadas; o Strict conserva task.md individuais e índice derivado. Planos continuam sendo elaborados somente para a tarefa selecionada.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/to-tasks (SKILL.md blob 6aafa9d03eb26a5d71d6f517a64046d7a8fe5429). Adaptação própria, não instalação literal da skill original.

Somente sdd-tasks e sdd-workflow mudaram entre os módulos. Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente. Conflitos locais são preservados; EGM, setup Matt e execução real nos agentes ficam fora do escopo.

## Atualização v0.7.7 — Plan Task

A sdd-plan-task planeja apenas uma tarefa elegível, com método de prova por critério estável, cenário Dado/Quando/Então, test seams, contratos de API/BFF/eventos/tabelas e verificação de cobertura, arquivos/interfaces previstos, TDD, mudanças de dados, riscos e documentos afetados. O contrato é planejamento, não implementação. Mantém aprovação explícita da revisão atual no Strict; commit não equivale a aprovação e só é feito com autorização específica. Status Aguardando aprovação até liberação. Não cria planos futuros nem impõe arquivo separado no Light.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/plan-task (SKILL.md blob ebe313e1a89f102c926e00ebafb6a5e0f3a08742; formatos/plano.md db89c6e6e829e065935c0b99f2cf7f413151e477; formatos/contrato.md 72b42aa0d567f666504170efb087a6a9cfadaa5e). Adaptação própria.

Somente sdd-plan-task e sdd-workflow mudaram entre as skills. Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente. Conflitos locais são preservados; EGM, setup Matt Pocock e execução real nos agentes seguem pendentes.

## Atualização v0.7.8 — Implement

Nova skill sdd-implement com SKILL.md, references/verificacao.md e templates/pull-request.md. Delega TDD, simplify opcional e code-review, confere critérios/contratos, sincroniza documentos, executa verificações e entrega somente após G4 e as regras do projeto. O workflow mantém seleção de perfil/tarefa, gates e convergência da feature. Não exige commit de plano, não impõe PR, não faz commit/push/merge sem autorização. Se merge for obrigatório, tarefa permanece não concluída até confirmação. Ausência de skill ou baseline de revisão deve ser tratada explicitamente; nenhum resultado é simulado.

Referência: https://github.com/devfullcycle/imersao-ia1/blob/main/.claude/skills/implement/SKILL.md (blob 1f7619a73e99eac082c80e30767bbda09197af24). Adaptação própria.

O instalador passa a distribuir nove skills próprias e arquiva sdd-workflow v0.7.7 intacto; as sete outras skills ficam idênticas. Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente. Se houver conflito, preserve/reconcilie a instalação parcial antes de usar o fluxo. Simplify não é instalada; EGM, setup Matt e testes reais nos agentes continuam fora do escopo.

## Atualização v0.7.9 — Setup

Nova `sdd-setup` com `SKILL.md` e `templates/agents-section.md`. Configura apenas a adoção do Modular SDD, por inspeção e confirmação; delega a configuração de tracker/triagem/domínio de Matt Pocock respeitando a invocação manual. Não duplica `.scratch/` e `docs/features/`, não renomeia CONTEXT.md automaticamente, não cria documentos vazios. Em projetos com instruções existentes, reutiliza o arquivo canônico e preserva `## Agent skills`. Sem EGM compatível, G2 Strict continua exigindo revisão humana registrada. O setup não instala dependências, não autoriza implementação e pode ficar parcialmente configurado. `sdd-doctor` ainda não existe.

Referência consultada: https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills (SKILL.md blob 200b2da1d7b759971d3c2fa9a2f4aabfe671c9e0). Templates upstream de tracker local, domínio e triagem foram consultados, não copiados. A configuração personalizada do tracker precisa ser verificada com as skills consumidoras no agente real.

Atualize com `./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only`. Reinicie o agente; peça "Utilize sdd-setup para configurar este projeto, preservando os arquivos existentes". São dez skills próprias; o instalador também reconhece sdd-workflow v0.7.8 intacto. Conflitos locais permanecem preservados. O setup no projeto real, compatibilidade operacional com Matt Pocock/EGM e testes comportamentais ainda precisam de validação.

## Atualização v0.7.10 — Doctor

Nova `sdd-doctor` com `SKILL.md`, `scripts/doctor.sh` e `references/compatibility.md`. O instalador executa o mesmo script do pacote ao fim, por padrão, inclusive quando a instalação retorna parcial. `--no-doctor` desativa; `--dry-run` apenas informa o que faria. Falhas fatais anteriores interrompem a instalação. O código final preserva pendências de instalação e erros/avisos do diagnóstico (erro 1 prevalece sobre parcial 2). `--core-only` não baixa dependências e torna ausência de externas informativa, mas ainda identifica conflitos e configuração pendente. O script é somente leitura e não prova disponibilidade em sessão, nem fecha Quality Gates.

```bash
./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only
./install.sh --agent opencode --project "$HOME/code/sdd-test" --core-only --no-doctor
./skills/sdd-doctor/scripts/doctor.sh --agent opencode --project "$HOME/code/sdd-test"
```

Também pode pedir ao agente: "Utilize sdd-doctor para diagnosticar este projeto". O setup e o workflow encaminham diagnósticos para a skill quando apropriado. Onze skills próprias. Migração arquiva apenas setup e workflow v0.7.9 intactos; alterações locais preservadas. O EGM e a execução real dos agentes continuam pendentes de validação.

## Atualização v0.7.11 — integração independente

```bash
./install.sh --agent opencode --project "$HOME/code/sdd-test" --no-egm
./install.sh --agent opencode --project "$HOME/code/sdd-test" --no-matt
./install.sh --agent opencode --project "$HOME/code/sdd-test" --no-egm --no-matt
```

`--no-egm`, `--no-matt`, `--no-untangle` e `--no-ponytail` pulam somente a instalação selecionada; não removem skills/plugins existentes. Para a instalação de arquivos, `--core-only` equivale às quatro opções e não usa rede. O modo durável é escolhido no setup. Doctor continua padrão; `--no-doctor` desativa. As opções de exclusão tornam ausência de integrações informativa no doctor; avisos de preparação e origem namespaced continuam visíveis sem impedir instalação íntegra; conflitos e outros avisos podem retornar código 2. `--experimental-egm` é incompatível com `--no-egm`/`--core-only`. A revisão Matt fixada acima foi identificada em https://github.com/mattpocock/skills/commit/1fffdf0c54d934d4cde43044cdf7477ec5284dfd. Falha no clone/checkout Matt é parcial e preserva o núcleo.

No agente, execute `sdd-setup`; quando solicitado, invoque explicitamente `setup-matt-pocock-skills` e escolha tracker Other/personalizado para `docs/features/`. Preserve CONTEXT.md e GLOSSARY.md. A integração exige validação em sessão, incluindo TDD com seams confirmados e code-review com spec canônica, baseline e dois subagentes. `sdd-doctor` não aprova gates. Não faça downgrade do OpenCode. Suporte EGM V2 permanece não validado (https://github.com/google/elephant-goldfish-model/issues/282). Sem EGM compatível, G2 Strict exige revisão humana documentada. Migração reconhece as quatro skills alteradas da v0.7.10 e preserva alterações locais.

## Atualização v0.7.12 — preparação centralizada

Após instalar ou atualizar, reinicie o agente. A experiência padrão é: `install.sh` (doctor automático), `/sdd-setup` (preparação inteira) e `/sdd-workflow` (desenvolvimento). Quando o agente não oferecer slash command, peça explicitamente a skill pelo nome. A setup coordena diagnóstico contextual, configuração, Matt, EGM, Git e verificação final. Skills manual-only exigem ação do usuário; retome a setup depois da execução. Não há execução automática de commits ou de workflow. Baseline pode ser adiado até a revisão de código; gates futuros não são erros de setup. Não há alteração automática das instruções do projeto pelo instalador.

Atualizar somente o núcleo instalado no projeto de teste, sem rede nem reinstalar plugins/skills Matt:

```bash
./install.sh --agent claude-code --project "$HOME/code/sdd-test-claude" --core-only
```

`--core-only` não desinstala dependências externas. Depois de reiniciar, `/sdd-setup` para revisar/retomar a preparação existente; não repita configuração já válida. Use `/sdd-workflow` para começar ou continuar a demanda. O instalador arquiva as cópias intactas de setup, doctor e workflow v0.7.11 fora da pasta skills e preserva conflitos locais. Confira o diff Git antes de versionar atualizações ou backups.

Alterações: setup, template de instruções, referência de preparação, classificação contextual de gates no doctor, cabeçalho/encaminhamento do workflow e versão/migração do instalador. As demais oito skills permanecem idênticas. O inventário estático do doctor ainda não identifica todos os plugins ativos ou a precedência real entre agentes; essa análise continua contextual. EGM OpenCode V2 não está validado. O novo fluxo de setup ainda requer teste em agentes reais.

## Atualização v0.7.13 — menos cerimônia, mesmo rigor

Mantém 11 skills próprias, Light/Standard/Strict, G0–G4 e caminhos canônicos. Seleciona módulos e detalhamento por impacto, reversibilidade, dependências, criticidade e complexidade, sem subperfis. No Strict, requisitos aprovados (PRD ou seção equivalente na spec), G2 independente ou humano registrado, índice tasks.md, task.md e plan.md separados e G3 explícito por tarefa continuam obrigatórios. Agrupa aprovações relacionadas sem inferi-las. G4 exige evidências, não uma aprovação humana redundante. O workflow retoma automaticamente a próxima etapa própria elegível.

EGM: use parâmetros oficiais da versão instalada; em Claude Code 0.1.1 a validação anterior relatou suporte a `Step: 7` isolado. Confira os pré-requisitos antes de usar, preserve relatórios nativos, consolide review.md; G2 não é decidido pelo EGM. Na v0.7.14, limite do projeto de 2 execuções de revisão por gate (padrão), preservando o limite nativo de re-auditoria dentro de cada execução, e uma única checagem final focalizada; bloqueio restante exige decisão humana sem dispensar requisito obrigatório. Matt: preserve as skills upstream e restrições de invocação, Red → Green com refatoração na revisão conforme versão instalada, regressões nascidas verdes sem simulação e diff de code-review filtrado pelo plano.

Setup registra políticas duráveis e prepara comandos manuais completos. Commits locais por feature são opção explícita, desligada por padrão; push, PR e merge exigem autorização específica. Doctor lê versão, paths por agente e manifestos Claude quando Python 3 estiver disponível, distinguindo configuração de execução real. HLD, LLD e roadmap preservam comportamento. Veja CHANGELOG.md e VALIDATION.md para escopo e limitações.

### Testar sem alterar o projeto anterior

Crie um projeto separado de teste (o instalador exige que o diretório exista):

```bash
mkdir -p "$HOME/code/sdd-test-v014"
./install.sh --agent claude-code --project "$HOME/code/sdd-test-v014" --core-only --dry-run
./install.sh --agent claude-code --project "$HOME/code/sdd-test-v014" --core-only
```

`--core-only` não instala Matt nem EGM; use instalação padrão se desejar instalá-los e configure plugin manualmente quando exigido. Abra nova sessão no projeto e execute `/sdd-setup`, depois `/sdd-workflow`. Para OpenCode use `--agent opencode`; EGM V2 não é presumido. Não execute sobre o projeto antigo se quiser preservar sua evidência. A migração arquiva somente cópias intactas reconhecidas, preservando alterações locais e plugins.

Manutenção: `VERSION` é a fonte do release; execute `python3 scripts/sync-version.py` ao alterá-la e `python3 scripts/sync-version.py --check` para verificar. `DEPENDENCIES` guarda referências externas separadas. Testes locais da distribuição: `python3 -m unittest discover -s tests -v`.

## Atualização v0.7.14 — consolidação Claude + Codex

Base: variante Codex da v0.7.13. Incorpora os cinco pontos do relatório DEBATE.md: leitura de cabeçalhos legados pelo doctor, registro de autorização Git por feature no tasks.md, limites nativo/projeto do EGM separados, teste de referências internas e comando namespaced para cópias equivalentes. O doctor compara o conteúdo dos diretórios e informa as opções de origem sem mudar a preferência definida no projeto. Versão do módulo legado não é versão do pacote; ausência de declaração continua UNKNOWN.

A política Git permanece desligada por padrão. Quando habilitada, a autorização explícita fica no tasks.md da feature com ID, escopo, data, evidência e eventual revogação. Não autoriza G3, push, publicação de PR ou merge. Em Light sem tasks.md, peça autorização específica por commit.

Migração: os snapshots completos em migration/v0.7.13-codex e migration/v0.7.13-claude permitem arquivar módulos idênticos de ambas as variantes. Não sobrescreva alterações locais nem symlinks. Módulos com arquivos adicionais, inclusive metadados locais, podem gerar conflito conservador; revise manualmente. A v0.7.12 permanece reconhecida integralmente.

Para teste ou migração somente do núcleo, sem downloads de dependências externas:

```bash
./install.sh --agent claude-code --project "$HOME/code/sdd-test-v014" --core-only --dry-run
./install.sh --agent claude-code --project "$HOME/code/sdd-test-v014" --core-only
```

Crie o diretório antes de instalar. Use `--agent opencode` para o outro agente. Para instalar também integrações externas, retire `--core-only` após revisar as opções e autorizar as mudanças; confirme plugins e origem em sessão real.

Verificação offline: `python3 scripts/sync-version.py --check` e `python3 -m unittest discover -s tests -v`. Veja VALIDATION.md: testes de instalação não equivalem a validação das skills em agentes reais.

## Atualização v0.7.15 — Docker obrigatório e estrutura proporcional

Todos os perfis executam runtimes, geradores, dependências, testes, lint e build da aplicação dentro de containers. O host mantém Docker, Compose, Git e ferramentas do agente. Aplicação única na raiz com Compose direto; Full Stack independente ou múltiplos serviços em monorepo com `docker-compose.yml` raiz e `include` dos arquivos locais. Brownfield preserva equivalentes existentes e requer migração aprovada quando necessário. Não se cria frontend fictício, novos serviços ou documentos apenas por convenção. Consulte a referência `skills/sdd-setup/references/ambiente.md` para a política completa.

Migração v0.7.14: snapshots integrais das 11 skills; apenas cópias idênticas são arquivadas/atualizadas. Execute o instalador e depois `sdd-setup` para revisar a política canônica. Não se alteram aplicações, configurações ou plugins automaticamente; uma aplicação existente sem Docker requer demanda de migração aprovada. Sem daemon funcional, planejamento pode continuar, mas execução e G4 dependentes ficam pendentes.

## Desenvolvimento da v0.7.19

Distribuída como pre-release. O workflow carrega referências por etapa; análise estrutural Brownfield é obrigatória, com diagnóstico somente leitura. G2 usa um registro permanente por feature e relatórios temporários quando suportados. Automação não substitui aprovações humanas. Na instalação completa, Ponytail e Untangle seguem a política da seção de integrações acima; core-only mantém os procedimentos nativos. Consulte roadmap e backlog; não considere integrações comprovadas apenas por estas regras.

### Setup integrado Matt Pocock (MEL-042)

Execute `/sdd-setup` como ponto único de preparação. Quando Matt estiver disponível e selecionado, reutilize a configuração válida; delegue à skill oficial se invocável. Quando a oficial exigir invocação manual, o SDD Forge prepara o tracker, domínio e triagem aplicável com seu adaptador nativo, agrupa a aprovação dos diffs e grava apenas a configuração autorizada. Não altera a skill upstream nem simula sua execução. `/setup-matt-pocock-skills` permanece opção explícita ou exceção de compatibilidade, não etapa normal. Matt ausente ou dispensado não gera configuração fictícia. Preserve o baseline Git e as aprovações existentes; reinicie a sessão se necessário. O adaptador é orientado por instruções e conteúdos próprios, não um instalador ou script determinístico. A compatibilidade com as consumidoras deve ser verificada em sessão real.

### Validação de execução (v0.7.19 pre-release)

O sdd-implement usa um journal temporário privado (Python 3.10+) iniciado antes da implementação, com registro incremental, captura de comandos, códigos de saída e logs. O schema 3 oferece comandos tipados com associação automática (prepare, red, green, regression, preflight, bootstrap, verify), registro tipado de pareceres reais sem bloqueio (review-pass), test-write separado de change, múltiplos CA por evidência comprovada, ciclos Red–Green sucessivos por critério (fatias) e validação imediata. Preserva fingerprint do worktree Git (rastreados e não ignorados), horários/rejeições e tentativas falhas; close-manual registra exceção sem transformar check em sucesso. Sem Git ou alvo suportado, alternativa manual autorizada; não cobre arquivos ignorados nem prova independência. O workflow confere o handoff e registra G4 ATENDIDO/PENDENTE/BLOQUEADO; o modo JSON stdin legado é apenas diagnóstico. Não é sandbox, não intercepta ferramentas nem certifica autenticidade; a sessão deve confirmar os resultados reais. Não cria documento obrigatório por feature. O instalador retorna 0 para arquivos íntegros com apenas avisos de preparação/origem namespaced, 2 para instalação parcial/conflitos ou outros avisos do diagnóstico e 1 para erro impeditivo. O doctor normal mantém sua semântica. `--no-egm` não desativa plugins já instalados.

Context7 é opcional: priorize a instância autenticada identificável na sessão, evite repetir instância com falha de cota/autenticação e use fontes oficiais/código instalado como alternativa. O SDD não modifica configurações MCP pessoais. TEST-0719-01F Light aprovado com ressalvas pelo relatório de auditoria; ver VALIDATION.md. TEST-0719-02 a 05 aprovados, com ressalvas ou no escopo exercitado; TEST-0719-06 (OpenCode) não validado. Ver VALIDATION.md.
