---
name: sdd-prd
description: Cria, revisa e atualiza requisitos de produto de uma funcionalidade, com descoberta, personas, histórias de usuário, regras de negócio, critérios de aceitação verificáveis e riscos de produto. Use quando pedirem PRD ou detalhamento funcional de uma entrega.
---

<!-- Modular SDD release: 0.7.21 -->
# SDD PRD — requisitos de produto

Módulo Modular SDD v0.7.21, inspirado na skill PRD da Full Cycle. Respeite Light, Standard, Strict e os gates aplicáveis. Em pedido direto de criação ou atualização sem entrada confirmada, retome sdd-workflow; consulta somente leitura é exceção. Confirme seleção elegível no roadmap aplicável e fontes de descoberta, arquitetura e planejamento aprovadas quando aplicáveis, ou dispensa justificada em G0 para mudança local. Se pendente ou fora do escopo, não crie nem atualize o PRD até o workflow resolver. Não implemente código.

O Concepts Brief define a visão do produto; o roadmap define a ordem de entrega; o PRD define a necessidade e o comportamento observável da funcionalidade; a spec define a solução técnica. Não antecipe arquitetura, desenho de integrações, contratos técnicos, bibliotecas, tabelas, arquivos de implementação ou tarefas no PRD. Requisitos de comportamento e restrições percebidas pelo usuário pertencem ao PRD; mecanismos técnicos pertencem à spec/HLD/LLD.

## Modo e referências

| Modo | Quando | Ler |
| --- | --- | --- |
| Criar | PRD novo | `references/criar.md` |
| Revisar | Revisão integral solicitada | `references/revisar.md` |
| Atualizar | Alteração funcional pontual | `references/atualizar.md` |

Leia `templates/prd.md` e apenas a referência do modo necessário. Se já existir PRD, não o sobrescreva como novo; reutilize o documento e confirme o modo quando ambíguo.

## Entradas e fontes de verdade

- Leia AGENTS.md, instruções locais, CONTEXT.md, GLOSSARY.md e os artefatos relevantes existentes.
- Prefira `docs/concepts_brief.md` para objetivos, público, escopo e métricas; em Brownfield use a fonte equivalente real, sem duplicá-la. Use `docs/roadmap.md` ou backlog equivalente, quando existir, para identificar a feature, seu ID, prioridade e dependências. Registre o ID da funcionalidade, caminho e revisão das fontes aprovadas pertinentes (ou estado/limite verificado), sem inventar fontes. Uma demanda isolada aprovada pode dispensar documentos globais; se a informação for insuficiente, encaminhe à descoberta em vez de inventar escopo. Se faltar inclusão ou prioridade aprovada no planejamento aplicável, retome sdd-roadmap pelo workflow antes de gravar.
- Consulte HLD, LLD e código somente para verificar restrições ou comportamento existente. Diferencie o comportamento atual da mudança proposta; código não demonstra intenção de negócio.
- Use o vocabulário do domínio e, se necessário, solicite clarificação por `grill-with-docs`/`grilling` conforme disponibilidade e permissões de invocação. Não repita perguntas já respondidas. Consuma IDs/links das decisões de produto do brief; decisões técnicas seguem para spec, sem reclassificar por silêncio. Se a classificação estiver incorreta, esclareça só a lacuna material.
- Preserve IDs, decisões e caminhos existentes. Requisitos e regras específicos têm o PRD como dono (ou o spec se não houver PRD); regras globais já documentadas recebem referência por título ou ID. Não copie métricas de produto: cite a fonte e o nome; não invente metas. Critérios de aceitação funcionais podem ser específicos da feature, mas não são novos KPIs do produto.

## Qualidade e limites

Expresse requisitos funcionais com IDs estáveis (RF-001...), regras com RN-001..., histórias HU-001... e critérios CA-001... (ou convenção existente). Preserve a relação HU/RF/RN/CA por ID na fonte dona. Relacione critérios aos requisitos/histórias relevantes; não duplique o texto em diversas seções. Cada critério deve poder ser verificado por comportamento observável (Dado/Quando/Então quando útil), incluindo sucesso, falha, limites e permissões relevantes. Não invente valores, metas ou prazos; use `A definir` e registre bloqueio quando necessário. Distinga riscos de produto de riscos técnicos.

Para funcionalidades de IA, defina ações autorizadas, fontes de dados e limites, ações proibidas, aprovação humana quando pertinente, cenários de avaliação, rubrica de qualidade, falhas e fallback do ponto de vista do usuário. Não invente limiares nem escolha modelos, prompts ou infraestrutura no PRD. Se não houver IA, omita esta seção.

## Saída, aprovação e handoff

Caminho padrão: `docs/features/<id>-<slug>/prd.md`, reutilizando a pasta e o ID adotados no projeto. Light normalmente usa apenas spec; Standard cria PRD quando necessário; Strict exige PRD ou equivalente, inclusive seção de requisitos com HU/RF/RN/CA na spec quando o workflow justificar. Nesse caso não crie prd.md separado; mantenha os mesmos requisitos, aprovação e dono. Use o molde, proporcional ao escopo, sem criar artefatos vazios. Não crie pastas vazias nem documentos de outras funcionalidades. Mostre o rascunho, solicite aprovação explícita da revisão atual (pode ser agrupada com a spec se ambas estiverem apresentadas, com registro individual), e registre o resultado; sem aprovação, mantenha rascunho. Bloqueios de requisitos impedem G1; aprovação do PRD não encerra G1 (também exige spec e clarificação conforme o workflow), G2, G3 nem autoriza implementação. Quando aprovado e completo, solicite ou execute atualização mecânica do roadmap existente para `PRD pronto` via sdd-roadmap, sem regredir status posterior; não crie roadmap apenas para isso. Alterações materiais invalidam as aprovações afetadas: sinalize spec, review, tarefas e plano para revalidação pelo workflow, sem reescrevê-los silenciosamente.

Issue tracker é opcional, somente se solicitado e configurado. O PRD local é a fonte de verdade padrão; registre no ticket ID, resumo e link durável ao PRD, sem copiar requisitos. Preserve um artefato equivalente já proprietário em Brownfield. Não publique, crie labels ou altere issues sem autorização aplicável. A aprovação do PRD não implica `ready-for-agent`: qualquer rótulo de prontidão deve respeitar a configuração do tracker e a etapa autorizada (no Strict, G1/G2 e G3 para implementação da tarefa). Não invente publicação, aprovação ou resultado de testes.
