---
name: sdd-workflow
description: >-
  Orquestra um processo modular de Spec-Driven Development para projetos novos
  (Greenfield) e existentes (Brownfield), funcionalidades, refatorações, correções
  e modernizações. Seleciona as etapas e skills conforme
  o contexto e o risco, reutiliza documentação e controla a aprovação antes de codificar.
---

# Modular SDD v0.7.13

## Objetivo

Conduzir mudanças de software com especificações proporcionais ao risco, sem impor linguagem, arquitetura, metodologia externa ou documentos redundantes. Trabalhe em português por padrão, respeitando o idioma e as convenções do repositório.

## Regras

- Leia AGENTS.md, README, documentação, código relevante e configuração disponível antes de propor mudanças. Não sobrescreva decisões existentes silenciosamente.
- Priorize KISS, YAGNI, entregas incrementais, critérios de aceitação verificáveis e segurança.
- Separe fatos, hipóteses, decisões e perguntas abertas. Não invente requisitos nem métricas.
- Cada informação tem uma fonte de verdade. Referencie documentos existentes em vez de copiá-los.
- Use perguntas apenas para decisões materiais que não possam ser resolvidas com as fontes disponíveis. Faça uma pergunta por vez quando houver entrevista.
- Não implemente código antes de alinhar escopo, critérios de aceitação e plano proporcional. Solicite aprovação explícita para escopo/arquitetura novos e mudanças de alto risco. Não trate silêncio como aprovação.
- Não crie arquivos vazios ou etapas cerimoniais. Respeite o layout existente.

## 0. Configuração do projeto

Leia a configuração Modular SDD no arquivo canônico de instruções (AGENTS.md, CLAUDE.md ou equivalente existente) e referências de integração. Respeite o perfil fixo ou a seleção por risco confirmados, elevando quando necessário sem rebaixar Strict, além dos caminhos e políticas de entrega. A preparação integrada é responsabilidade de `sdd-setup`; não repita setup válido. Se o usuário pedir setup ou houver falta/conflito material de configuração, recomende `sdd-setup`; só execute mudanças de configuração mediante aprovação. Para uma demanda simples com contexto suficiente, não torne o setup pré-condição burocrática. Sem configuração de uma integração necessária, declare a pendência e use alternativa autorizada conforme os gates; nunca simule disponibilidade. Não crie configuração duplicada nem contorne invocação manual de setup externo. Instalação com --no-egm/--no-matt não remove dependências já instaladas nem libera gates. Ao usar Matt, forneça a spec canônica e respeite confirmação de seams e baseline de revisão; ausência de integração deve ser tratada explicitamente. Use `sdd-doctor` quando houver falha, dúvida de disponibilidade ou diagnóstico solicitado; não torne o diagnóstico obrigatório a cada tarefa. O relatório de instalação não comprova execução real nem aprova gates. Na entrada de cada gate, confira automaticamente as afirmações de estado do arquivo de instruções (commit base, revisões executadas, comandos disponíveis) contra o repositório e os artefatos; se divergirem, informe e proponha corrigir a instrução, sem tratá-la como fonte de estado.

## 1. Identifique o ponto de entrada

Classifique o contexto por área afetada, não pela idade do repositório. Um novo módulo dentro de um produto existente é uma mudança Brownfield com descoberta local, não uma reconstrução do produto.

### Greenfield — projeto novo

- Inspecione o diretório e confirme o que já existe. Preserve arquivos e trabalho do usuário.
- Quando problema, público, objetivos ou escopo estiverem indefinidos, utilize Discovery (preferencialmente egm-brainstorm). Registre objetivos, exclusões, critérios de sucesso e restrições proporcionais à demanda; não exija um product-brief separado se a fonte existente for suficiente.
- Estabeleça princípios, convenções e decisões arquiteturais somente quando necessários. Use os módulos próprios de especificação e planejamento, sem produzir artefatos que se sobreponham.
- Se houver múltiplas funcionalidades, organize o roadmap e entregue uma fatia verificável de cada vez.

### Brownfield — projeto existente

