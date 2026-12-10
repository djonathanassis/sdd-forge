---
name: sdd-lld
description: Cria, revisa e atualiza o design técnico global, padrões internos e mecanismos compartilhados; use quando mudanças afetarem convenções, contratos transversais, persistência ou regras comuns.
---

<!-- Modular SDD release: 0.7.13 -->
# SDD LLD

Módulo Modular SDD v0.7.13, independente ou coordenado por sdd-workflow. Não implementa código nem aprova gates.

## Selecionar modo

| Modo | Quando | Referência |
| --- | --- | --- |
| Criar | LLD necessário e inexistente | `references/criar.md` |
| Revisar | Revisão global solicitada explicitamente | `references/revisar.md` |
| Atualizar | Mudança delimitada ou entrega de item planejado | `references/atualizar.md` |

Carregue apenas a referência pertinente e as seções de `templates/lld.md`; leia o molde inteiro na criação/revisão. Para ADR use `templates/adr.md`, compatível com sdd-hld. Não altere o LLD quando não houver impacto global.

## Contexto, perfis e limites

Leia AGENTS.md, instruções locais, CONTEXT.md, GLOSSARY.md, HLD, brief, ADRs, specs e código/artefatos pertinentes quando existirem. Respeite caminhos e convenções Brownfield; Greenfield usa `docs/lld.md` se necessário. Não crie arquivos vazios, nem force HLD/LLD em Light ou Standard quando a documentação existente ou o spec basta. Strict segue os pré-requisitos e gates do sdd-workflow. Distinga arquitetura aprovada, código observado e proposta; se houver divergência, registre evidência e encaminhe, não escolha silenciosamente.

HLD é dono de fronteiras do sistema, integrações externas, implantação, requisitos de qualidade e decisões estruturais. LLD é dono dos mecanismos internos e convenções compartilhadas: dependências, segurança, transações, concorrência, persistência e contratos transversais. PRD é dono do comportamento e critérios de aceitação da feature; spec é dono do design específico da feature; task/plan são donos do recorte e plano de execução. Não replique regras específicas de uma feature no LLD. Só promova ao LLD um padrão realmente compartilhado, com aprovação e referências cruzadas. README/AGENTS guardam instruções de operação/desenvolvimento, GLOSSARY guarda vocabulário. Se existir documento equivalente, referencie-o. Preserve o último registro de informação até que o dono correto a receba. Use títulos de seção nos ponteiros.

## Artefatos proprietários

Mapeie no LLD onde mora cada fato: OpenAPI/contratos de eventos, migrations/schema, configuração validada, dependências, código, HLD, specs, glossário, ADRs e instruções. Use caminhos reais e informe se forem planejados. Não copie campos, tipos, índices, rotas ou defaults que já tenham artefato verificável e autoridade estabelecida. Mantenha no LLD apenas convenções, relações resumidas e comportamento compartilhado que o artefato não expressa. Sem dono externo, registre a informação global aqui. Divergência entre código e contrato exige investigação, não desempate inventado. Nenhum segredo real entra no documento.

Cada valor de regra compartilhado deve ter uma fonte de decisão única e referência nominal; quando houver configuração executável, confira a consistência com ela. Valores de feature pertencem ao PRD/spec correspondente. Marque componentes/contratos/processos relevantes como `existe` (evidência), `planejada` (decisão aprovada, ainda não entregue) ou `a detalhar` (lacuna). Mudança planejada não substitui descrição do que existe até evidência de implementação. Esses rótulos não substituem estados de roadmap/tasks. Não invente números, forma futura ou justificativa. Use **A definir**, com impacto e indicação de bloqueio. Seções inaplicáveis podem ser omitidas ou marcadas N/A, conforme o perfil.

## Decisões e diagramas

ADR para decisão relevante, difícil de reverter e com alternativas reais. Use sequência única em docs/adr/ (ou equivalente) entre HLD e LLD; preserve convenção existente. Em projeto novo use NNNN-slug.md. Não sobrescreva ADR aceito: marque substituição com vínculo ao novo após aprovação; mantenha histórico. Não declare aceitação sem registro. Decisões estruturais encaminham para sdd-hld; decisões locais de feature ficam em spec, com ADR apenas se justificável. Use Mermaid quando útil: flowchart para dependências, erDiagram para entidades e relações, stateDiagram-v2 para ciclos de vida, sequenceDiagram para interação complexa. Título, legenda e setas/transições rotuladas quando suportado. Não invente relações. Na conversa, use relações em texto e opções com prós/contras.

## Validação

Confira coerência com HLD, fontes, dependências permitidas, contratos, testes e decisões confirmadas. Escreva regras compartilhadas com condição, resultado, casos de borda e mecanismo verificável. Informe pendências e encaminhamentos ao HLD/spec/outros donos. Novo LLD fica rascunho até aprovação explícita; questões bloqueantes impedem aprovação. Revisão não substitui G2; mudanças materiais reabrem aprovações/gates afetados via workflow. Em G4 confirme documentação afetada e evidências de implementação. Não simule EGM, aprovação ou teste. Não inicie implementação automaticamente.

Referência de inspiração (adaptação própria): [Full Cycle LLD](https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/lld), SKILL.md blob 2c694440ebe6a607e130dfe8fc21040d8f0e94d4.
