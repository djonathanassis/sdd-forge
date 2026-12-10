---
name: sdd-prd
description: Especifica requisitos funcionais, escopo e critérios de aceitação.
---
# SDD PRD

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
Contexto, glossário, discovery e funcionalidade do roadmap ou demanda aprovada.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Conduza entrevista quando houver dúvida material, uma pergunta por vez. Descreva atores, problema, objetivos, escopo e exclusões, regras e requisitos com IDs estáveis. Inclua cenários de sucesso, falha e limites; critérios observáveis. Não antecipe solução técnica. Reutilize requisitos existentes; no Strict exige-se PRD ou equivalente.

## Saída
docs/features/<id>-<nome>/prd.md
Use templates/prd.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
Requisitos verificáveis; ambiguidades críticas resolvidas antes do G1.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
