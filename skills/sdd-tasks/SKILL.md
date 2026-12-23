---
name: sdd-tasks
description: Decompõe specs em fatias verticais tracer bullet, com critérios verificáveis, bloqueios, decisões compartilhadas e ondas de execução. Cria, revisa e atualiza tarefas do Modular SDD.
---

<!-- Modular SDD release: 0.7.21 -->
# SDD TASKS — decomposição incremental

Módulo do Modular SDD v0.7.21, inspirado na skill to-tasks da Full Cycle. Invocável diretamente ou pelo sdd-workflow. Não implemente código, não planeje tecnicamente todas as tarefas nem publique automaticamente no tracker.

## Modo e entradas

Em pedido direto de criação ou atualização sem entrada confirmada, retome sdd-workflow; consulta somente leitura é exceção. Confirme a funcionalidade selecionada no planejamento vigente ou registro local autorizado, a revisão vigente das fontes e as aprovações aplicáveis. Se os pré-requisitos estiverem pendentes, não crie nem atualize tarefas.

Leia AGENTS.md e instruções locais, spec.md, PRD quando houver, GLOSSARY.md, ADRs, HLD/LLD pertinentes, review.md quando aplicável e contexto/código/testes afetados. Reutilize documentos equivalentes e caminhos existentes. G1 deve estar atendido e, no Strict, G2 concluído com revisão independente compatível ou humana registrada. Não invente evidências; se faltar requisito ou decisão bloqueante, devolva à etapa responsável. Uma conversa, plano ou issue pode complementar a spec, nunca substituir os pré-requisitos do perfil. Leia referências explicitamente fornecidas e comentários relevantes quando acessíveis; relate limitações. Indique em cada tarefa as aplicações afetadas e leia o AGENTS.md de cada uma.

| Modo | Quando | Leia |
| --- | --- | --- |
| Criar | Decomposição nova | references/decompor.md e references/dependencias.md |
| Revisar | Revisão solicitada de tarefas existentes | references/revisar-atualizar.md e references/dependencias.md |
| Atualizar | Mudança aprovada, divisão, junção, reordenação ou ajuste de bloqueios | references/revisar-atualizar.md e references/dependencias.md |

Leia os templates apenas para os artefatos pertinentes. Não reinicie descoberta nem repita perguntas respondidas. Reutilize a decomposição aprovada se continua válida; não recrie tarefas já existentes.

## Regras centrais

- Proponha todas as tarefas necessárias da funcionalidade selecionada, da primeira fatia até os critérios finais, inclusive integração quando necessária. Não crie tarefas de outras funcionalidades nem amplie o escopo aprovado.
- Prefira fatias verticais estreitas que entreguem comportamento de ponta a ponta, passando pelas camadas realmente necessárias e incluindo testes. Não separe automaticamente por banco, API, front-end e testes. Cada tarefa deve caber razoavelmente em uma sessão nova e ser demonstrável/verificável sem depender de trabalho futuro não declarado.
- Procure prefactoring necessário e pequeno; mantenha comportamento e testes, justifique a exceção e coloque-o antes das tarefas dependentes. Para refatorações amplas, use expandir–migrar–contrair quando necessário; consulte references/decompor.md.
- Use IDs estáveis F001-T001 e critérios locais estáveis (por exemplo F001-T001-CA01), sem reaproveitar IDs removidos. Referencie HU/RF/RN/CA do PRD/spec, na fonte dona dos CA, sem inventar requisitos nem duplicar requisitos globais. Critério local é evidência verificável da entrega da tarefa, não nova regra de produto. Marque critérios novos e de regressão do contrato compartilhado; estes podem nascer verdes.
- Bloqueios expressam predecessoras realmente necessárias. Registre condições externas separadamente (ex.: commit autorizado, aprovação), com condição de resolução; não crie dependência fictícia. Analise também decisões compartilhadas (contratos, campos, formatos, regras): atribua uma única tarefa proprietária e bloqueie as consumidoras, ou encadeie tarefas. Não confunda conflito de arquivo com dependência semântica. Decisões de produto/design ainda não aprovadas retornam à fonte dona e reabrem os gates afetados; não delegue sua aprovação à implementação.
- Calcule ondas por ordenação topológica, detecte ciclos, referências ausentes e autobloqueios. Ondas indicam possibilidade estrutural, nunca autorização automática para executar em paralelo. Recalcule após mudanças.
- Apresente títulos, entregas, bloqueios, critérios, cobertura, ondas e decisões compartilhadas. Confirme granularidade, dependências e proprietários; aguarde aprovação humana da decomposição antes de consolidar. Ela não equivale a G3. O workflow pode coordenar rascunho do primeiro plano elegível condicionado à aprovação da quebra, apresentando ambas as decisões juntas, sem planejar tarefas futuras.

