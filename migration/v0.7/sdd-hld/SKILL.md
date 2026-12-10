---
name: sdd-hld
description: Elabora ou atualiza a arquitetura de alto nível do projeto.
---
# SDD HLD

Módulo próprio do Modular SDD v0.7, inspirado no processo incremental da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow.

## Entrada
CONTEXT.md, concepts_brief.md ou contexto equivalente, código e infraestrutura existentes.

## Procedimento
Leia AGENTS.md, instruções locais, documentação e código relevante. Respeite o perfil e os gates do sdd-workflow; se invocado diretamente, não pule os pré-requisitos aplicáveis. Preserve caminhos e fontes de verdade de projetos existentes. Não crie documentos vazios nem informações redundantes.

Identifique limites, componentes, responsabilidades, stack confirmada, integrações, fluxos e requisitos não funcionais. Separe arquitetura observada e proposta. Compare alternativas materiais e registre decisões relevantes em ADRs quando necessário. Não imponha tecnologias.

## Saída
docs/hld.md
Use templates/hld.md como referência, preenchendo apenas seções pertinentes com informação real. Apresente decisões e pendências ao usuário.

## Validação
Componentes, interfaces e restrições coerentes; fatos e propostas distinguidos.
Não declare aprovações, revisões ou testes inexistentes. Não avance automaticamente à implementação.
