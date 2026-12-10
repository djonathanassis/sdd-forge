---
name: sdd-hld
description: Cria, revisa e atualiza a arquitetura de alto nível por entrevista ou mudança pontual, respeitando o perfil Modular SDD e a arquitetura existente.
---

<!-- Modular SDD release: 0.7.17 -->
# SDD HLD

Módulo Modular SDD v0.7.17. Pode ser acionado diretamente ou pelo sdd-workflow. Não implementa código nem libera gates por conta própria.

## Escolha do modo

| Modo | Condição | Instruções a carregar |
| --- | --- | --- |
| Criar | HLD necessário e inexistente | `references/criar.md` |
| Revisar | Pedido explícito de revisão global | `references/revisar.md` |
| Atualizar | Mudança arquitetural delimitada | `references/atualizar.md` |

Leia apenas a referência do modo e as seções pertinentes de `templates/hld.md` (inteiro na criação/revisão). Para ADRs, leia `templates/adr.md`. Se não houver mudança arquitetural, não altere o HLD.

## Contexto e perfis

Leia AGENTS.md e instruções aplicáveis, CONTEXT.md, GLOSSARY.md, docs/concepts_brief.md ou equivalentes existentes; roadmap, LLD, ADRs, specs, código e infraestrutura pertinentes. Use somente arquivos existentes e necessários. Em Greenfield, derive propostas da descoberta confirmada; em Brownfield, investigue a arquitetura observada e preserve caminhos, convenções e decisões existentes. Distinga o desenho aprovado, o observado e as propostas de transição. Não invente fatos, metas ou tecnologias.

Respeite Light, Standard e Strict definidos em sdd-workflow. Não imponha HLD global onde o spec ou documento existente basta. Quando necessário, o caminho padrão é docs/hld.md; se já houver equivalente, use-o. Não sobrescreva, mova ou reestruture documentos sem autorização. Não crie documentação vazia.

## Fronteiras e fontes de verdade

O HLD descreve a organização do sistema, suas integrações, restrições e razões arquiteturais. O LLD detalha contratos, schema, pastas, dependências internas, bibliotecas, configuração e padrões transversais de implementação. Regras de uma feature e critérios funcionais ficam em PRD/spec; instruções operacionais no README/AGENTS conforme o projeto. Referencie o documento e título da seção em vez de repetir informação. Preserve informação deslocada até sua migração confirmada; registre itens para o LLD no resumo. Se o LLD precisar mudar, encaminhe a sdd-lld e confirme o escopo; use o modo atualizar de sdd-lld com escopo e origem explícitos, reutilizando decisões já aprovadas; evite encaminhamentos recursivos. Não crie fontes concorrentes.

## Decisões, incertezas e diagramas

Diferencie restrição imposta (com origem), escolha aprovada e proposta. Compare alternativas reais, custos, reversibilidade e consequências; não apresente sugestões como decisões. Use ADR para escolha significativa, cara de reverter e com alternativas plausíveis. Em docs/adr/ (ou pasta equivalente), siga a convenção já existente; em projeto novo use NNNN-slug.md, sequência única entre HLD e LLD. Ao substituir decisão, preserve o conteúdo histórico, marque como substituída e vincule novo ADR. Não declare ADR aceito sem aprovação. Registre lacunas relevantes como **A definir**, com impacto, próxima ação e indicação se bloqueia o próximo passo; itens comprovadamente inaplicáveis podem ser omitidos ou marcados N/A. Não preencha seções por formalidade.

Quando úteis, use Mermaid flowchart no estilo C4 para contexto e unidades executáveis/armazenamento; sequenceDiagram para fluxos complexos. Titule, explique e rotule as conexões com dados e protocolos conhecidos. Não invente integrações. Na conversa, apresente componentes e relações em texto legível, alternativas com prós/contras e origem. Confirme mudanças materiais antes de gravar.

## Validação e entrega

Confira coerência entre objetivos, qualidade, componentes, integrações, dados, segurança, implantação e decisões; rastreie fontes, riscos e pendências; diferencie observado de aprovado. Não declare aprovação, renderização ou revisão independente inexistente. HLD novo fica rascunho até aprovação explícita; pendências bloqueantes impedem declarar aprovado. Preserve status existente nas revisões, exceto transição explicitamente aprovada; se mudança invalida aprovação, sinalize e reabra validação aplicável. Entregue caminho, mudanças, decisões/ADRs, questões em aberto e encaminhamentos. Respeite gates do sdd-workflow; nunca passe à implementação automaticamente.

Referência de inspiração (não uma cópia): [Full Cycle HLD](https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/hld), SKILL.md blob 10c8827157987825becf2a937bedaec49a2a1ddc.
