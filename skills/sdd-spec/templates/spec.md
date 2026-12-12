# SPEC — <Nome da funcionalidade>

- Feature: <ID>
- Status: rascunho
- Data: <AAAA-MM-DD>
- Fontes: <links para PRD ou equivalente, HLD, LLD, ADRs, artefatos pertinentes>

<!-- Modelo flexível: mantenha apenas seções necessárias; no Light use registro curto existente. Preserve IDs, decisões materiais, critérios e aprovação. -->

## 1. Problema e solução
<!-- Síntese breve; com PRD, referencie o problema e o escopo já definidos. Distinga atual e desejado. -->

## 2. Requisitos e histórias de usuário
<!-- Com PRD, cite IDs e links sem duplicar. Sem PRD, registre histórias HU, RF/RN/CA verificáveis; no Strict equivalente obrigatório quando selecionado. Rastreie por ID individual. -->

## 3. Decisões de implementação
<!-- Delta por módulo e interfaces; dados, estados, erros de uso/E/S, idioma, codificação, limites, comportamento real de bibliotecas, segurança, concorrência, idempotência e observabilidade quando aplicáveis. Alternativas e razões proporcionais. Referencie fontes donas. Checklist de contratos e testes antes do G1. -->

<!-- Ambiente: referencie política Docker, layout/Compose e requisitos de execução containerizada; detalhe apenas o delta pertinente. -->

## 4. Decisões de teste
<!-- Seams existentes/propostos, módulos, nível, precedentes reais, cenários e confirmação. Teste comportamento observável. -->

<!-- Use linhas de referência concisas ou tabela quando útil. RF/RN → CA → cenário por ID, sem intervalos nem duplicação. -->

| RF/RN → CA | Cenário e resultado esperado | Seam / nível de teste |
| --- | --- | --- |

## 5. Riscos, compatibilidade, migração e rollback
<!-- Apenas aplicáveis; impacto, mitigação e reversão. -->

## 6. Fora de escopo
<!-- Referencie PRD quando existir, sem ampliar escopo. -->

## 7. Observações e questões em aberto
<!-- Propostas, pendências e bloqueios; A definir quando necessário. -->

## 8. Aprovação e encaminhamento
<!-- Registre confirmação de seams, aprovação explícita da spec, evidência de G1 e necessidade de G2. Não invente aprovação nem declare implementação autorizada. -->
