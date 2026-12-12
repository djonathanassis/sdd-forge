---
name: sdd-spec
description: Sintetiza decisões e requisitos de uma funcionalidade em uma especificação técnica rastreável, incluindo interfaces, dados, riscos e estratégia de testes de comportamento. Cria, revisa ou atualiza a spec sem repetir a descoberta; use quando houver contexto suficiente para desenhar a solução técnica.
---

<!-- Modular SDD release: 0.7.19 -->
# SDD SPEC — síntese técnica

Módulo próprio do Modular SDD v0.7.19, inspirado na `to-spec` da Full Cycle. Pode ser invocado diretamente ou pelo `sdd-workflow`. Não desabilite a invocação pelo modelo. Não implemente código, crie tarefas, faça commits nem publique automaticamente.

## Modos

| Modo | Quando | Ler |
| --- | --- | --- |
| Criar | Nova spec | `references/criar.md` |
| Revisar | Revisão da spec solicitada | `references/revisar.md` |
| Atualizar | Mudança pontual confirmada | `references/atualizar.md` |

Leia `templates/spec.md` e somente a referência do modo aplicável. Se já existir uma spec, preserve-a e use o modo adequado; confirme se ambíguo. A revisão desta skill é editorial/técnica, não revisão independente G2.

## Entradas e fronteiras

- Leia AGENTS.md, instruções locais, contexto da conversa, CONTEXT.md, GLOSSARY.md e fontes existentes pertinentes. Use `docs/concepts_brief.md`, roadmap/backlog, PRD da feature, HLD, LLD, ADRs, código e testes conforme existirem; não crie documentos globais só por falta deles. Em Brownfield, confirme a análise estrutural obrigatória do G0 conforme sdd-workflow; se ausente, encaminhe ao workflow para diagnóstico somente leitura antes de concluir G1. Inspecione o comportamento atual, contratos, dados, dependências e testes afetados. Em Greenfield use decisões confirmadas, sem inventar código existente.
- O PRD é dono dos requisitos específicos quando existe. Referencie IDs HU/RF/RN/CA e títulos; não replique histórias ou critérios. Sem PRD separado (inclusive Strict com equivalente justificado pelo workflow), a spec também guarda requisitos e critérios observáveis, com IDs estáveis. No Strict, requisitos de produto aprovados são obrigatórios para G1; um rascunho PRD separado pode ser usado para elaborar spec em aprovação agrupada coordenada pelo workflow, sem fechar G1 até ambas serem aprovadas; a seção HU/RF/RN/CA na própria spec pode ser o equivalente, com aprovação conjunta e distinta dos requisitos e design. Não exija um documento adicional. Reutilize convenções e fontes de verdade existentes.
- HLD é dono do desenho global; LLD, mecanismos e convenções compartilhados; ADRs, decisões difíceis de reverter. A spec é dona do design específico da feature. Contratos e schemas existentes têm seus artefatos proprietários; a spec descreve o delta e aponta para eles. Não replique schemas nem documente regras globais novamente.
- Diferencie fato verificado, decisão confirmada, proposta e pendência. Não repita entrevista de descoberta. Se faltar decisão material, liste a lacuna e encaminhe ao workflow/clarificação (`grilling` ou `grill-with-docs` quando disponíveis e autorizadas, ou confirmação humana). Sem resposta, registre `A definir`, bloqueie o gate afetado e mantenha rascunho. Não converta uma proposta em decisão por silêncio.

## Decisões de implementação

Sintetize o comportamento atual e o desejado, módulos e responsabilidades afetados, interfaces, dados, estados e transições, erros, permissões, concorrência, idempotência, observabilidade, compatibilidade, migração e rollback quando aplicáveis. Explique alternativas e riscos materiais. Não escolha stack novamente se já estiver decidida. Evite caminhos de implementação e trechos de código frágeis; referências documentais e links a artefatos proprietários são permitidos. Excepcionalmente inclua pseudocódigo, schema ou máquina de estados mínima de um protótipo confirmado se isso registrar uma decisão com mais precisão; identifique sua origem e não transforme isso em código de produção. Se um delta exigir mudança global, encaminhe a `sdd-hld`/`sdd-lld` e solicite aprovação apropriada antes de declarar a spec pronta.

### Ambiente e organização

Considere a política Docker obrigatória em todos os perfis. Registre somente o delta e os critérios pertinentes: estrutura nativa na raiz para aplicação única; monorepo Full Stack independente ou de serviços, com Compose raiz e `include` dos módulos; preserve layout e nomes equivalentes Brownfield. Defina serviços, runtimes compatíveis, dependências/volumes, comunicação por nomes de serviço, hot reload quando aplicável, comandos containerizados e riscos de migração/rollback. Não fixe stack ou serviços não solicitados. Para sondagem que execute runtimes, use containers autorizados, nunca runtimes no host; se indisponível registre a pendência. Inclua critérios de ambiente reproduzível e verificação dentro de containers quando a mudança introduzir ou alterar infraestrutura; em demais tarefas referencie a política existente. Não crie um documento adicional só por Docker.

