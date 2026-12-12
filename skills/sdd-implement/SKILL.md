---
name: sdd-implement
description: Executa uma tarefa ou mudança autorizada conforme seu plano, delega TDD e revisão, verifica critérios e contratos, sincroniza documentos e prepara entrega sem antecipar a conclusão. Use após planejamento ou para retomar uma implementação elegível.
---

<!-- Modular SDD release: 0.7.19 -->
# SDD IMPLEMENT — execução de uma tarefa

Módulo do Modular SDD v0.7.19, inspirado em implement da Full Cycle. Pode ser chamado diretamente ou pelo sdd-workflow. O workflow controla o projeto, perfil, gates anteriores e seleção da próxima tarefa; esta skill executa somente a mudança selecionada. Não substitui tdd, code-review nem a revisão de design G2.

## 1. Contexto e autorização

- Identifique o perfil e a tarefa por ID, caminho ou referência inequívoca; informe título e escopo. Leia AGENTS.md e instruções locais, tarefa canônica, requisitos/spec, plano, critérios e decisões compartilhadas, HLD/LLD/ADRs e review.md pertinentes. Inspecione código, testes, comandos, git status e branch quando houver Git. Preserve alterações alheias; não exija Git onde não existe.
- Light: critérios verificáveis e plano curto alinhado (ticket ou registro no chat, apresentado antes de codificar); Standard: spec aprovada e tarefa de tasks.md ou individualizada, plano proporcional; Strict: task.md, plan.md atual explicitamente aprovado e evidência dos gates G1/G2/G3. Reutilize equivalentes existentes; não crie documentos cerimoniais.
- Pare antes de escrever código se predecessoras ou decisões compartilhadas estiverem pendentes, autorização ausente, plano materialmente desatualizado, critérios insuficientes ou conflito de escopo. Commit não comprova aprovação. Encaminhe a sdd-plan-task ou workflow, sem alterar o plano por conta própria. A autorização não se estende às próximas tarefas; ondas não autorizam paralelismo.
- Descubra se tdd e code-review podem ser efetivamente invocadas e se seus pré-requisitos (setup, baseline/diff, permissões) existem. Se faltar módulo obrigatório, explique e solicite autorização para procedimento manual equivalente ou preparação dos pré-requisitos; não simule skill, revisão independente ou testes. Simplify é opcional, use somente se disponível e compatível. Não instale ferramentas, crie commits ou altere configuração sem autorização. Quando houver mudanças alheias que impossibilitem um diff confiável, pare e peça isolamento seguro; nunca reverta essas mudanças.

### Ambiente de execução obrigatório

Antes de rodar runtimes, confirme a política Docker, Compose v2, daemon/contexto autorizado e serviços planejados. Se a tarefa introduzir infraestrutura, crie apenas os arquivos aprovados (Dockerfile/.dockerignore e Compose, direto ou modular conforme arquitetura); execute bootstrap e geradores dentro de containers, inclusive antes de existir serviço persistente. Não use runtimes nem gerenciadores de pacotes da aplicação no host, inclusive para sondagens, TDD, lint ou build. Prefira `docker compose run --rm` para comandos avulsos (adicione `--no-deps` somente se independentes de outros serviços) e `docker compose exec` para serviços em execução, com nomes reais; sem fallback nativo. Sem Docker funcional, bloqueie a execução dependente e reporte. Preserve volumes e dados, não use `down -v`, prune, Docker socket montado ou contexto remoto sem autorização específica. Inspecione instruções geradas pelos scaffolds conforme a seção abaixo, sem seguir políticas conflitantes ou instalar dependências não aprovadas. Antes de executar Compose, revise arquivos e referências confiáveis; use `docker compose config --quiet` sem imprimir segredos. Registre resultados reais no G4.

### Geradores e saídas temporárias

Antes de usar scaffolds, geradores ou ferramentas que possam criar instruções ou artefatos, leia `references/scaffolds.md`. Inventarie antes/depois, preserve alterações alheias, resolva conflitos materiais antes de seguir e descarte apenas saídas exclusivas comprovadamente descartáveis. Reutilize esse checklist no G4.

## 2. Construir

Aplique Ponytail quando presente e compatível: escolha a menor solução que satisfaça critérios e contratos, reutilize código e evite dependências/abstrações especulativas. Não use simplificação para omitir TDD aplicável, revisão de código, verificações, evidências ou autorizações. Não trate um hook como execução de skill.

