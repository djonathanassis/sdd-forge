---
name: sdd-plan-task
description: Planeja tecnicamente uma tarefa selecionada e solicita aprovação explícita.
---
# SDD PLAN-TASK

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
task.md selecionado, spec.md, PRD quando existente, revisão aplicável, código e testes.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Verifique dependências e G2 quando obrigatório. Inspecione componentes afetados e proponha passos incrementais, estratégia TDD quando adequada, testes de regressão e riscos, compatibilidade e rollback conforme necessário. Registre aprovação como pendente; aguarde aprovação explícita no Strict. Se mudança material, atualize plano e solicite nova aprovação. Não implemente, não faça commits automaticamente.

## Saída
tasks/<id>-<nome>/plan.md, na pasta da feature.
Use templates/plan.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
G3 exige dependências satisfeitas, critérios e plano alinhados e aprovação explícita no Strict.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
