---
name: sdd-spec
description: Especifica a solução técnica e os testes de uma mudança.
---
# SDD SPEC

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
PRD ou requisitos equivalentes, contexto, arquitetura, ADRs, código e testes existentes.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Mapeie requisitos a componentes e testes. Descreva delta, interfaces, dados, estados, erros, segurança, concorrência, compatibilidade, migração e rollback conforme aplicável. Sem PRD, inclua requisitos funcionais. Diferencie fatos de propostas. Registre alternativas e riscos materiais. Não implemente; no Strict aguarde revisão independente compatível ou revisão humana registrada antes de decompor tarefas.

## Saída
docs/features/<id>-<nome>/spec.md
Use templates/spec.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
G1 atendido; para Strict, G2 exige revisão registrada e bloqueios resolvidos.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
