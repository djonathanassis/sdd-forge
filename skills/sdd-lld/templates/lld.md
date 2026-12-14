# LLD — Nome do projeto

Data: A definir · Autor: A definir · Status: rascunho · HLD: A definir (ou N/A)

## Onde mora cada fato
<!-- Caminhos reais, seção e situação; não duplicar artefatos proprietários. -->
| Tema | Fonte proprietária | Situação |
| --- | --- | --- |

## 1. Estrutura do código
<!-- Organização, responsabilidades, pacotes e escolhas relevantes. Versões no manifesto, salvo decisão explícita. -->
| Papel | Escolha | Justificativa / fonte |
| --- | --- | --- |

## 2. Componentes e dependências
<!-- Limites, módulos, dependências permitidas/proibidas, interfaces compartilhadas e situação. Mermaid flowchart com direção das dependências e fronteiras quando útil. -->

## 3. Conceitos transversais de implementação
<!-- Mecanismos comuns, não regras locais de features. Referenciar HLD e specs. -->
### Segurança
### Concorrência e idempotência
### Transações
### Erros
### Logs e observabilidade
### Configuração
### Estratégia de testes

## 4. Dados
<!-- Convenções, consistência, entidades e relações globais. Referenciar schema/migrations; Mermaid erDiagram resumido quando útil, sem duplicar schema. -->

## 5. Interfaces
<!-- Padrões de API/eventos e contratos compartilhados. Referenciar OpenAPI/schema; detalhes da feature no spec. -->
| Interface | Situação | Convenção / referência |
| --- | --- | --- |

## 6. Estados e regras compartilhadas
<!-- Condição, efeito, caso de borda, justificativa; diagramas de estados quando úteis. Regras específicas pertencem ao PRD/spec. -->

## 7. Processos de segundo plano
<!-- Convenções de filas, workers, scheduler, idempotência e falhas. Processos específicos referenciados. -->
| Processo | Disparo | Garantia / falha | Situação |
| --- | --- | --- | --- |

## 8. Cliente (quando aplicável)
<!-- Convenções globais de sessão, autorização, tratamento de erros e comunicação; não duplicar telas do spec nem design system. -->

## 9. Valores e configuração
<!-- Valores globais confirmados; defaults coerentes com artefato executável; nunca segredos reais. -->
| Nome | Valor / referência | Escopo | Fonte |
| --- | --- | --- | --- |

## 10. Ambiente de desenvolvimento (quando aplicável)
<!-- Diferenças que afetam código/testes. Comandos no README/AGENTS; infraestrutura no HLD. -->

## 11. Decisões
<!-- Índice dos ADRs pertinentes; sequência comum com HLD. -->
| ADR | Decisão | Status |
| --- | --- | --- |

## 12. Questões em aberto
<!-- A definir, impacto, próxima ação, bloqueio e destino. Remover instruções e seções não pertinentes. -->
