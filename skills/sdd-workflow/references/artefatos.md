# Artefatos e organização

## 5. Estrutura de documentação

Padrão para projetos novos; em projetos existentes, preserve os caminhos e as convenções já adotadas. Não mova arquivos sem aprovação. Crie somente os documentos necessários, nunca diretórios vazios.

```text
projeto/
├── README.md
├── AGENTS.md
├── CONTEXT.md
├── GLOSSARY.md
└── docs/
    ├── concepts_brief.md
    ├── hld.md
    ├── lld.md
    ├── roadmap.md
    ├── adr/
    │   └── 001-decisao.md
    └── features/
        └── 001-nome-da-feature/
            ├── prd.md
            ├── spec.md
            ├── tasks.md
            ├── review.md
            └── tasks/
                └── 001-nome-da-tarefa/
                    ├── task.md
                    └── plan.md
```

- README.md: apresentação, instalação, execução e links para documentação. Não crie um README em docs/ por padrão. Preserve READMEs locais existentes e os que forem autorizados para bootstrap focalizado.
- AGENTS.md: instruções, convenções e referências para agentes; não copie a documentação de domínio.
- CONTEXT.md: linguagem, regras e contexto do domínio. GLOSSARY.md: vocabulário separado apenas quando necessário; caso contrário mantenha os termos no CONTEXT.md. Contextos locais são permitidos para domínios complexos, sem copiar o contexto global.
- docs/concepts_brief.md: fonte canônica da descoberta global conforme o documento descoberta.md desta skill, com visão, público, objetivos, escopo, exclusões, riscos e questões em aberto. Exija brief suficiente e aprovado em produto novo, reutilizando equivalente existente; não crie product-brief.md paralelo. Para descoberta restrita a uma feature, registre no PRD ou spec da feature, referenciando a origem; em demanda leve localizada, reutilize o registro existente. Glossário/ADRs continuam nas suas fontes donas.
- docs/roadmap.md: Fases de entrega, objetivos, critérios de avanço, IDs estáveis, prioridades, dependências, status e links das funcionalidades em produto novo (inclusive MVP único) e evolução relevante em Brownfield. Use sdd-roadmap após o brief e a arquitetura compartilhada aprovada do produto novo (HLD/LLD proporcionais ou equivalentes), conforme arquitetura.md desta skill; aprove o roadmap antes do PRD/spec da primeira funcionalidade. Em Brownfield, reutilize o roadmap/backlog vigente e confirme as decisões afetadas. Dispense o documento em mudança localizada sem necessidade de planejamento global, com justificativa em G0 e registro local da tarefa/ticket. Não antecipe specs ou planos. Fases (F01) e funcionalidades (F001) têm IDs distintos; preserve convenções existentes. Gates de produto não substituem G1–G4. Status sugeridos: Planejada, PRD pronto (quando aplicável), Spec pronta, Em andamento, Concluída. É a fonte de verdade do status da funcionalidade quando o roadmap existir; reutilize o backlog equivalente em projetos existentes. Selecione a próxima funcionalidade elegível pela ordem e dependências aprovadas; a seleção não autoriza implementação.
- docs/hld.md: arquitetura de alto nível compartilhada pelo sistema, incluindo componentes, tecnologias, integrações e infraestrutura quando relevantes; fonte aprovada antes do LLD do produto novo.
- docs/lld.md: detalhamento técnico global, incluindo organização interna, responsabilidades, padrões e convenções compartilhados; aprovado antes do roadmap do produto novo. Não duplique o design específico de uma feature. Reutilize equivalentes suficientes e aprovados; justifique dispensas separadamente no Brownfield ou mudança local.
- Mantenha HLD e LLD diretamente em docs/, sem criar uma subpasta de arquitetura em projetos novos. Em projetos existentes, reutilize os caminhos atuais e só mova documentos com aprovação explícita.
- docs/adr/: decisões arquiteturais relevantes, contexto, alternativas, decisão, consequências e status; preserve numeração existente.
- docs/features/<id>-<nome>/: toda a documentação de uma mudança relevante, incluindo novas funcionalidades, correções, refatorações ou modernizações. Use o próximo identificador disponível ou a convenção existente.
- prd.md: requisitos de produto, opcional se o spec.md bastar. spec.md: requisitos verificáveis e estratégia técnica. tasks.md: tarefas rastreáveis no perfil Standard; índice, links e ordem no perfil Strict. review.md: único registro permanente de achados, decisões, evidências e resolução, quando a revisão for acionada. Outros artefatos, como contratos, migração ou pesquisas, ficam na pasta da feature apenas quando agregarem informação distinta.
- Mudanças leves podem ser documentadas em um ticket existente com critérios de aceitação e plano curto, sem criar pasta de feature.

O orquestrador deve mapear as entradas e saídas das skills externas para esses caminhos, sem alterar os arquivos instalados nem impor layouts de terceiros. Quando uma skill não aceitar os caminhos ou formatos necessários, declare a incompatibilidade e utilize um adaptador aprovado ou o procedimento manual equivalente. Não afirme que a integração está funcionando sem verificá-la. Não utilize GitHub Spec Kit, seus comandos, templates ou infraestrutura nesta metodologia.

