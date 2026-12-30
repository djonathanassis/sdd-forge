---
name: sdd-implement
description: Executa uma tarefa ou mudança autorizada conforme seu plano, delega TDD e revisão, verifica critérios e contratos, sincroniza documentos e prepara entrega sem antecipar a conclusão. Use após planejamento ou para retomar uma implementação elegível.
---

<!-- Modular SDD release: 0.7.23 -->
# SDD IMPLEMENT — execução de uma tarefa

Módulo do Modular SDD v0.7.23, inspirado em implement da Full Cycle. Entrada via sdd-workflow; em pedido direto sem entrada confirmada retome sdd-workflow antes de escrever. Execute só a tarefa escolhida. Não substitui tdd, code-review nem a revisão de design G2.

## 0. Preflight: antes da primeira escrita, em todos os perfis (inclusive Light)

`S` é o caminho absoluto de `scripts/check-execution.py` desta skill. Na raiz Git do projeto, com o plano já apresentado:

1. `python3 "$S" active --root .` (com `--task F001-T001`, se houver ID). Código 0: `J` é o journal mostrado; não rode `init`, mas cumpra os passos 2 a 4 que faltarem. Código 1: abra um no passo 2. Código 2 ou 3: siga a mensagem (só docs sem tarefa: sem journal); na dúvida, pergunte.
2. Leia `references/evidencias.md` integralmente uma vez, sem limite fixo de linhas, e, sem journal aberto, rode o `init` (cria `J`) com `--integrations` conforme o AGENTS.md e `--profile` conforme o G0.
3. No modo completo, invoque a skill `ponytail` e rode `python3 "$S" ponytail "$J" --ref "invocação, origem e nível"`.
4. Havendo CA automatizável, invoque a skill `tdd` e rode `python3 "$S" tdd "$J" --ref "skill e seam"`.

Só então escreva: teste e depois código. Sem journal não há implementação, nem em mudança pequena (exceção: alternativa manual autorizada); sem close não há tarefa Concluída.

## 1. Contexto e autorização

- Identifique perfil e tarefa por ID, caminho ou referência inequívoca; informe título e escopo. Leia instruções locais, tarefa canônica, requisitos/spec, plano, critérios, decisões compartilhadas, HLD/LLD/ADRs e review.md pertinentes. Inspecione código, testes, comandos, git status e branch. Preserve alterações alheias; não exija Git onde não existe.
- **Light:** critérios com IDs, tipos e prova prevista, e plano curto (ticket ou registro no chat, apresentado antes de codificar). **Standard:** spec aprovada, tarefa de tasks.md ou individualizada e plano proporcional. **Strict:** task.md, plan.md atual explicitamente aprovado e evidência de G1/G2/G3. Reutilize equivalentes existentes.
- Pare antes de escrever se houver predecessora ou decisão compartilhada pendente, autorização ausente, plano desatualizado, critério insuficiente ou conflito de escopo; encaminhe a sdd-plan-task ou workflow, sem alterar o plano por conta própria. A autorização não se estende às próximas tarefas.
- Confirme tdd e code-review invocáveis, com pré-requisitos e origem Matt conferidos (seção Origem Matt focalizada do sdd-doctor). Invoque os revisores obrigatórios sem pedir de novo, salvo restrição real da ferramenta. Módulo ausente: solicite preparação ou alternativa manual autorizada; não simule skill, revisão independente ou testes. Simplify é opcional.
- Não instale ferramentas, crie commits ou altere configuração sem autorização. Se mudanças alheias impedirem um diff confiável, pare e peça isolamento seguro; nunca as reverta.
- Refatoração estrutural Brownfield autorizada, no modo completo, usa Untangle conforme evidencias.md; core-only usa procedimento nativo. Pause a etapa se a integração exigida faltar.

### Ambiente de execução obrigatório

- Confirme Compose v2, daemon/contexto autorizado e serviços planejados. Runtimes e gerenciadores de pacotes da aplicação não rodam no host, inclusive para sondagens, geradores, TDD, lint ou build; sem fallback nativo. Sem Docker funcional, bloqueie a execução dependente e reporte.
- Prefira `docker compose run --rm` para comandos avulsos (adicione `--no-deps` somente se independentes de outros serviços) e `docker compose exec` para serviços em execução. Antes de executar Compose, revise os arquivos; use `docker compose config --quiet`, sem imprimir segredos.
- Crie só os arquivos de infraestrutura aprovados. Preserve volumes e dados: `down -v`, prune, Docker socket montado ou contexto remoto exigem autorização específica.
- Antes de scaffolds, geradores ou ferramentas que possam criar instruções ou artefatos, obtenha `references/scaffolds.md` via read do journal. Inventarie antes/depois e descarte apenas saídas exclusivas comprovadamente descartáveis.

## 2. Construir

