---
name: sdd-spec
description: Sintetiza decisões e requisitos de uma funcionalidade em uma especificação técnica rastreável, incluindo interfaces, dados, riscos e estratégia de testes de comportamento. Cria, revisa ou atualiza a spec sem repetir a descoberta; use quando houver contexto suficiente para desenhar a solução técnica.
---

<!-- Modular SDD release: 0.7.21 -->
# SDD SPEC — síntese técnica

Módulo próprio do Modular SDD v0.7.21, inspirado na `to-spec` da Full Cycle. Não desabilite a invocação pelo modelo. Em pedido direto de criação ou atualização sem entrada confirmada, retome sdd-workflow; consulta somente leitura é exceção. Confirme seleção elegível no roadmap aplicável e fontes de descoberta, arquitetura e planejamento aprovadas quando aplicáveis, ou dispensa justificada em G0 para mudança local. Se pendente ou fora do escopo, não crie nem atualize a spec até o workflow resolver. Não implemente código, crie tarefas, faça commits nem publique automaticamente.

## Modos

| Modo | Quando | Ler |
| --- | --- | --- |
| Criar | Nova spec | `references/criar.md` |
| Revisar | Revisão da spec solicitada | `references/revisar.md` |
| Atualizar | Mudança pontual confirmada | `references/atualizar.md` |

Leia `templates/spec.md` e somente a referência do modo aplicável. Se já existir uma spec, preserve-a e use o modo adequado; confirme se ambíguo. A revisão desta skill é editorial/técnica, não revisão independente G2.

## Entradas e fronteiras

- Leia AGENTS.md, instruções locais, contexto da conversa, CONTEXT.md, GLOSSARY.md e fontes existentes pertinentes. Use `docs/concepts_brief.md`, roadmap/backlog, PRD da feature, HLD, LLD, ADRs, código e testes conforme existirem; não crie documentos globais só por falta deles. Em Brownfield, confirme a análise estrutural obrigatória do G0 conforme sdd-workflow; se ausente, encaminhe ao workflow para diagnóstico somente leitura antes de concluir G1. Inspecione o comportamento atual, contratos, dados, dependências e testes afetados. Em Greenfield use decisões confirmadas, sem inventar código existente. Registre o mesmo ID da funcionalidade do roadmap/PRD ou registro local e referências à revisão vigente das fontes pertinentes. Confirme consistência com a arquitetura aprovada; não rediscuta decisões confirmadas sem lacuna material. Se houver mudança compartilhada, devolva a HLD/LLD pelo workflow antes do G1. Registre as aplicações afetadas (caminhos) na spec.
- O PRD é dono dos requisitos específicos quando existe. Referencie IDs HU/RF/RN/CA e títulos; não replique histórias ou critérios. Sem PRD separado (inclusive Strict com equivalente justificado pelo workflow), a spec também guarda requisitos e critérios observáveis, com IDs estáveis. No Strict, requisitos de produto aprovados são obrigatórios para G1; um rascunho PRD separado pode ser usado para elaborar spec em aprovação agrupada coordenada pelo workflow, sem fechar G1 até ambas serem aprovadas; a seção HU/RF/RN/CA na própria spec pode ser o equivalente, com aprovação conjunta e distinta dos requisitos e design. Não exija um documento adicional nem crie PRD paralelo. Reutilize convenções e fontes de verdade existentes.
- HLD é dono do desenho global; LLD, mecanismos e convenções compartilhados; ADRs, decisões difíceis de reverter. A spec é dona do design específico da feature. Contratos e schemas existentes têm seus artefatos proprietários; a spec descreve o delta e aponta para eles. Não replique schemas nem documente regras globais novamente.
- Diferencie fato verificado, decisão confirmada, proposta e pendência. Não repita entrevista de descoberta. Se faltar decisão material, liste a lacuna e encaminhe ao workflow/clarificação (`grilling` ou `grill-with-docs` quando disponíveis e autorizadas, ou confirmação humana). Sem resposta, registre `A definir`, bloqueie o gate afetado e mantenha rascunho. Não converta uma proposta em decisão por silêncio.

## Design e verificação

Docker é obrigatório em todos os perfis: execute sondagens de runtime da aplicação somente em containers autorizados, nunca no host. Leia `references/contratos-e-testes.md` para definir/revisar o delta técnico, contratos, ambiente quando afetado, seams, rastreabilidade e conferência do arquivo. Aplique somente os itens pertinentes ao perfil e interfaces reais; preserve G1, cobertura e aprovações. Não crie documento adicional por checklist. Quando útil, use Mermaid dentro da spec para fluxos, sequência ou estados, sem duplicar requisitos.

## Saída e gates

Caminho padrão `docs/features/<id>-<slug>/spec.md`, ou artefato equivalente existente. Light pode usar spec/ticket curto; Standard PRD quando necessário e spec proporcional; Strict exige PRD/equivalente e design suficiente para revisão independente, sem dispensar `review.md`. Use o molde sem seções vazias. Não crie pastas vazias nem specs de outras funcionalidades. Registre status, fontes, decisões e aprovação explícita da revisão atual. Antes da aprovação, aplique o checklist de contratos da referência de design e verificação e confira rastreabilidade por ID individual, não intervalo. Para PRD/spec canônica nova Standard/Strict, execute o check-structure.py do sdd-workflow com somente --requirements na fonte dona dos CA, conforme validacao-estrutural.md; corrija formato antes de apresentar G1, sem criar tarefas antecipadas. Para artefato equivalente legado não suportado, declare a limitação e siga a política do workflow; use referências concisas em vez de tabelas repetidas. G1 só é atendido quando problema, escopo, exclusões e critérios verificáveis estão alinhados e dúvidas críticas resolvidas; não declare G1 apenas porque gerou o arquivo. No Strict, G2 só com revisão independente compatível ou revisão humana registrada e bloqueios resolvidos. G3 permanece no planejamento da tarefa; G4 exige evidências reais de implementação e testes. Nunca avance automaticamente para código.

Quando a spec estiver aprovada, G1 atendido e sem bloqueios, atualize ou solicite atualização mecânica do roadmap existente para `Spec pronta` via `sdd-roadmap`, sem regredir status posterior; esse estado não representa G2/G3. Se houver mudança material, invalide e sinalize aprovações afetadas para revalidação, incluindo review, tasks e plans, sem reescrevê-los silenciosamente. Issue tracker opcional, somente se configurado e autorizado; local é a fonte padrão, ticket pode referenciar ID, resumo e link durável. Preserve artefato equivalente proprietário em Brownfield. Não publique nem aplique `ready-for-agent` automaticamente; respeite os gates da etapa autorizada. Não invente publicação, revisão ou resultados.
