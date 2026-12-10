---
name: sdd-spec
description: Sintetiza decisões e requisitos de uma funcionalidade em uma especificação técnica rastreável, incluindo interfaces, dados, riscos e estratégia de testes de comportamento. Cria, revisa ou atualiza a spec sem repetir a descoberta; use quando houver contexto suficiente para desenhar a solução técnica.
---
# SDD SPEC — síntese técnica

Módulo próprio do Modular SDD v0.7.13, inspirado na `to-spec` da Full Cycle. Pode ser invocado diretamente ou pelo `sdd-workflow`. Não desabilite a invocação pelo modelo. Não implemente código, crie tarefas, faça commits nem publique automaticamente.

## Modos

| Modo | Quando | Ler |
| --- | --- | --- |
| Criar | Nova spec | `references/criar.md` |
| Revisar | Revisão da spec solicitada | `references/revisar.md` |
| Atualizar | Mudança pontual confirmada | `references/atualizar.md` |

Leia `templates/spec.md` e somente a referência do modo aplicável. Se já existir uma spec, preserve-a e use o modo adequado; confirme se ambíguo. A revisão desta skill é editorial/técnica, não revisão independente G2.

## Entradas e fronteiras

- Leia AGENTS.md, instruções locais, contexto da conversa, CONTEXT.md, GLOSSARY.md e fontes existentes pertinentes. Use `docs/concepts_brief.md`, roadmap/backlog, PRD da feature, HLD, LLD, ADRs, código e testes conforme existirem; não crie documentos globais só por falta deles. Em Brownfield inspecione o comportamento atual, contratos, dados, dependências e testes afetados. Em Greenfield use decisões confirmadas, sem inventar código existente.
- O PRD é dono dos requisitos específicos quando existe. Referencie IDs HU/RF/RN/CA e títulos; não replique histórias ou critérios. Sem PRD (Light ou Standard quando suficiente), a spec também guarda requisitos e critérios observáveis, com IDs estáveis. No Strict, PRD ou equivalente é pré-requisito. Reutilize convenções e fontes de verdade existentes.
- HLD é dono do desenho global; LLD, mecanismos e convenções compartilhados; ADRs, decisões difíceis de reverter. A spec é dona do design específico da feature. Contratos e schemas existentes têm seus artefatos proprietários; a spec descreve o delta e aponta para eles. Não replique schemas nem documente regras globais novamente.
- Diferencie fato verificado, decisão confirmada, proposta e pendência. Não repita entrevista de descoberta. Se faltar decisão material, liste a lacuna e encaminhe ao workflow/clarificação (`grilling` ou `grill-with-docs` quando disponíveis e autorizadas, ou confirmação humana). Sem resposta, registre `A definir`, bloqueie o gate afetado e mantenha rascunho. Não converta uma proposta em decisão por silêncio.

## Decisões de implementação

Sintetize o comportamento atual e o desejado, módulos e responsabilidades afetados, interfaces, dados, estados e transições, erros, permissões, concorrência, idempotência, observabilidade, compatibilidade, migração e rollback quando aplicáveis. Explique alternativas e riscos materiais. Não escolha stack novamente se já estiver decidida. Evite caminhos de implementação e trechos de código frágeis; referências documentais e links a artefatos proprietários são permitidos. Excepcionalmente inclua pseudocódigo, schema ou máquina de estados mínima de um protótipo confirmado se isso registrar uma decisão com mais precisão; identifique sua origem e não transforme isso em código de produção. Se um delta exigir mudança global, encaminhe a `sdd-hld`/`sdd-lld` e solicite aprovação apropriada antes de declarar a spec pronta.

### Checklist de contrato (antes de pedir aprovação)

