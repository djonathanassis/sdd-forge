---
name: sdd-tasks
description: Decompõe especificação em tarefas verificáveis e rastreáveis.
---
# SDD TASKS

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
spec.md e PRD quando existente; no Strict, G2 concluído e review.md ou equivalente.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Divida em incrementos verificáveis, com IDs, dependências e critérios. Standard: tarefas em tasks.md. Strict: índice com IDs, títulos, links e ordem, sem copiar status ou escopo; task.md é fonte de verdade para status, dependências, critérios e evidências. Não crie plan.md de tarefas futuras; encaminhe próxima tarefa elegível a sdd-plan-task. Não marque conclusão sem testes e evidências.

## Saída
tasks.md; no Strict também tasks/<id>-<nome>/task.md, na pasta da feature.
Use templates/tasks.md e templates/task.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
Tarefas cobrem requisitos e dependências; nenhum plano futuro vazio; G3 ainda depende da aprovação.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
