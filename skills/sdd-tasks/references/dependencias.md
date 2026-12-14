# Dependências, decisões compartilhadas e ondas

## Grafo de bloqueios

Cada tarefa é um nó; dependência A → B significa A deve estar concluída para B começar. Registre predecessoras diretas necessárias em sua fonte dona. Use campo Condições externas no artefato dono. Bloqueio externo deve ser distinguido de ID de tarefa e possuir condição de resolução. Valide IDs únicos, existência das referências, ausência de autorreferência e ciclos. Para dependência externa ou entre features, valide a referência real e o estado; não invente sua resolução.

Calcule ondas sobre as tarefas pendentes por ordenação topológica: onda 1 contém as que não têm predecessoras pendentes dentro do grafo; remova a onda e repita até esgotar. Se restar nó sem onda, existe ciclo ou referência não resolvida: bloqueie a decomposição até esclarecer. Uma onda estrutural não representa elegibilidade se há bloqueio externo, dependência entre features não concluída, gate ou aprovação faltante. Identifique esses impedimentos ao apresentar a onda. Não persista status em duas fontes. Recalcule quando tarefas ou dependências mudarem; o índice pode guardar ordem/ondas derivadas da estrutura, não status duplicado. Não confunda onda com cronograma ou compromisso de execução simultânea.

## Decisões compartilhadas

Entre tarefas potencialmente independentes, procure escolhas que ambas teriam de tomar: contrato, campo, regra, identificador, política de erro ou formato de evento. Para cada decisão, registre um identificador estável, fonte aprovada (spec/ADR/LLD quando pertinente), tarefa proprietária e consumidoras. Se necessário, proponha tarefa anterior verificável que consolide o contrato e bloqueie consumidoras; se isso não justificar tarefa separada, atribua a uma delas e encadeie. No Strict, registre a atribuição/consumo nos task.md pertinentes, com referência à proprietária; a tabela apresentada na conversa é derivada. No Standard, consolide em tasks.md para tarefas não individualizadas. Não duplique conteúdo da decisão na documentação de tarefas. Se decisão já está definida e não requer trabalho prévio, referencie a fonte e não crie bloqueio artificial. Se ainda não está aprovada e afeta requisitos/design, retorne a PRD/spec/arquitetura e revalide gates antes de avançar.

## Paralelismo

Tarefas sem dependência mútua e sem decisão não resolvida podem ser candidatas à mesma onda. Não imponha exclusividade de arquivos por padrão; conflitos de edição exigem isolamento e integração coordenada, mas não são necessariamente dependência semântica. Execução paralela efetiva exige autorização do usuário, gates/planos individuais aplicáveis, dependências concluídas e isolamento seguro; valide integração. Não execute automaticamente em paralelo nem declare agentes disponíveis sem verificar.

## Conferência automática

O workflow coordena a verificação estrutural somente leitura dos documentos canônicos antes de aprovar a decomposição e depois de gravá-la. Para formato legado ou não suportado, confira manualmente IDs, cobertura, dependências e decisões compartilhadas. Não reescreva documentos só para o verificador. A cobertura por ID não prova a semântica nem a conclusão de critérios.