## Decisões de teste — Test Seams

Identifique pontos de teste observáveis no limite mais alto que cubra o comportamento de maneira confiável (API, caso de uso, evento ou interface pública). Prefira os pontos existentes; minimize pontos novos sem sacrificar isolamento, cobertura, segurança, desempenho ou diagnóstico. Não imponha um único ponto a todo custo. Evite acoplamento a detalhes privados e mocks de implementação; utilize doubles nas fronteiras externas quando necessário e testes de integração/contrato para garantias reais. Inspecione testes semelhantes e cite seus nomes/suítes reais; se inexistentes, declare isso. Relacione critérios aos cenários de sucesso, falha, limites, permissões, regressão e concorrência pertinentes; indique os módulos e nível de teste. Apresente os seams e decisões novas para confirmação antes de fechar a spec, agrupando com a aprovação da spec quando possível; aproveite confirmação explícita anterior equivalente. Não execute testes nem alegue resultados nesta etapa. A implementação TDD e os passos específicos pertencem às tarefas e planos.

## Checklist proporcional de contratos e rastreabilidade

Aplique aos tipos de interface reais (CLI, API, arquivo, evento etc.), antes do G1. É a revisão interna da criação; não faça segunda leitura editorial por rotina nem confunda com G2. Valide entradas, saídas, erros de uso/E/S, códigos/status, idioma e codificação, limites e comportamento de bibliotecas escolhidas, persistência, invariantes, permissões, compatibilidade e falhas relevantes. Em API/eventos considere schema, versão, idempotência/ordem quando aplicável. Consulte documentação ou faça sondagem não destrutiva isolada quando houver dúvida; não alegue ter executado testes de implementação. Declare itens não verificados e bloqueie apenas lacunas materiais. Registre alternativas/limites materiais com razão breve; não preencha seções por obrigação. Vincule RF/RN → CA → cenário/teste por ID individual, reutilizando links e sem duplicar texto. Para correções de revisão aplique patches pontuais e compare cada achado aceito com o delta antes da rodada seguinte; preserve decisões, IDs e histórico. Reabra só aprovações materialmente afetadas.

## Conferência do documento gravado

Antes de G1 e depois de alterações da revisão, releia o arquivo real após a gravação (não apenas a resposta ou o texto enviado à ferramenta). Compare exemplos de contratos, JSON, escapes Unicode literais, barras invertidas, expressões, comandos, caminhos e IDs com o conteúdo pretendido. Quando a representação literal for relevante, confira caracteres/bytes por leitura bruta ou verificação de texto; diferencie conteúdo decodificado de escape textual. Corrija pontualmente e releia antes de registrar aprovação ou encaminhar ao G2. Se o exemplo representar comportamento material, confirme com a fonte técnica e reabra somente a aprovação afetada; não use esta conferência como substituto da revisão independente. Não crie relatório separado; registre evidência no artefato já utilizado, proporcional ao risco.

## Saída e gates

Caminho padrão `docs/features/<id>-<slug>/spec.md`, ou artefato equivalente existente. Light pode usar spec/ticket curto; Standard PRD quando necessário e spec proporcional; Strict exige PRD/equivalente e design suficiente para revisão independente, sem dispensar `review.md`. Use o molde sem seções vazias. Registre status, fontes, decisões e aprovação explícita. Antes da aprovação, aplique o checklist de contratos abaixo e confira rastreabilidade por ID individual, não intervalo; use referências concisas em vez de tabelas repetidas. G1 só é atendido quando problema, escopo, exclusões e critérios verificáveis estão alinhados e dúvidas críticas resolvidas; não declare G1 apenas porque gerou o arquivo. No Strict, G2 só com revisão independente compatível ou revisão humana registrada e bloqueios resolvidos. G3 permanece no planejamento da tarefa; G4 exige evidências reais de implementação e testes. Nunca avance automaticamente para código.

Quando a spec estiver aprovada, G1 atendido e sem bloqueios, atualize ou solicite atualização mecânica do roadmap existente para `Spec pronta` via `sdd-roadmap`, sem regredir status posterior; esse estado não representa G2/G3. Se houver mudança material, invalide e sinalize aprovações afetadas para revalidação, incluindo review, tasks e plans, sem reescrevê-los silenciosamente. Issue tracker opcional, somente se configurado e autorizado; local é a fonte padrão, ticket pode referenciar ID, resumo e link durável. Preserve artefato equivalente proprietário em Brownfield. Não publique nem aplique `ready-for-agent` automaticamente; respeite os gates da etapa autorizada. Não invente publicação, revisão ou resultados.