- Comece em modo de inspeção: leia instruções locais, documentação, estrutura, manifests, dependências, configuração, testes, contratos, migrations e código da área afetada. Consulte histórico do Git quando útil. Não exponha segredos; não execute operações destrutivas ou altere arquivos nessa etapa.
- Identifique arquitetura real, convenções, limites, dependências, invariantes, contratos públicos, comportamento atual e cobertura de testes relevante. Registre evidências por caminho/símbolo e separe lacunas de hipóteses. Não presuma que a documentação ou o código isoladamente expressem a intenção do negócio.
- Reaproveite tickets, especificações, README, ADRs e outros artefatos existentes. Não reinicie a descoberta global, não imponha uma nova arquitetura e não reescreva documentação que já atende à necessidade.
- Acione Bootstrap apenas se faltar contexto relevante. Prefira egm-bootstrap quando disponível e compatível; a skill cria/atualiza READMEs EGM. Delimite a área, apresente a proposta de documentação e obtenha autorização para escrevê-la; não gere READMEs indiscriminadamente. Se ausente, faça levantamento manual focalizado, com limitações explícitas.
- Acione Discovery apenas para problema, valor ou escopo novos/incertos. Para divergências materiais, compare código, testes, contratos e documentos; use egm-drift-report quando compatível e útil. Não confunda comportamento observado com comportamento desejado. Resolva conflitos materiais com o usuário antes de modificar a fonte de verdade.
- Especifique o delta: comportamento atual, comportamento desejado, itens preservados, critérios de aceitação, componentes afetados, compatibilidade, testes de regressão e migração/rollback quando aplicáveis. Preserve interfaces públicas e decisões existentes salvo mudança aprovada.
- Antes de alterar comportamento crítico, estabeleça uma linha de base com testes existentes ou testes de caracterização quando viáveis. Se não puder executar testes, registre o impedimento. Não reverta alterações do usuário nem faça refatorações fora do escopo.

## 2. Classifique a demanda

Identifique: projeto novo, funcionalidade, correção, refatoração, modernização ou mudança arquitetural. Correção: reprodução, resultado esperado e teste de regressão. Refatoração: comportamento a preservar e critérios de melhoria. Modernização: compatibilidade, migração e rollback proporcionais ao risco. Localize a área afetada e os artefatos existentes. Classifique o risco:

- **Leve**: alteração localizada, requisitos claros, reversível, baixo impacto.
- **Padrão**: novo comportamento, múltiplos componentes, regras de domínio ou integrações relevantes.
- **Rigoroso**: dinheiro, autenticação/autorização, dados sensíveis, migração destrutiva, contratos públicos, alta disponibilidade, mudança irreversível ou grande impacto operacional.

Não use tamanho do repositório como único critério. Em caso de risco material incerto, eleve o perfil até esclarecê-lo.

Os perfis são somente Light, Standard e Strict. Dentro do perfil, selecione os módulos e o nível de detalhe pelo risco e pela complexidade, avaliando em conjunto estes indicadores: impacto (usuários, dados, contratos públicos), reversibilidade, dependências (entre tarefas, sistemas e equipes), criticidade (dinheiro, segurança, dados sensíveis, disponibilidade), quantidade de tarefas previstas e de componentes afetados. Nenhum indicador isolado é critério absoluto: poucas tarefas não dispensam revisão de um contrato público, e muitas tarefas simples não exigem arquitetura. Os mínimos do perfil não são dispensados (no Strict: PRD ou equivalente, spec, G2 com revisão independente ou humana registrada, task.md e plan.md por tarefa). Registre no G0, na spec ou no registro equivalente, os indicadores avaliados e a justificativa de cada módulo usado ou dispensado; essa justificativa é revisada pelo humano junto com a aprovação do G1.

Mostre ao usuário: tipo de demanda, perfil, justificativa, etapas escolhidas, etapas omitidas e artefatos reaproveitados. Para trabalho novo, confirme o escopo; para uma correção pequena já autorizada, prossiga com plano e critérios proporcionais sem exigir rituais extras.

## 3. Selecione módulos

