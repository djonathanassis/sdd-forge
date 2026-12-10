---
name: sdd-roadmap
description: Organiza capacidades entregáveis, dependências, prioridades e status.
---
# SDD ROADMAP

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
Discovery, escopo aprovado, requisitos e backlog existente.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Divida o escopo em fatias verticais de valor verificável. Atribua IDs estáveis, prioridades e dependências sem ciclos. Referencie diretórios de features quando existirem; não crie pastas vazias. Status: Planejada, PRD pronto, Spec pronta, Em andamento, Concluída. Não conclua sem validação integrada.

## Saída
docs/roadmap.md ou backlog equivalente existente
Use templates/roadmap.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
Cada funcionalidade entrega valor verificável; dependências e status rastreáveis.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