## Persistência por perfil

- Light: plano curto conforme workflow; não imponha tasks.md nem pasta tasks/.
- Standard: tasks.md é fonte de verdade das tarefas não individualizadas (escopo, dependências, status, critérios e evidências). Se individualizar, substitua a duplicação por links.
- Strict: tasks.md é índice de IDs, títulos, links e ordem/ondas derivadas; cada tasks/<id>-<slug>/task.md é fonte de verdade de escopo, status, dependências, decisões atribuídas/consumidas, critérios e evidências. Persista todas as tarefas da decomposição aprovada em task.md individuais. O índice pode conter referências a dependências/decisões, não uma segunda definição manual. A lista de ondas é derivada dos documentos donos e deve ser recalculada ao mudar a estrutura. Não crie plan.md antecipado para tarefas futuras; o primeiro plano em proposta agrupada é rascunho condicionado à decomposição; sdd-plan-task planeja apenas a tarefa selecionada e elegível.
- Use templates/tasks.md e templates/task.md. Preserve status e histórico existentes; tarefas novas iniciam A fazer (ou Bloqueada com motivo concreto), nunca Concluída nem ready-for-agent. Dependências e aprovações determinam elegibilidade. Não marque conclusão sem evidências de testes e critérios atendidos.
- Tracker opcional, somente com autorização e configuração; mantenha arquivos locais como fonte padrão. Registre link/ID da issue e bloqueios nativos quando disponíveis, sem duplicar conteúdo canônico, sem fechar/modificar issue pai automaticamente e sem criar .scratch como segunda fonte. Não aplique ready-for-agent automaticamente: respeite G3 e demais gates. Se tracker inacessível, informe e mantenha trabalho local.

## Saída e validação

Registre em `tasks.md` a autorização opcional de commits locais por feature, somente se concedida explicitamente: ID, escopo/limites de arquivos, data, evidência real e eventual revogação; padrão não concedida. Não confunda autorização Git com aprovação da decomposição ou G3. Grave somente após confirmação da quebra; registre aprovação real, cobertura, lacunas, decisões e ordem. Valide que toda exigência da spec tem cobertura ou exceção explícita aceita, que não há escopo novo, ciclos, IDs duplicados ou decisões órfãs. Mudança material invalida aprovações e planos afetados; não altere histórico concluído silenciosamente. Confirme correspondência entre índice e tarefas donas, cobertura semântica e verificação estrutural conforme references/decompor.md. Encaminhe próxima tarefa elegível ao sdd-plan-task; entre as pendentes, se nenhuma tarefa estiver elegível, informe o bloqueio, sem criar plano nem trocar de funcionalidade por conta própria; se todas estiverem concluídas, encaminhe à validação integrada da funcionalidade. No Strict, G3 exige plano individual aprovado, dependências concluídas e critérios alinhados. Não execute código nem commits automaticamente. G4 continua exigindo testes e sincronização documental.

Referência: https://github.com/devfullcycle/imersao-ia1/blob/main/.claude/skills/to-tasks/SKILL.md (blob 6aafa9d03eb26a5d71d6f517a64046d7a8fe5429). Adaptação própria.