| Módulo | Ative quando | Saída esperada |
| --- | --- | --- |
| Contexto / Bootstrap | Projeto existente com lacunas documentais relevantes | Evidências no plano existente; README ou documentação focalizada quando autorizada |
| Discovery | Problema, valor ou escopo ainda não estão claros | concepts_brief.md ou registro equivalente existente |
| Domínio | Há termos ambíguos, invariantes ou regras complexas | CONTEXT.md; GLOSSARY.md separado e ADRs somente quando justificados, conforme convenção local |
| Princípios | Projeto novo sem regras ou princípios precisam mudar | AGENTS.md na raiz, ou instruções equivalentes existentes, sem duplicação |
| Requisitos do produto (PRD) | Funcionalidade com requisitos de produto que justifiquem documento separado | prd.md, sem duplicar o spec.md |
| Especificação | Mudança de comportamento ou requisito novo | spec.md com requisitos e estratégia técnica, ou critérios e plano curto no ticket para mudança leve |
| Clarificação | Há ambiguidade material | Atualização da fonte de requisitos |
| Arquitetura | A solução muda limites, integrações ou decisões estruturais | Estratégia técnica no spec.md; HLD, LLD e ADRs globais somente quando agregam informação distinta |
| Roadmap | Existem várias funcionalidades com dependências/prioridades | roadmap.md ou backlog existente |
| Revisão | Risco relevante ou decisões difíceis | Parecer, achados e resolução registrada |
| Tarefas | Há trabalho em múltiplos passos ou dependências | Leve: plano curto; Padrão: tasks.md; Rigoroso: tasks.md como índice e tasks/<id>-<nome>/task.md + plan.md individual |
| Implementação | Critérios e plano estão alinhados, com aprovações necessárias | Código, testes e resultados de validação |
| Convergência | Após implementação | Comparação com critérios e tarefas pendentes, se houver |

## 4. Roteamento para ferramentas

Descubra as skills e comandos realmente disponíveis no ambiente. Não invente chamadas, não instale dependências sem autorização e não afirme ter executado uma skill indisponível.

