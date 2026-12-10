---
name: sdd-design
description: Organiza arquitetura, requisitos, especificações e tarefas conforme o Modular SDD, com documentação proporcional ao risco.
---
# SDD Design

Módulo próprio, inspirado no processo incremental da Full Cycle. Leia as regras do sdd-workflow, instruções locais, documentos e código relevante. Execute apenas o estágio solicitado; não codifique durante o planejamento.

- HLD: em docs/hld.md, registre componentes, responsabilidades, tecnologias escolhidas, limites, integrações e requisitos não funcionais relevantes. Separe fatos de propostas. Não imponha uma stack.
- LLD: em docs/lld.md, registre padrões internos, contratos compartilhados e detalhes arquiteturais transversais que não pertençam à especificação de uma única feature. Registre alternativas e decisões relevantes em docs/adr/.
- Roadmap: em docs/roadmap.md, organize capacidades entregáveis, IDs estáveis, prioridades, dependências e status; referencie as pastas de features. Reutilize backlog equivalente existente.
- PRD: em docs/features/<id>-<nome>/prd.md, registre objetivos, atores, escopo, regras, requisitos e critérios de aceite verificáveis; dispense quando o spec for suficiente, exceto quando exigido pelo perfil.
- Spec: no spec.md da feature, referencie PRD/contexto, descreva a solução técnica, componentes, contratos, testes, riscos, compatibilidade, rollback quando aplicável e questões abertas. Sem PRD, inclua requisitos e critérios funcionais.
- Tasks: no tasks.md, decomponha a mudança em incrementos verificáveis com IDs e dependências. No Strict, use o índice como referência para tasks/<id>-<nome>/task.md, que contém status, objetivo, escopo e critérios. Para a próxima tarefa elegível, escreva plan.md com estratégia técnica, passos, testes e riscos, e aguarde aprovação explícita. Não replique o status no índice.

Em projeto existente, preserve o layout, contratos e regras. Não crie documentos vazios; use links às fontes oficiais. Apresente os documentos e decisões pendentes ao usuário e respeite os gates do sdd-workflow.