### Organização das tarefas no perfil Strict

```text
docs/features/001-nome-da-feature/
├── prd.md
├── spec.md
├── review.md
├── tasks.md
└── tasks/
    ├── 001-primeira-tarefa/
    │   ├── task.md
    │   └── plan.md
    └── 002-segunda-tarefa/
        ├── task.md
        └── plan.md
```

- Use identificadores estáveis, por exemplo F001-T001, e nomes descritivos. Respeite a numeração existente. Não renumere tarefas concluídas.
- tasks.md: índice com IDs, títulos, links e ordem de execução. Não copie o escopo, o status ou os critérios de cada task.md. Indique dependências por referência; mantenha as dependências específicas no task.md, sem manter duas versões manuais da mesma informação.
- task.md: fonte de verdade do status, objetivo, escopo, dependências, atribuição/consumo de decisões compartilhadas, referências aos requisitos do PRD/spec, critérios de aceitação e evidências de conclusão de uma tarefa. Status sugeridos: A fazer, Em planejamento, Aguardando aprovação, Em andamento, Bloqueada, Concluída. Registre bloqueios e resultados efetivos dos testes.
- plan.md: use sdd-plan-task somente para tarefa elegível. Registre referências sem copiar requisitos, método/cenário/teste previsto ou evidência esperada por ID de critério, seams, contratos novos/alterados/removidos e sua cobertura, decisões, arquivos/interfaces, sequência TDD, testes existentes afetados, dados, riscos/compatibilidade/rollback e documentos afetados. Não altere código nem artefatos gerados ao planejar. No Strict mantenha Aguardando aprovação até aprovação explícita da revisão atual; commit não prova aprovação. Não crie planos vazios nem antecipe tarefas futuras. Mudanças materiais retornam às fontes donas e invalidam aprovações afetadas.
- Após a aprovação explícita, delegue apenas a tarefa aprovada à sdd-implement, com TDD quando adequado. Se houver desvio material do plano, interrompa a parte afetada, revise o plano e obtenha nova aprovação. Preserve o histórico no controle de versão; não faça commits automaticamente sem autorização.
- Só marque a tarefa como Concluída após G4, registro dos resultados e satisfação da política de entrega (merge se exigido). Se aguardar entrega, mantenha status não concluído e registre a pendência. Atualize o status global no roadmap/backlog quando aplicável; só marque a funcionalidade como Concluída após validar a integração e todos os critérios da funcionalidade. Não conclua automaticamente por contagem de tarefas.
- Permita paralelismo apenas entre tarefas elegíveis, sem bloqueios nem decisões compartilhadas não resolvidas, com contratos definidos, planos aprovados quando aplicáveis, autorização e isolamento de alterações; valide a integração posteriormente. Ondas são uma projeção do grafo, não autorização.
- A pasta tasks/ e os planos individuais são padrão no perfil Strict, opcionais no Standard quando uma tarefa justificar planejamento próprio, e dispensáveis no Light. Não duplique uma tarefa entre tasks.md e task.md: ao individualizá-la, substitua o conteúdo duplicado do índice por referências.


## Modelagem visual proporcional

Use Mermaid dentro do artefato dono, somente quando esclarece relações difíceis: mapa funcional no brief, dependências no roadmap, contexto/containers no HLD, componentes e entidades no LLD, jornada no PRD, sequência/atividade/estado na spec e dependências/ondas nas tarefas. Não crie arquivo exclusivo por diagrama. Use IDs estáveis, diferencie proposta de decisão aprovada, confira sintaxe e coerência com texto/contratos; não declare renderização verificada sem ferramenta. Light: opcional; Standard/Strict: use quando materialmente útil. Ondas não autorizam paralelismo.

### Seleção de diagramas

| Artefato dono | Visual recomendado quando útil |
| --- | --- |
| Concepts Brief | flowchart: capacidades, atores e fronteiras funcionais |
| Roadmap / tasks.md | flowchart: IDs e dependências, derivadas das fontes donas |
| HLD | flowchart de contexto e containers no estilo C4 |
| LLD | flowchart de componentes/dependências, erDiagram de relações compartilhadas |
| PRD | flowchart da jornada e decisões do usuário |
| Spec | sequenceDiagram, flowchart ou stateDiagram-v2 para contratos e estados |

Não gere todos por rotina. Para Greenfield, rotule desenho proposto até aprovação; Brownfield distingue observado e planejado. Use Mermaid fenced no próprio Markdown, IDs estáveis, rótulos curtos, direção explícita e sem segredos. Valide sintaxe com ferramenta disponível e autorizada quando houver; caso contrário registre não renderizado. Confira nós/arestas contra fontes canônicas e atualize só o diagrama afetado. Não use diagramas como nova fonte de requisitos ou autorização.

### Conferência mecânica de rastreabilidade

Para novos documentos no formato canônico, use o verificador local somente leitura de `scripts/check-structure.py` (na pasta da skill sdd-workflow). Leia `references/validacao-estrutural.md` para formatos, comandos e limites. Não converta documentos legados só para atender ao parser. Resultado estrutural não substitui análise semântica, revisão independente, aprovação ou testes.