- Contexto: preferir egm-bootstrap para documentação de código existente quando necessário e com suporte a seus agentes; egm-drift-report para divergências relevantes quando houver artefatos compatíveis. Não execute varredura global por padrão.
- Discovery: preferir egm-brainstorm (ver Integração EGM). Peça que as decisões em aberto do brief venham classificadas como "produto (PRD)" ou "técnica (spec)"; o PRD só trata as de produto e a spec as técnicas, referenciando o número da decisão do brief sem copiá-la. Se não houver suporte aos subagentes independentes exigidos pelo EGM, informe o bloqueio e ofereça descoberta simples, sem chamá-la de revisão EGM.
- Domínio: preferir as primitivas grilling e domain-modeling, respeitando as restrições de invocação da versão instalada; grill-with-docs pode exigir invocação explícita pelo usuário. Encaminhe a configuração inicial ou incompatível para sdd-setup, que orienta a invocação explícita de setup-matt-pocock-skills quando exigida, preservando os caminhos desta metodologia.
- Arquitetura e requisitos: use sdd-hld para HLD, sdd-lld para LLD e ADRs, sdd-roadmap para roadmap, sdd-prd para PRD e sdd-spec para especificação técnica. Carregue apenas a skill pertinente à etapa; não suponha que skills estejam disponíveis sem verificar.
- Ciclo HLD/LLD: sdd-hld e sdd-lld oferecem criar, revisar (somente a pedido explícito) e atualizar pontualmente. Use o modo adequado, sem reabrir decisões confirmadas. Coordene impactos entre ambas com origem, escopo e aprovações registradas, sem ciclos. LLD guarda mecanismos compartilhados e referencia artefatos donos; design específico fica no spec. Não altere código fora da tarefa aprovada. Mudanças materiais exigem revalidação das aprovações e gates afetados; revisão do HLD não substitui G2. Em G4 confira a sincronização documental aplicável.
- PRD: use sdd-prd em modo criar, revisar ou atualizar. Parta do concepts_brief.md, roadmap/backlog e glossário existentes ou contexto aprovado. O PRD possui requisitos de produto, histórias, critérios e riscos; a spec referencia seus IDs sem duplicar requisitos. PRD aprovado e sem bloqueios permite registrar PRD pronto quando houver roadmap, mas não encerra G1 nem autoriza implementação. Issue tracker é opcional e não substitui o PRD local por padrão; não publique automaticamente nem marque ready-for-agent antes dos gates pertinentes. Mudanças materiais reabrem aprovações afetadas.
- Spec: use sdd-spec em modo criar, revisar ou atualizar. Sintetize decisões e requisitos existentes, código e testes pertinentes, sem reiniciar descoberta. Referencie IDs do PRD; sem PRD, registre requisitos verificáveis no spec. Confirme seams e decisões materiais; lacunas bloqueantes retornam à clarificação. Spec aprovada e G1 atendido permitem atualizar `Spec pronta` quando houver roadmap, sem representar G2/G3. No Strict, revisão independente compatível ou humana registrada é necessária antes de decompor tarefas. A revisão interna da spec não substitui G2. Publicação no tracker é opcional; não marque ready-for-agent automaticamente. Mudanças materiais exigem revalidação dos artefatos e aprovações afetados.
- Especificação e planejamento: o spec.md é a fonte de verdade para a solução técnica da mudança, com links para o PRD quando existente. Inclua requisitos, critérios de aceitação, componentes afetados, estratégia de implementação, testes e riscos proporcionais. Não exija plan.md separado da spec para a feature; no Strict, o plan.md é por tarefa (sdd-plan-task). Se o PRD não existir, consolide os requisitos funcionais no spec.md. Se uma skill externa exigir product-brief.md, adapte a entrada a partir de concepts_brief.md ou do contexto equivalente; não crie uma cópia redundante apenas para satisfazer o nome do arquivo.
- Tarefas: use sdd-tasks para decompor a spec aprovada em fatias verticais tracer bullet, com critérios rastreáveis, bloqueios explícitos, decisões compartilhadas com proprietária e ondas derivadas. Justifique prefactoring ou expandir–migrar–contrair quando necessário. Confirme a decomposição com o usuário; no Strict, G2 deve estar concluído antes dela. No Padrão, tasks.md é fonte de verdade das tarefas não individualizadas; no Rigoroso, tasks.md é índice e task.md é fonte de verdade de cada tarefa. Use sdd-plan-task apenas para a próxima tarefa elegível, sem criar planos futuros vazios. Ondas não autorizam execução paralela nem substituem G3. Tracker opcional, sem ready-for-agent automático. Se a skill estiver indisponível, use o procedimento manual equivalente respeitando as mesmas regras.
- Revisão: use egm-review/egm-resolve apenas com artefatos e ambiente compatíveis, conforme a Integração EGM; não presuma que um spec.md é aceito diretamente. Em risco rigoroso, exija revisão independente ou revisão humana explicitamente registrada. Se não for possível, mantenha o gate pendente. O resultado é sempre consolidado em `review.md` pela workflow, que decide o G2.
- Implementação: delegue a execução de uma única tarefa/mudança elegível à sdd-implement após os gates e aprovações aplicáveis. Ela coordena TDD, simplify opcional, code-review, conferência de critérios e contratos, sincronização documental, verificação completa e entrega. Não duplique essas etapas no workflow; receba as evidências, verifique G4 e a condição de entrega antes de avançar. Se indisponível, procedimento manual equivalente somente quando autorizado. Não declare testes aprovados sem executá-los.

Se um módulo necessário não tiver ferramenta, execute o procedimento manual equivalente quando autorizado, deixando clara a diferença. Nunca simule subagentes independentes.

### Invocação manual e retomada

Quando uma skill exigir invocação pelo usuário (metadado `disable-model-invocation` ou equivalente), não a contorne lendo o arquivo como substituto. Pare e entregue, numa única mensagem: o comando completo pronto para copiar, com os argumentos preenchidos (no Claude Code, `/<plugin>:<skill> <argumentos>` para plugins ou `/<skill> <argumentos>` para skills locais; no OpenCode, o nome da skill e o texto dos argumentos para o usuário pedir ao agente que a carregue; a forma de invocação manual no OpenCode não foi validada nesta versão), o que a skill vai produzir e onde, as respostas recomendadas para as pausas que ela fará, e a frase para retomar (por exemplo "retome o sdd-workflow após a revisão"). Ao retomar, confira as saídas reais antes de avançar.

