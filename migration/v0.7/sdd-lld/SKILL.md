---
name: sdd-lld
description: Detalha padrões e componentes arquiteturais transversais.
---
# SDD LLD

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
HLD ou arquitetura existente, convenções e código relevante.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Descreva limites internos, dependências, contratos compartilhados, persistência, erros, segurança e testes. Use exemplos quando úteis; não duplique regras específicas de features. Para decisões relevantes, registre contexto, alternativas, decisão, consequências e status em docs/adr/.

## Saída
docs/lld.md
Use templates/lld.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
Padrões coerentes com a arquitetura e aplicáveis; detalhes locais ficam no spec.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