Para cada interface que a feature cria ou altera (CLI, API, arquivo, evento, tabela), confira e registre na spec, proporcionalmente: entradas válidas e inválidas e seus limites (tamanho, formato, codificação); erros de uso e sua saída; erros de E/S e de dependências externas, sem expor mensagens técnicas ao usuário quando o PRD não as aceita; comportamento real da biblioteca ou framework escolhido nos casos acima (verificado, não presumido); idioma e texto exato das mensagens quando forem contrato; códigos de saída ou status. Item não aplicável é omitido, não preenchido. O checklist é a revisão interna desta skill; não substitui o G2.

### Proporcionalidade e rastreabilidade

A rastreabilidade é sempre por ID (HU/RF/RN/CA → decisão → cenário de teste), conferível por busca: não use intervalos como "RN-001 a RN-007". O formato é proporcional: em mudanças simples, uma linha por requisito na tabela de testes basta; tabelas separadas de rastreabilidade e de decisões do brief só quando houver muitas decisões ou risco alto. Alternativas: uma linha por decisão relevante (alternativa e motivo) em casos simples; tabela completa quando houver decisões difíceis de reverter. Referencie PRD, brief, ADRs e contratos por ID ou caminho, sem copiar o texto.

## Decisões de teste — Test Seams

Identifique pontos de teste observáveis no limite mais alto que cubra o comportamento de maneira confiável (API, caso de uso, evento ou interface pública). Prefira os pontos existentes; minimize pontos novos sem sacrificar isolamento, cobertura, segurança, desempenho ou diagnóstico. Não imponha um único ponto a todo custo. Evite acoplamento a detalhes privados e mocks de implementação; utilize doubles nas fronteiras externas quando necessário e testes de integração/contrato para garantias reais. Inspecione testes semelhantes e cite seus nomes/suítes reais; se inexistentes, declare isso. Relacione critérios aos cenários de sucesso, falha, limites, permissões, regressão e concorrência pertinentes; indique os módulos e nível de teste. Apresente os seams e decisões novas para confirmação antes de fechar a spec; aproveite confirmação explícita anterior equivalente. Não execute testes nem alegue resultados nesta etapa. A implementação TDD e os passos específicos pertencem às tarefas e planos.

## Saída e gates

Caminho padrão `docs/features/<id>-<slug>/spec.md`, ou artefato equivalente existente. Light pode usar spec/ticket curto; Standard PRD quando necessário e spec proporcional; Strict exige PRD/equivalente e design suficiente para revisão independente, sem dispensar `review.md`. Use o molde sem seções vazias. Registre status, fontes, decisões e aprovação explícita. G1 só é atendido quando problema, escopo, exclusões e critérios verificáveis estão alinhados e dúvidas críticas resolvidas; não declare G1 apenas porque gerou o arquivo. No Strict, G2 só com revisão independente compatível ou revisão humana registrada e bloqueios resolvidos. G3 permanece no planejamento da tarefa; G4 exige evidências reais de implementação e testes. Nunca avance automaticamente para código.

Quando a spec estiver aprovada, G1 atendido e sem bloqueios, atualize ou solicite atualização mecânica do roadmap existente para `Spec pronta` via `sdd-roadmap`, sem regredir status posterior; esse estado não representa G2/G3. Se houver mudança material (requisito, contrato, arquitetura ou escopo), invalide e sinalize aprovações afetadas para revalidação, incluindo review, tasks e plans, sem reescrevê-los silenciosamente. Ajustes editoriais, de rastreabilidade e correções sem efeito em contrato são registrados sem nova aprovação. Ao aplicar correções de uma revisão (G2), edite pontualmente cada trecho aceito e confira, item por item, contra o relatório de resolução antes da rodada seguinte; não reescreva a spec inteira. Issue tracker opcional, somente se configurado e autorizado; local é a fonte padrão, ticket pode referenciar ID, resumo e link durável. Preserve artefato equivalente proprietário em Brownfield. Não publique nem aplique `ready-for-agent` automaticamente; respeite os gates da etapa autorizada. Não invente publicação, revisão ou resultados.