### Integração EGM

Não altere o fluxo nem as skills do EGM; use apenas parâmetros e modos oficiais da versão instalada, e preserve seus relatórios.
- Caminhos: o brief usa a linha `EGM artifact directory: docs` do arquivo de instruções (configurada pelo sdd-setup) ou o mesmo valor no comando. A revisão recebe `EGM artifact directory: docs/features/<id>/review`, `GoldfishContext` com AGENTS.md, PRD e brief quando existirem, e o arquivo da spec. Oriente a não usar "Publish as RFC" quando o brief canônico é `docs/concepts_brief.md`.
- Modo: escolha o `Step` pelo risco e complexidade registrados. O fluxo de spec completo (`feature_spec`) é o padrão do Strict. A execução de um estágio isolado (por exemplo `Step: 7`) só pode ser usada se a versão instalada a suportar oficialmente (confira os Inputs da `egm-review` instalada) e com justificativa registrada; caso contrário, use o fluxo completo.
- Decisão: a pausa final do EGM (por exemplo "Conclude review and begin detailed implementation planning") não decide o G2. Depois do EGM, consolide em `docs/features/<id>/review.md` os achados por ID, a classificação, a resolução e links para os relatórios nativos; só então decida o G2.
- Rodadas: dentro de cada execução, o EGM segue seu limite nativo de re-auditoria. O limite do projeto conta as execuções de revisão por gate (padrão: 2) e todo achado conta, inclusive o que nasce de uma correção aplicada. Atingido o limite, permita uma única checagem focada das correções finais (um revisor isolado, só os trechos alterados); se ainda restar bloqueio, solicite decisão humana. Não inicie ciclos ilimitados nem dispense requisitos obrigatórios.
- Resolução: aplique as correções aceitas como edições pontuais e confira cada uma contra o relatório de resolução antes da rodada seguinte.

### Integração Matt Pocock

Não altere as skills de Matt Pocock; adapte as entradas.
- tdd: siga o funcionamento nativo (vermelho → verde; a refatoração ocorre a partir dos achados do code-review). Teste de regressão que nasce verde é registrado como tal; não fabrique uma fase vermelha.
- code-review: informe a base registrada na tarefa, a spec e o plano por caminho e, como escopo, os arquivos previstos no plano, para que o diff fique isolado de mudanças documentais ou alheias.
- setup-matt-pocock-skills e grill-with-docs: invocação manual, com as respostas prontas fornecidas pelo sdd-setup.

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
- docs/concepts_brief.md: resultado da descoberta global, com objetivos, exclusões, alternativas, decisões, critérios de sucesso e questões em aberto relevantes. Não exija um product-brief.md adicional. Para descoberta restrita a uma feature, registre seus resultados no PRD ou spec da feature, referenciando a origem; use um concepts_brief.md local apenas se necessário.
- docs/roadmap.md: Fases de entrega, objetivos, critérios de avanço, IDs estáveis, prioridades, dependências, status e links das funcionalidades quando houver necessidade de roadmap. Use sdd-roadmap a partir de docs/concepts_brief.md ou fonte equivalente existente. Fases (F01) e funcionalidades (F001) têm IDs distintos; preserve convenções existentes. Gates de produto não substituem G1–G4. Status sugeridos: Planejada, PRD pronto (quando aplicável), Spec pronta, Em andamento, Concluída. É a fonte de verdade do status da funcionalidade quando o roadmap existir; reutilize o backlog equivalente em projetos existentes.
- docs/hld.md: arquitetura de alto nível compartilhada pelo sistema, incluindo componentes, tecnologias, integrações e infraestrutura quando relevantes.
- docs/lld.md: detalhamento técnico global, incluindo organização interna, responsabilidades, padrões e convenções quando necessário. Não duplique o design específico de uma feature.
- Mantenha HLD e LLD diretamente em docs/, sem criar uma subpasta de arquitetura em projetos novos. Em projetos existentes, reutilize os caminhos atuais e só mova documentos com aprovação explícita.
- docs/adr/: decisões arquiteturais relevantes, contexto, alternativas, decisão, consequências e status; preserve numeração existente.
- docs/features/<id>-<nome>/: toda a documentação de uma mudança relevante, incluindo novas funcionalidades, correções, refatorações ou modernizações. Use o próximo identificador disponível ou a convenção existente.
- prd.md: requisitos de produto, opcional se o spec.md bastar. spec.md: requisitos verificáveis e estratégia técnica. tasks.md: tarefas rastreáveis no perfil Padrão; índice, links e ordem no perfil Rigoroso. review.md: achados, decisões e resolução, quando a revisão for acionada. Outros artefatos, como contratos, migração ou pesquisas, ficam na pasta da feature apenas quando agregarem informação distinta.
- Mudanças leves podem ser documentadas em um ticket existente com critérios de aceitação e plano curto, sem criar pasta de feature.