- Registre Em andamento na tarefa canônica somente ao iniciar trabalho autorizado; atualize o status da feature no roadmap/backlog quando existir e for pertinente. Em Light não imponha status ou arquivos novos.
- Estabeleça baseline quando pertinente (especialmente Brownfield); registre falhas preexistentes e limitações. Chame tdd para critérios automatizáveis, fornecendo IDs, cenários, testes previstos, seams e contratos. Reutilize a confirmação explícita dos seams do plano atual; se não confirmados, solicite confirmação antes de escrever testes. Se a skill exigir confirmação adicional, respeite-a. Siga a skill tdd instalada: na versão Matt validada, Red → Green e refatoração na revisão; testes focalizados conforme AGENTS.md. Registre se o teste falhou naturalmente ou nasceu verde por comportamento existente, sem remover código funcional para fabricar Red. Não duplique as instruções internas da skill. Nomes e caminhos previstos podem mudar sem alterar comportamento/contrato. Para critérios manuais ou documentais, siga a evidência definida; não crie testes artificiais.
- Pare a parte afetada se surgir decisão material fora do plano, alteração de contrato, requisito, critério, decisão compartilhada ou risco relevante novo. Informe impacto, opções e recomendação; devolva à fonte dona (PRD/spec/HLD/LLD/ADR/tarefa) e ao workflow para revalidar gates e plano. No Strict, retome só após nova aprovação explícita da revisão atual. Não edite critérios/plano para justificar código, nem tome decisões pertencentes a outra tarefa. Não amplie escopo em refatorações. Defeito de tarefa concluída aciona o procedimento de exceção do workflow.

## 3. Revisar

Leia `references/revisao.md` antes de code-review: baseline, diff isolado, escopo, dois eixos independentes quando exigidos, tratamento dos achados e verificação do delta. Respeite a skill externa disponível, não simule revisão; bloqueios ou revisão obrigatória pendente impedem G4.

## 4. Conferir, sincronizar e verificar

Leia `references/verificacao.md` nesta etapa. Confira cada critério e contrato contra o código e evidências reais, incluindo regressões, segurança, compatibilidade e dados quando aplicáveis. Corrija divergência ou escale; não esconda falhas.

Sincronize apenas documentos afetados: sdd-hld/sdd-lld em modo atualizar quando houver mudança ou item planejado entregue; sdd-spec/sdd-prd e demais fontes apenas para decisões explicitamente aprovadas, revalidando gates se material. Não copie contratos existentes nem edite artefatos gerados manualmente. Mantenha task.md como fonte de status/evidência no Strict; no Standard, use entrada canônica de tasks.md ou task.md individualizado; no Light use registro existente. Não duplique status no índice Strict. Atualize somente fatos comprovados; não altere plan.md aprovado como efeito colateral.

Execute a verificação completa definida pelo projeto após código, revisões e sincronização, sob responsabilidade do agente que encerra a tarefa; aguarde resultados reais. Reexecute se houver correções. Registre por critério categoria (novo/regressão), ocorrência de Red natural ou teste nascido verde, comandos, resultados e limitações no artefato canônico, sem segredos. G4 só é atendido com critérios, contratos, testes aplicáveis e documentação verificados, sem impedimentos materiais ou evidências obrigatórias pendentes. Verifique novamente os itens afetados por alterações posteriores.

Ao retornar ao workflow com G4 comprovado e política de entrega satisfeita, encaminhe automaticamente a próxima tarefa elegível para planejamento; nunca estenda autorização da tarefa atual. Resuma evidência por critério, comando, código de saída e alvo verificado; não reproduza logs completos salvo necessidade.

## 5. Entregar

- Se G4 estiver pendente, mantenha Em andamento ou Bloqueada conforme o motivo, com evidências e próximos passos. Não marque critérios sem prova. Quando G4 for atendido, marque critérios comprovados; conclua a tarefa apenas quando também forem satisfeitas as regras de entrega do projeto (merge, se exigido). Se aguardar merge, mantenha o status não concluído, registre a condição e informe que está pronta para entrega; retome para confirmar merge antes da conclusão. Não imponha PR/merge onde não se aplica. Se a política exigir status de conclusão no diff do PR, não trate esse status como conclusão efetiva antes do merge; coordene o registro conforme a convenção do projeto.
- A feature só é Concluída após todos os critérios e integração da funcionalidade validados, tarefas necessárias concluídas e política de entrega atendida. Devolva evidências ao sdd-workflow para validar a funcionalidade e atualizar roadmap/backlog via sdd-roadmap quando aplicável; não conclua por contagem de tarefas.
- Commit local exige autorização específica ou política opcional de commits por feature explicitamente autorizada para esta feature e registrada no `tasks.md` canônico (ID, escopo/limites de arquivos, data, evidência real, eventual revogação). `continue`, `prosseguir`, `ok` ou silêncio não são autorização Git. Confirme a ação nomeada e escopo real antes de stage/commit; confira que a autorização está vigente e cobre os arquivos staged; sem registro válido, solicite autorização específica. Depois de G4, dentro dessa autorização, não repita a pergunta. Push, publicação de PR e merge sempre exigem autorização específica. Sem autorização local aplicável, não faça commit automático; não inclua alterações alheias, não faça push forçado nem merge por inferência. Revise status/diff e conteúdo staged antes de commit autorizado. Nunca feche issues automaticamente. Se a política de entrega exigir ação ainda não autorizada, reporte pendência.
- Para preparar PR solicitado ou previsto pela política de entrega, use `templates/pull-request.md`; o corpo referencia evidências por critério, testes, contratos, documentos e riscos. Preparar texto não autoriza push/abertura. Se não houver PR, informe resumo conciso, resultados e limitações. Pare após a tarefa; o workflow decide o próximo passo.

Referência: https://github.com/devfullcycle/imersao-ia1/blob/main/.claude/skills/implement/SKILL.md (blob 1f7619a73e99eac082c80e30767bbda09197af24). Adaptação própria, sem instalar a skill original.