**Ordem obrigatória:** plano apresentado → preflight → bootstrap autorizado, sem comportamento de produto → por fatia: teste, Red natural, código, Green. Os detalhes e as exceções estão em evidencias.md: Red por CA, ambiente por execução real, delta conferido e comandos tipados.

- Confira a seção `Evidências e bloqueios` na tarefa, se houver arquivo, antes do journal. Registre Em andamento na tarefa canônica ao iniciar, e na feature do roadmap/backlog quando existir. Em Light não imponha status ou arquivos novos.
- Estabeleça baseline quando pertinente (especialmente Brownfield) e registre falhas preexistentes.
- Chame tdd para critérios automatizáveis com IDs, cenários, testes previstos, seams e contratos. Reutilize a confirmação dos seams do plano atual; sem ela, solicite antes de escrever testes. Siga a skill instalada (na versão Matt validada, Red → Green, com refatoração na revisão).
- Teste que nasce verde por comportamento existente é regressão: não remova código funcional, não fabrique falha e não apresente teste escrito depois como TDD. Sem o Red esperado, investigue.
- Decisão material fora do plano, mudança de contrato, requisito, critério ou decisão compartilhada, ou risco novo: pare a parte afetada, informe impacto, opções e recomendação e devolva à fonte dona e ao workflow. No Strict, retome só após nova aprovação explícita. Não edite critérios nem plano para justificar código.

## 3. Revisar

Só agora obtenha `references/revisao.md` via read do journal. Ordem: read revisao → documentos sincronizados → pré-checagem, com a suíte no alvo → evidência por CA e status canônico → review-start → code-review com os dois eixos, terminando com `SDD-TARGET: <alvo>` e `SDD-REVIEW: PASS` ou `SDD-REVIEW: BLOCKED` → review-result. Qualquer delta coberto invalida o alvo e exige nova rodada.

## 4. Conferir, sincronizar e verificar

- Após a revisão, obtenha `references/verificacao.md` via read do journal antes de bootstrap limpo ou verificação G4. O agente que encerra a tarefa executa a verificação completa, aguarda resultados reais e reexecuta após correções.
- Sincronize documentos **antes** da rodada final; se ainda precisar alterá-los, volte à revisão. HLD/LLD: sdd-hld/sdd-lld em modo atualizar quando houver mudança ou item planejado entregue; spec/PRD só para decisões explicitamente aprovadas, revalidando gates se material. Não altere plan.md aprovado.
- Status e evidência ficam na fonte canônica: task.md no Strict (sem duplicar no índice); entrada de tasks.md ou task.md no Standard; registro existente no Light. Não registre nela estado transitório do Git (“Sem commit”, hash, push).
- Após close, só status/evidência de entrega previstos, por snapshot e record-delivery conforme evidencias-casos.md, com check atual antes de Git ou avanço.
- G4 só é atendido com critérios, contratos, testes aplicáveis e documentação verificados, sem impedimentos nem evidências obrigatórias pendentes. Só o workflow registra G4.
- Emita o handoff com o resumo fiel de evidencias.md e devolva o controle ao sdd-workflow na mesma sessão, sem pedir novo comando ao usuário nem reiniciar G0–G3.

## 5. Entregar

- Com G4 pendente, não use “pronto”, não solicite commit de entrega e não avance; mantenha Em andamento ou Bloqueada, com evidências e próximos passos. Não marque critérios sem prova.
- Com G4 atendido, marque os critérios comprovados e conclua a tarefa só quando a política de entrega também estiver satisfeita (merge, se exigido); aguardando merge, mantenha o status não concluído e registre a condição. Não imponha PR/merge onde não se aplica.
- A feature só é Concluída após todos os critérios e a integração validados pelo sdd-workflow; não conclua por contagem de tarefas.
- **Commit** exige autorização específica ou a política por feature vigente em `tasks.md`; `continue`, `prosseguir`, `ok` ou silêncio não são autorização Git (regras no workflow). Ao pedir, liste os caminhos exatos e sua contagem. Após o stage, compare `git diff --cached --name-only --no-renames` com a lista: caminho a mais ou a menos (na política por limites, fora dos limites) interrompe e exige nova autorização. Confira o conteúdo staged e a entrega pós-commit conforme evidencias-casos.md. Não inclua alterações alheias.
- Push, publicação de PR e merge sempre exigem autorização específica; sem push forçado nem merge por inferência. Nunca feche issues automaticamente. Ação exigida e não autorizada é reportada como pendência.
- Para PR solicitado ou previsto, use `templates/pull-request.md`. Sem PR, informe resumo conciso, resultados e limitações.

Referência: https://github.com/devfullcycle/imersao-ia1/blob/main/.claude/skills/implement/SKILL.md (blob 1f7619a73e99eac082c80e30767bbda09197af24). Adaptação própria, sem instalar a skill original.