O orquestrador deve mapear as entradas e saídas das skills externas para esses caminhos, sem alterar os arquivos instalados nem impor layouts de terceiros. Quando uma skill não aceitar os caminhos ou formatos necessários, declare a incompatibilidade e utilize um adaptador aprovado ou o procedimento manual equivalente. Não afirme que a integração está funcionando sem verificá-la. Não utilize GitHub Spec Kit, seus comandos, templates ou infraestrutura nesta metodologia.

### Organização das tarefas no perfil Rigoroso (Strict)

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
- Após a aprovação explícita, delegue apenas a tarefa aprovada à sdd-implement, com TDD quando adequado. Se houver desvio material do plano, interrompa a parte afetada, revise o plano e obtenha nova aprovação. Preserve o histórico no controle de versão; não faça commits automaticamente sem autorização. Se o arquivo de instruções habilita a política opcional de commits locais e o tasks.md da feature registra a autorização do humano (data e evidência), um commit local após o G4 de cada tarefa dessa feature dispensa nova pergunta; push, PR e merge sempre exigem autorização própria.
- Defeito em tarefa já concluída cuja decisão pertence a outra tarefa: não corrija silenciosamente. Apresente ao humano as saídas: exceção aprovada na tarefa atual (com atualização pontual da fonte dona e critério na tarefa atual), nova tarefa, ou risco aceito na spec. Registre a decisão nos documentos donos.
- Só marque a tarefa como Concluída após G4, registro dos resultados e satisfação da política de entrega (merge se exigido). Se aguardar entrega, mantenha status não concluído e registre a pendência. Atualize o status global no roadmap/backlog quando aplicável; só marque a funcionalidade como Concluída após validar a integração e todos os critérios da funcionalidade. Não conclua automaticamente por contagem de tarefas.
- Permita paralelismo apenas entre tarefas elegíveis, sem bloqueios nem decisões compartilhadas não resolvidas, com contratos definidos, planos aprovados quando aplicáveis, autorização e isolamento de alterações; valide a integração posteriormente. Ondas são uma projeção do grafo, não autorização.
- A pasta tasks/ e os planos individuais são padrão no perfil Rigoroso, opcionais no Padrão quando uma tarefa justificar planejamento próprio, e dispensáveis no Leve. Não duplique uma tarefa entre tasks.md e task.md: ao individualizá-la, substitua o conteúdo duplicado do índice por referências.

## 6. Perfis de execução

- Leve (Light): contexto → critérios verificáveis → plano curto → sdd-implement (código/testes e validação proporcional). Pode usar ticket existente sem criar pasta de especificação.
- Padrão (Standard): discovery se necessária → PRD se necessário → spec e clarificação → tasks.md → sdd-implement (implementação incremental e validação). Acrescente domínio, roadmap, arquitetura global ou revisão quando acionados. Individualize tarefas somente quando necessário.
- Rigoroso (Strict): contexto e discovery conforme necessidade → PRD com requisitos funcionais (reutilize documento equivalente existente quando suficiente) → spec e clarificação com riscos, testes, segurança e rollback quando aplicável → revisão independente ou humana registrada em review.md ou equivalente → decomposição em tasks.md e task.md individuais → para cada tarefa: elaborar plan.md → aprovação explícita do plano → sdd-implement (testes, revisão, verificação, sincronização, G4 e entrega) → próxima tarefa elegível. Ao final, valide a funcionalidade e atualize o roadmap/backlog se existente. Reabra a etapa anterior se encontrar inconsistência.

