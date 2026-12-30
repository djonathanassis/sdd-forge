# Verificação estrutural local

Use o verificador somente leitura `scripts/check-structure.py` do sdd-workflow, com Python 3.10+ do ambiente de ferramentas SDD (não runtime da aplicação). Não instale Python sem autorização. Antes de pedir G1 para PRD/spec canônica nova Standard/Strict, confira a fonte dona dos CA sozinha (não crie tasks.md para isso). Antes de fechar decomposição, execute com PRD ou spec dona dos CA e índice; antes de G3, acrescente o plano elegível. Para rascunho ainda não autorizado, use cópia temporária exclusiva ou confira em memória. Caminhos reais, não placeholders.

```bash
python3 <pasta-da-skill-sdd-workflow>/scripts/check-structure.py --requirements <prd-ou-spec.md>
python3 <pasta-da-skill-sdd-workflow>/scripts/check-structure.py --requirements <prd-ou-spec.md> --tasks <tasks.md>
python3 <pasta-da-skill-sdd-workflow>/scripts/check-structure.py --requirements <prd-ou-spec.md> --tasks <tasks.md> --plan <plan.md>
```

O formato canônico é o dos templates v0.7.19: seção `### Critérios de aceitação` com tabela ID/História-requisito-regra/Condição e resultado esperado; índice com IDs F001-T001 e link relativo tasks/.../task.md (ou — para tarefa Standard inline); campo `- Bloqueada por: Nenhuma` ou IDs separados por vírgula; seção `Evidências e bloqueios` em cada tarefa (#### inline, ## em task.md); critérios locais em checklist com `(Origem: CA-001, CA-002)` ou `(Origem: técnica)` para critério técnico adicional justificado. No plano, uma linha por ID local na tabela de critérios. Não use intervalos. Use apenas linhas de tabela simples, sem pipes escapados; outros formatos são conferidos manualmente.

- Exit 0: verificação estrutural dos itens suportados, não aprovação.
- Exit 1: inconsistências detectadas (IDs duplicados/desconhecidos, tarefa em duas fontes, cobertura ausente, dependências inexistentes/cíclicas, divergência de IDs do plano). Resolva na fonte dona e revalide aprovações afetadas.
- Exit 2: formato não suportado, arquivo ausente ou leitura impossível. Não trate como sucesso; confira manualmente ou mantenha pendência se não houver acesso.

Corrija formato de artefato canônico recém-criado na fonte dona antes de solicitar aprovação; não apresente um exit 2 como verificação concluída. Se apenas o formato mudar após aprovação, confira o delta editorial e preserve a decisão vigente; mudanças materiais reabrem o gate afetado. Não reescreva legado, nem crie artefato adicional para o parser. A verificação não interpreta significado de critérios, requisitos RF/RN/HU, exceções aceitas, decisões compartilhadas, status, dependências externas, elegibilidade, segurança, testes, revisão ou aprovação. Confira esses itens no fluxo existente. As ondas incluem todos os nós; derive as ondas pendentes e elegibilidade a partir dos estados reais. Critérios técnicos sem CA e exceções de cobertura exigem conferência humana/semântica, não aprovação automática. Registre resultado e limitações no artefato canônico existente. Não crie gate novo.
