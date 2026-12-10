---
name: sdd-implement
description: Executa uma tarefa ou mudança autorizada conforme seu plano, delega TDD e revisão, verifica critérios e contratos, sincroniza documentos e prepara entrega sem antecipar a conclusão. Use após planejamento ou para retomar uma implementação elegível.
---
# SDD IMPLEMENT — execução de uma tarefa

Módulo do Modular SDD v0.7.8, inspirado em implement da Full Cycle. Pode ser chamado diretamente ou pelo sdd-workflow. O workflow controla o projeto, perfil, gates anteriores e seleção da próxima tarefa; esta skill executa somente a mudança selecionada. Não substitui tdd, code-review nem a revisão de design G2.

## 1. Contexto e autorização

- Identifique o perfil e a tarefa por ID, caminho ou referência inequívoca; informe título e escopo. Leia AGENTS.md e instruções locais, tarefa canônica, requisitos/spec, plano, critérios e decisões compartilhadas, HLD/LLD/ADRs e review.md pertinentes. Inspecione código, testes, comandos, git status e branch quando houver Git. Preserve alterações alheias; não exija Git onde não existe.
- Light: critérios verificáveis e plano curto alinhado (ticket ou registro existente); Standard: spec aprovada e tarefa de tasks.md ou individualizada, plano proporcional; Strict: task.md, plan.md atual explicitamente aprovado e evidência dos gates G1/G2/G3. Reutilize equivalentes existentes; não crie documentos cerimoniais.
- Pare antes de escrever código se predecessoras ou decisões compartilhadas estiverem pendentes, autorização ausente, plano materialmente desatualizado, critérios insuficientes ou conflito de escopo. Commit não comprova aprovação. Encaminhe a sdd-plan-task ou workflow, sem alterar o plano por conta própria. A autorização não se estende às próximas tarefas; ondas não autorizam paralelismo.
- Descubra se tdd e code-review podem ser efetivamente invocadas e se seus pré-requisitos (setup, baseline/diff, permissões) existem. Se faltar módulo obrigatório, explique e solicite autorização para procedimento manual equivalente ou preparação dos pré-requisitos; não simule skill, revisão independente ou testes. Simplify é opcional, use somente se disponível e compatível. Não instale ferramentas, crie commits ou altere configuração sem autorização. Quando houver mudanças alheias que impossibilitem um diff confiável, pare e peça isolamento seguro; nunca reverta essas mudanças.

## 2. Construir

- Registre Em andamento na tarefa canônica somente ao iniciar trabalho autorizado; atualize o status da feature no roadmap/backlog quando existir e for pertinente. Em Light não imponha status ou arquivos novos.
- Estabeleça baseline quando pertinente (especialmente Brownfield); registre falhas preexistentes e limitações. Chame tdd para critérios automatizáveis, fornecendo IDs, cenários, testes previstos, seams e contratos. Reutilize a confirmação explícita dos seams do plano atual; se não confirmados, solicite confirmação antes de escrever testes. Se a skill exigir confirmação adicional, respeite-a. Execute incrementos Red → Green → Refactor e testes focalizados conforme AGENTS.md. Não duplique as instruções internas da skill. Nomes e caminhos previstos podem mudar sem alterar comportamento/contrato. Para critérios manuais ou documentais, siga a evidência definida; não crie testes artificiais.
- Pare a parte afetada se surgir decisão material fora do plano, alteração de contrato, requisito, critério, decisão compartilhada ou risco relevante novo. Informe impacto, opções e recomendação; devolva à fonte dona (PRD/spec/HLD/LLD/ADR/tarefa) e ao workflow para revalidar gates e plano. No Strict, retome só após nova aprovação explícita da revisão atual. Não edite critérios/plano para justificar código, nem tome decisões pertencentes a outra tarefa. Não amplie escopo em refatorações.

## 3. Revisar