## 7. Gates e retomada

- G0: ponto de entrada e tipo de demanda identificados; para Brownfield, contexto afetado e comportamento atual suficientemente compreendidos, lacunas e conflitos registrados.
- G1: problema, escopo e exclusões claros; critérios de aceitação testáveis; dúvidas críticas resolvidas.
- G2: plano coerente com a especificação e princípios; riscos materiais tratados; revisão concluída quando obrigatória.
- G3: tarefas rastreáveis e verificáveis; autorização para implementar quando necessária. No perfil Rigoroso, este gate é repetido por tarefa: dependências satisfeitas, task.md e plan.md alinhados à especificação, cobertura verificável de cada critério e contrato, sem decisões materiais abertas, plano na revisão atual explicitamente aprovado antes de codificar. A aprovação de uma tarefa não autoriza automaticamente as seguintes.
- G4: critérios atendidos, testes executados com resultados registrados; divergências e limitações declaradas; documentação afetada atualizada; no Brownfield, regressões relevantes, compatibilidade e migração verificadas quando aplicáveis. A execução da sdd-implement fornece as evidências; verificação obrigatória não executada ou bloqueio material mantém G4 pendente. Conclusão ainda depende da política de entrega.

Em cada gate, separe verificação automática de aprovação humana:

| Gate | Verificação automática (agente) | Aprovação humana |
| --- | --- | --- |
| G1 | Rastreabilidade por ID entre PRD/equivalente, spec e cenários; ausência de placeholders e questões críticas | Aprovação da spec (e do PRD quando separado) |
| G2 | Consolidação dos achados em review.md; rodadas dentro do limite; correções aplicadas conferidas | Decisão do G2 quando houver achados não resolvidos ou no limite de rodadas; no Strict sem revisão independente concluída, revisão humana registrada |
| G3 | Dependências concluídas, critérios cobertos no plano, contratos mapeados, decisões sem pendência | Aprovação da revisão atual do plano (Strict) |
| G4 | Testes e verificação completa executados, critérios e contratos conferidos, revisão de código concluída, documentos sincronizados | Somente para decisão material pendente ou autorização de entrega (commit/push/merge) não coberta pela política |

Nova aprovação só é exigida por mudança material de requisito, contrato, arquitetura ou escopo. Ajustes editoriais, de rastreabilidade ou de redação, e correções sem efeito em contrato, são aplicados e registrados sem reabrir aprovação. Aprovações relacionadas podem ser pedidas numa única interação (por exemplo: decomposição e plano da primeira tarefa elegível; reaprovação da spec e decisão do G2; G4 e autorização de commit), desde que cada decisão seja apresentada separadamente e registrada no documento dono com data e evidência.

Ao retomar uma sessão, inspecione os artefatos e o estado do repositório para identificar o último gate comprovadamente atendido. No perfil Rigoroso, consulte tasks.md e os task.md individuais para identificar a próxima tarefa elegível e verifique a aprovação do respectivo plan.md. Não repita entrevistas resolvidas. Se houver conflito entre código e documentos, reporte e resolva na fonte de verdade antes de continuar.

## 8. Encerramento

Informe o que mudou, quais critérios e testes foram verificados, o que não pôde ser verificado, decisões pendentes e próximos passos concretos. Não marque trabalho incompleto como finalizado.

## Instalação e compatibilidade

A instalação é responsabilidade de install.sh, não desta skill. EGM em Claude Code deve utilizar o plugin nativo. No OpenCode, a configuração experimental do EGM é separada e não comprova isolamento; não declare o módulo disponível fora da sessão compatível nem simule revisores. Os sete módulos próprios sdd-hld, sdd-lld, sdd-roadmap, sdd-prd, sdd-spec, sdd-tasks e sdd-plan-task substituem sdd-design; sdd-implement coordena a execução. São inspirados na Full Cycle, não cópias das skills oficiais.
