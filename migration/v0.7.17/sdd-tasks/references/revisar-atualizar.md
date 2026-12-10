# Revisar ou atualizar tarefas existentes

Leia índice, tarefas individuais (quando existirem), status, planos já elaborados, spec, PRD, review e evidências pertinentes. Preserve caminhos, IDs e histórico. No modo revisar, apresente diagnóstico de cobertura, granularidade, bloqueios, decisões compartilhadas, ondas e critérios, sem alterar até aprovação. No modo atualizar, restrinja a mudança ao escopo solicitado; apresente impactos antes de gravar.

Ao juntar tarefas, preserve um ID existente ou atribua novo ID e registre os aposentados; reúna dependências e decisões válidas, elimine autorreferência e atualize links/consumidoras. Ao dividir, distribua critérios, dependências e decisões sem duplicar propriedade; atribua IDs novos onde necessário, sem reutilizar IDs aposentados. Ao remover, confirme substituição/cobertura dos critérios e tratamento de todos os links e bloqueios. Ao reordenar, não renumere IDs nem modifique dependências apenas por preferência de ordem. Não reescreva evidências ou status de trabalho concluído; crie tarefa corretiva quando necessário.

Recalcule grafo, ondas e elegibilidade, confira decisões órfãs, cobertura e ciclos. Mostre delta e peça aprovação da nova quebra. Mudanças materiais reabrem aprovações/gates relevantes, invalidam planos afetados e exigem novo planejamento antes de retomar; mudanças em requisitos ou design retornam primeiro à fonte dona. Planos não afetados podem permanecer aprovados. Mantenha histórico de decisões e evidências; nunca declare conclusão com base apenas em uma alteração no índice.

Grave alterações aprovadas nos documentos donos, atualize links e projeções derivadas do índice, resuma o impacto, bloqueios e próxima tarefa elegível. Não implemente, não faça commits automaticamente e não modifique issue pai.