- Inspecione o diff da tarefa contra baseline adequado, incluindo alterações não commitadas quando a ferramenta permitir. Use simplify se disponível, depois code-review conforme seu modo e instruções. Forneça o fixed point Git resolvível, a spec canônica por caminho (e tarefa/plano pertinentes), a configuração do tracker e o escopo da tarefa. Verifique se o diff incluindo untracked é não vazio e isolado. Respeite os dois eixos Standards e Spec em subagentes de contexto fresco; se indisponíveis, declare limitação e não atribua revisão independente à skill. Se a revisão exigir um commit ou baseline que não existe, não o crie automaticamente: solicite autorização específica ou use alternativa manual autorizada, com limitação declarada. Não misture alterações do usuário no diff nem finja revisão independente.
- Avalie achados, corrija os pertinentes dentro do escopo e reexecute testes afetados. Registre achados resolvidos, justificativas e pendências; escale decisões materiais como na etapa 2. Achados bloqueantes não permitem conclusão. Se código mudar após revisão, revise o delta relevante novamente.

## 4. Conferir, sincronizar e verificar

Leia `references/verificacao.md` nesta etapa. Confira cada critério e contrato contra o código e evidências reais, incluindo regressões, segurança, compatibilidade e dados quando aplicáveis. Corrija divergência ou escale; não esconda falhas.

Sincronize apenas documentos afetados: sdd-hld/sdd-lld em modo atualizar quando houver mudança ou item planejado entregue; sdd-spec/sdd-prd e demais fontes apenas para decisões explicitamente aprovadas, revalidando gates se material. Não copie contratos existentes nem edite artefatos gerados manualmente. Mantenha task.md como fonte de status/evidência no Strict; no Standard, use entrada canônica de tasks.md ou task.md individualizado; no Light use registro existente. Não duplique status no índice Strict. Atualize somente fatos comprovados; não altere plan.md aprovado como efeito colateral.

Execute a verificação completa definida pelo projeto após código, revisões e sincronização, sob responsabilidade do agente que encerra a tarefa; aguarde resultados reais. Reexecute se houver correções. Registre comandos, resultados e limitações no artefato canônico, sem segredos. G4 só é atendido com critérios, contratos, testes aplicáveis e documentação verificados, sem impedimentos materiais ou evidências obrigatórias pendentes. Verifique novamente os itens afetados por alterações posteriores.

## 5. Entregar

- Se G4 estiver pendente, mantenha Em andamento ou Bloqueada conforme o motivo, com evidências e próximos passos. Não marque critérios sem prova. Quando G4 for atendido, marque critérios comprovados; conclua a tarefa apenas quando também forem satisfeitas as regras de entrega do projeto (merge, se exigido). Se aguardar merge, mantenha o status não concluído, registre a condição e informe que está pronta para entrega; retome para confirmar merge antes da conclusão. Não imponha PR/merge onde não se aplica. Se a política exigir status de conclusão no diff do PR, não trate esse status como conclusão efetiva antes do merge; coordene o registro conforme a convenção do projeto.
- A feature só é Concluída após todos os critérios e integração da funcionalidade validados, tarefas necessárias concluídas e política de entrega atendida. Devolva evidências ao sdd-workflow para validar a funcionalidade e atualizar roadmap/backlog via sdd-roadmap quando aplicável; não conclua por contagem de tarefas.
- Commit, push, publicação de PR e merge exigem autorização específica para cada operação, ou política explicitamente autorizada aplicável. Não faça commit automático, não inclua alterações alheias, não faça push forçado nem merge por inferência. Revise status/diff e conteúdo staged antes de commit autorizado. Nunca feche issues automaticamente. Se a política de entrega exigir ação ainda não autorizada, reporte pendência.
- Para preparar PR solicitado ou previsto pela política de entrega, use `templates/pull-request.md`; o corpo referencia evidências por critério, testes, contratos, documentos e riscos. Preparar texto não autoriza push/abertura. Se não houver PR, informe resumo conciso, resultados e limitações. Pare após a tarefa; o workflow decide o próximo passo.

Referência: https://github.com/devfullcycle/imersao-ia1/blob/main/.claude/skills/implement/SKILL.md (blob 1f7619a73e99eac082c80e30767bbda09197af24). Adaptação própria, sem instalar a skill original.
