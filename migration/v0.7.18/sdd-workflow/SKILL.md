---
name: sdd-workflow
description: >-
  Orquestra um processo modular de Spec-Driven Development para projetos novos
  (Greenfield) e existentes (Brownfield), funcionalidades, refatorações, correções
  e modernizações. Seleciona as etapas e skills conforme
  o contexto e o risco, reutiliza documentação e controla a aprovação antes de codificar.
---

<!-- Modular SDD release: 0.7.18 -->

# Modular SDD — v0.7.18

## Objetivo

Conduzir mudanças de software com especificações proporcionais ao risco, sem impor linguagem, arquitetura, metodologia externa ou documentos redundantes. Trabalhe em português por padrão, respeitando o idioma e as convenções do repositório.

## Regras

- Leia AGENTS.md, README, documentação, código relevante e configuração disponível antes de propor mudanças. Não sobrescreva decisões existentes silenciosamente.
- Priorize KISS, YAGNI, entregas incrementais, critérios de aceitação verificáveis e segurança.
- Separe fatos, hipóteses, decisões e perguntas abertas. Não invente requisitos nem métricas.
- Cada informação tem uma fonte de verdade. Referencie documentos existentes em vez de copiá-los.
- Use perguntas apenas para decisões materiais que não possam ser resolvidas com as fontes disponíveis. Faça uma pergunta por vez em entrevista; agrupe confirmações relacionadas quando a descoberta já terminou, sem presumir aprovação.
- Não implemente código antes de alinhar escopo, critérios de aceitação e plano proporcional. Solicite aprovação explícita para escopo/arquitetura novos e mudanças de alto risco. Não trate silêncio como aprovação.
- Não crie arquivos vazios ou etapas cerimoniais. Respeite o layout existente.

### Entrada mínima e autonomia

O usuário descreve o objetivo, os requisitos e restrições de produto; não precisa repetir Docker, layout, gates, documentos, testes, Git ou integrações. Recupere essas políticas das fontes canônicas e desta skill. Identifique conflitos e pergunte somente decisões materiais faltantes. Não transforme uma decisão técnica reversível e dentro do escopo em nova aprovação de rotina. No Light, requisitos explícitos e critérios diretamente derivados, com plano curto sem decisão material nova, podem ser registrados como autorização de escopo da demanda; indique a evidência real, não invente aprovação dos seams nem de ações Git. Se a skill externa exigir confirmação específica, respeite-a. Não dispense aprovação obrigatória de Standard/Strict ou de mudança material. Log de validação da metodologia só quando solicitado, sem virar artefato obrigatório.

### Consulta técnica e idioma

Use o idioma confirmado no arquivo canônico em mensagens, perguntas, relatórios e documentação nova; preserve código, identificadores, mensagens de ferramentas e citações no original. Português por padrão. Consulte fontes proporcionais à dúvida e à versão instalada: Context7 se disponível, documentação oficial, repositório oficial da revisão pertinente, código-fonte instalado e teste isolado quando necessário. Fonte indisponível (inclusive cota) não prova incompatibilidade: registre limitação, use alternativa confiável sem repetir chamadas falhas; não alegue ter consultado fonte inacessível. Bloqueie apenas a decisão que não puder ser confirmada com segurança. Sondagens de runtime continuam em containers.

## 0. Configuração do projeto

Leia a configuração Modular SDD no arquivo canônico de instruções (AGENTS.md, CLAUDE.md ou equivalente existente) e referências de integração. Respeite o perfil fixo ou a seleção por risco confirmados, elevando quando necessário sem rebaixar Strict, além dos caminhos e políticas de entrega. A preparação integrada é responsabilidade de `sdd-setup`; não repita setup válido. Se o usuário pedir setup ou houver falta/conflito material de configuração, recomende `sdd-setup`; só execute mudanças de configuração mediante aprovação. Para uma demanda simples com contexto suficiente, não torne o setup pré-condição burocrática. Sem configuração de uma integração necessária, declare a pendência e use alternativa autorizada conforme os gates; nunca simule disponibilidade. Não crie configuração duplicada nem contorne invocação manual de setup externo. Instalação com --no-egm/--no-matt não remove dependências já instaladas nem libera gates. Ao usar Matt, forneça a spec canônica e respeite confirmação de seams e baseline de revisão; ausência de integração deve ser tratada explicitamente. Use `sdd-doctor` quando houver falha, dúvida de disponibilidade ou diagnóstico solicitado; não torne o diagnóstico obrigatório a cada tarefa. O relatório de instalação não comprova execução real nem aprova gates. Após instalação/atualização ou quando a demanda exige release específico, confirme a versão e origem efetivamente carregadas, não apenas VERSION no disco. Se não verificável, declare a incerteza; se houver divergência material, pause e oriente recarregar/reiniciar quando necessário, sem instalar automaticamente. Não repita diagnóstico de versão a cada tarefa sem motivo.

### Ambiente obrigatório (todos os perfis)

Docker e Docker Compose são a política de desenvolvimento. Leia a configuração canônica e o ambiente real no G0; se ausente ou incompatível, encaminhe a configuração ao setup e a infraestrutura necessária a uma tarefa/mudança aprovada, sem novos gates. Greenfield: aplicação única na raiz, monorepo para Full Stack com aplicações independentes ou serviços relacionados; não crie frontend vazio. Em monorepo novo, `docker-compose.yml` raiz agrega os `docker-compose.yml` locais por `include`; aplicação única define serviços diretamente. Brownfield: preserve layout e nomes Compose equivalentes existentes, planeje migração explícita se necessária; não imponha reestruturação fora do escopo. Não assuma microserviços nem adicione infraestrutura supérflua.

Registre requisitos de ambiente e critérios verificáveis na spec ou equivalente (G1); revisão e plano aplicáveis consideram o ambiente. Coordene bootstrap containerizado como parte da primeira tarefa autorizada (ou tarefa de infraestrutura justificada), inclusive geradores, instalação e sondagens que executem runtimes. Antes de execução, confirme Docker Compose, daemon e contexto de desenvolvimento autorizado; se faltarem, mantenha trabalho dependente bloqueado, sem instalar runtimes no host nem executar testes nativos. Descoberta, documentação e planejamento podem seguir. G4 exige evidência de verificações reais dentro dos containers, inclusive regressões. Para testes de migração e validações de infraestrutura, prefira cópia/worktree ou projeto Compose de teste isolado com escopo aprovado; nunca altere o projeto original ou seus volumes por inferência. Em Brownfield sem Docker, uma baseline histórica do host não comprova G4; não execute runtimes no host como fallback, use baseline em container quando viável ou registre limitação. Não crie HLD/LLD somente por usar Docker; quando aplicáveis, use-os para decisões globais e referencie as fontes, sem duplicação.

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

- **Light**: alteração localizada, requisitos claros, reversível, baixo impacto.
- **Standard**: novo comportamento, múltiplos componentes, regras de domínio ou integrações relevantes.
- **Strict**: dinheiro, autenticação/autorização, dados sensíveis, migração destrutiva, contratos públicos, alta disponibilidade, mudança irreversível ou grande impacto operacional.

Não use tamanho do repositório, número de tarefas ou de componentes como critério absoluto. Avalie impacto, reversibilidade, dependências, criticidade, contratos públicos e dados; preserve o mínimo do perfil escolhido. Não crie subperfis. No G0 registre brevemente perfil, indicadores e módulos necessários/dispensados com motivo, na spec ou registro existente (sem novo arquivo). Reavalie somente se surgirem riscos materiais. Em caso de risco material incerto, eleve o perfil até esclarecê-lo.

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
| Tarefas | Há trabalho em múltiplos passos ou dependências | Light: plano curto; Standard: tasks.md; Strict: tasks.md como índice e tasks/<id>-<nome>/task.md + plan.md individual |
| Implementação | Critérios e plano estão alinhados, com aprovações necessárias | Código, testes e resultados de validação |
| Convergência | Após implementação | Comparação com critérios e tarefas pendentes, se houver |

## 4. Roteamento para ferramentas

Descubra as skills e comandos realmente disponíveis no ambiente. Não invente chamadas, não instale dependências sem autorização e não afirme ter executado uma skill indisponível.

- Contexto: preferir egm-bootstrap para documentação de código existente quando necessário e com suporte a seus agentes; egm-drift-report para divergências relevantes quando houver artefatos compatíveis. Não execute varredura global por padrão.
- Discovery: preferir egm-brainstorm. Se não houver suporte aos subagentes independentes exigidos pelo EGM, informe o bloqueio e ofereça descoberta simples, sem chamá-la de revisão EGM.
- Domínio: preferir as primitivas grilling e domain-modeling, respeitando as restrições de invocação da versão instalada; grill-with-docs pode exigir invocação explícita pelo usuário. Encaminhe a configuração inicial ou incompatível para sdd-setup, que orienta a invocação explícita de setup-matt-pocock-skills quando exigida, preservando os caminhos desta metodologia.
- Arquitetura e requisitos: use sdd-hld para HLD, sdd-lld para LLD e ADRs, sdd-roadmap para roadmap, sdd-prd para PRD e sdd-spec para especificação técnica. Carregue apenas a skill pertinente à etapa; não suponha que skills estejam disponíveis sem verificar.
- Ciclo HLD/LLD: sdd-hld e sdd-lld oferecem criar, revisar (somente a pedido explícito) e atualizar pontualmente. Use o modo adequado, sem reabrir decisões confirmadas. Coordene impactos entre ambas com origem, escopo e aprovações registradas, sem ciclos. LLD guarda mecanismos compartilhados e referencia artefatos donos; design específico fica no spec. Não altere código fora da tarefa aprovada. Mudanças materiais exigem revalidação das aprovações e gates afetados; revisão do HLD não substitui G2. Em G4 confira a sincronização documental aplicável.
- PRD: use sdd-prd em modo criar, revisar ou atualizar. Parta do concepts_brief.md, roadmap/backlog e glossário existentes ou contexto aprovado. O PRD possui requisitos de produto, histórias, critérios e riscos; a spec referencia seus IDs sem duplicar requisitos. Quando o workflow agrupar G1, pode encaminhar rascunho PRD à spec, sem fechar G1 até ambos estarem explicitamente aprovados. PRD aprovado e sem bloqueios permite registrar PRD pronto quando houver roadmap, mas não encerra G1 nem autoriza implementação. Issue tracker é opcional e não substitui o PRD local por padrão; não publique automaticamente nem marque ready-for-agent antes dos gates pertinentes. Mudanças materiais reabrem aprovações afetadas.
- Spec: use sdd-spec em modo criar, revisar ou atualizar. Sintetize decisões e requisitos existentes, código e testes pertinentes, sem reiniciar descoberta. Referencie IDs do PRD; sem PRD, registre requisitos verificáveis no spec. Confirme seams e decisões materiais; lacunas bloqueantes retornam à clarificação. Spec aprovada e G1 atendido permitem atualizar `Spec pronta` quando houver roadmap, sem representar G2/G3. No Strict, revisão independente compatível ou humana registrada é necessária antes de decompor tarefas. A revisão interna da spec não substitui G2. Publicação no tracker é opcional; não marque ready-for-agent automaticamente. Mudanças materiais exigem revalidação dos artefatos e aprovações afetados.
- Especificação e planejamento: o spec.md é a fonte de verdade para a solução técnica da mudança, com links para o PRD quando existente. Inclua requisitos, critérios de aceitação, componentes afetados, estratégia de implementação, testes e riscos proporcionais. Não exija plan.md separado fora do Strict; no Strict mantenha task.md e plan.md separados. Se o PRD não existir, consolide os requisitos funcionais no spec.md. Se uma skill externa exigir product-brief.md, adapte a entrada a partir de concepts_brief.md ou do contexto equivalente; não crie uma cópia redundante apenas para satisfazer o nome do arquivo.
- Tarefas: use sdd-tasks para decompor a spec aprovada em fatias verticais tracer bullet, com critérios rastreáveis, bloqueios explícitos, decisões compartilhadas com proprietária e ondas derivadas. Justifique prefactoring ou expandir–migrar–contrair quando necessário. Confirme a decomposição com o usuário; no Strict, G2 deve estar concluído antes dela. Pode apresentar a proposta de decomposição e o rascunho do primeiro plano elegível juntos, com aprovações explícitas distintas na mesma resposta; o plano só se torna válido após a decomposição aprovada e G3 comprovado. Se a quebra mudar, revalide o rascunho; não planeje tarefas futuras. No Standard, tasks.md é fonte de verdade das tarefas não individualizadas; no Strict, tasks.md é índice e task.md é fonte de verdade de cada tarefa. Use sdd-plan-task apenas para a próxima tarefa elegível, sem criar planos futuros vazios. Ondas não autorizam execução paralela nem substituem G3. Tracker opcional, sem ready-for-agent automático. Se a skill estiver indisponível, use o procedimento manual equivalente respeitando as mesmas regras.
- Revisão: use egm-review/egm-resolve apenas com artefatos e ambiente compatíveis; não presuma que um spec.md é aceito diretamente. Em risco rigoroso, exija revisão independente ou revisão humana explicitamente registrada. Se não for possível, mantenha o gate pendente.
- Implementação: delegue a execução de uma única tarefa/mudança elegível à sdd-implement após os gates e aprovações aplicáveis. Ela coordena TDD, simplify opcional, code-review, conferência de critérios e contratos, sincronização documental, verificação completa e entrega. Não duplique essas etapas no workflow; receba as evidências, verifique G4 e a condição de entrega antes de avançar. Se indisponível, procedimento manual equivalente somente quando autorizado. Não declare testes aprovados sem executá-los.

Se um módulo necessário não tiver ferramenta, execute o procedimento manual equivalente quando autorizado, deixando clara a diferença. Nunca simule subagentes independentes.

### Integração EGM — contrato de adaptação

- Confirme versão, nomes, permissões e parâmetros oficiais da skill instalada antes de invocar. Em Claude Code com EGM 0.1.1, prepare a chamada manual completa, substituindo os caminhos reais: `/egm:egm-brainstorm <problema>. EGM artifact directory: docs. Registre em docs/concepts_brief.md, em português brasileiro; classifique decisões abertas como produto (PRD) ou técnica (spec).` Não selecione Publish as RFC quando a fonte canônica já for o brief. Descoberta local referencia o brief ou spec da feature conforme a regra de propriedade. Verifique o arquivo produzido, não apenas o texto da resposta.
- Para revisão: `/egm:egm-review <pasta-da-feature>/spec.md Step: feature_spec. GoldfishContext: <arquivo-canônico-de-instruções>. EGM artifact directory: <pasta-da-feature>/review`. Use `Step: 7` apenas se a versão instalada declarar o modo isolado, se seus pré-requisitos forem atendidos e se risco/escopo justificarem revisão direcionada; registre a justificativa e a cobertura. Para alto risco use o modo completo compatível; não substitua estágios obrigatórios de uma chamada nativa. Não descarte relatórios, nem altere skills externas. Se outro agente/nome não oferecer a chamada, use a interface efetivamente suportada; não invente sintaxe nem adapte a API por conta própria.
- Respeite manual-only: apresente o comando completo ao usuário, indique escolhas/caminhos já aprovados e, após execução, retome automaticamente quando a sessão permitir ou peça `/sdd-workflow` para retomar. Confira os artefatos reais, versão e evidências de isolamento. Não chame uma skill manual-only por leitura indireta. Não duplique descoberta/EGM draft/spec.
- O fim do EGM ou a opção “begin implementation planning” não decide G2. Consolide `review.md` com alvo/revisão, modo, evidências de revisão independente ou humana, links para relatórios nativos, achados por ID, resolução/contestação e decisão de G2. Todo Major ou Blocker precisa de disposição registrada antes de fechar G2; não deixe Major/Blocker em aberto. Achado que afete requisito, contrato ou risco obrigatório deve ser corrigido ou refutado com evidência; não aceite por mera preferência. Nits podem ser aceitos com justificativa. Se a revisão exigida não ocorreu, G2 fica pendente. Não alegue independência sem evidência.
- Encerramento proporcional: antes de Step 7 isolado, oriente: se Major/Blocker, resolver achados; se apenas Nits ou nenhum, pausar/concluir sem iniciar Stage 8. Use os rótulos reais da interface (por exemplo Resolve findings with agent e Pause Review); não presuma encerramento automático. Se o usuário escolher outro estágio, preserve relatórios e registre o desvio, sem imputar falha à metodologia sem evidência. Um Stage 8 limpo não resolve Majors do Stage 7.
- Limites de revisão: cada execução EGM respeita seu limite nativo de re-auditoria, sem alterar a skill. O limite do projeto SDD conta execuções de revisão por gate (padrão 2, não dois resultados limpos); registre execução, modo, re-auditorias e achados em review.md. Todo achado conta, inclusive o que nasce de uma correção. Não reinicie a contagem ao trocar modo/revisor. Se a política do projeto também limitar re-auditorias internas, use apenas chamadas oficiais compatíveis; se não houver, solicite decisão humana antes da execução. O limite SDD governa o avanço. Resolva por edições pontuais, verificando cada achado aceito contra o delta. Mudanças materiais exigem reaprovação da fonte afetada. No limite, se uma correção final foi autorizada, permita uma única revisão independente focalizada do delta, sem reiniciar a rodada inteira. Se não for possível ou persistir bloqueio, pare para decisão humana registrada; não dispense requisito obrigatório nem prolongue ciclos automaticamente. A decisão pode corrigir com nova autorização de escopo, refutar com evidência, ou manter G2 bloqueado.

### Evidência de fechamento do G2

Quando a revisão for exigida, vincule em review.md (ou equivalente) a revisão efetiva do alvo revisado e do alvo final, identificáveis por revisão, diff ou hash. Para cada Major/Blocker registre ID, disposição, trecho afetado, evidência da correção ou refutação e verificador. Correção ou refutação pelo autor não é confirmação independente. Antes de declarar G2 atendido, a revisão independente compatível ou a revisão humana explícita deve confirmar os Major/Blocker resolvidos na versão final, inclusive mudanças materiais e achados de regressão. Se houver alteração material, revalide G1 e aprovações afetadas. Correções somente editoriais/Nits sem efeito semântico exigem leitura do arquivo gravado e conferência do delta, não nova rodada por rotina. Se houver dúvida sobre materialidade, trate como material. Uma revisão de outro estágio com cobertura diferente não substitui a confirmação dos achados anteriores.

Use a próxima execução permitida pelo limite SDD ou, no limite, a única checagem focalizada prevista acima. Registre quem verificou, alvo/delta, resultado e pendências; revisão humana alternativa exige decisão explícita e evidência sobre os trechos, não aprovação genérica. Se a interface não permitir nova revisão automaticamente, forneça comando manual ou alternativa humana; sem evidência, G2 permanece pendente e não decomponha tarefas Strict. Não crie novo gate nem reexecute revisão integral por uma correção editorial.

### Integração Matt e retomada

Use configuração existente de `sdd-setup`, origem/namespace confirmados e tracker canônico. Antes de cada integração Matt necessária, confira o pré-requisito real segundo a versão instalada (ver política de preparação em sdd-setup). Se o setup foi interrompido, recupere pendências pelos arquivos e pela sessão; configuração incompleta não impede etapas independentes. Não declare Matt configurado apenas por ter as skills disponíveis. Antes de TDD, code-review ou domínio dependente, retome somente a parte faltante ou registre alternativa autorizada; quando a skill aceitar entrada explícita equivalente, confirme essa capacidade e forneça as entradas reais, sem fingir setup completo. Passe à tdd seams confirmados e critérios novos/regressão; siga a skill instalada (na revisão Matt validada, Red → Green, refatoração na revisão). Teste que nasce verde é evidência de regressão, sem fabricar falha. `sdd-implement` passa ao code-review o baseline resolvível, spec canônica e escopo de arquivos do plano/tarefa, incluindo untracked e excluindo trabalho alheio. Preserve os dois eixos independentes ou declare alternativa autorizada. Não invoque Matt manual-only automaticamente. Em Claude Code, quando pertinente e disponível, indique `/setup-matt-pocock-skills` ou `/grill-with-docs` explicitamente; em outros agentes use a invocação real.

### Handoff e alterações depois de uma entrega

Ao término de cada módulo, leia resultado e gate, acione automaticamente a próxima skill própria elegível na mesma sessão (não exija nova chamada só para trocar de módulo). Pause apenas por aprovação necessária, decisão material, pré-requisito impeditivo, integração manual, entrega não autorizada ou encerramento. Não reinicie módulos já aprovados. Se a execução foi interrompida, retome pelo último gate comprovado, não por suposição.

Defeito em tarefa concluída que afete fonte compartilhada: reproduza, identifique tarefa e documento donos, efeito em critérios e consumidores. Proponha (a) exceção pequena na tarefa atual, autorizada e com atualização pontual da fonte dona, critério de regressão e registro nas tarefas afetadas; (b) reabrir a dona ou criar tarefa separada quando mudança relevante/independente; (c) aceitar risco somente se não violar requisito obrigatório. A escolha humana fica registrada. Preserve IDs, baseline e histórico de G4; revalide critérios e gates afetados por materialidade. Não marque defeito corrigido até obter evidência. Não faça alteração de contrato por decisão unilateral da consumidora.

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
- prd.md: requisitos de produto, opcional se o spec.md bastar. spec.md: requisitos verificáveis e estratégia técnica. tasks.md: tarefas rastreáveis no perfil Standard; índice, links e ordem no perfil Strict. review.md: achados, decisões e resolução, quando a revisão for acionada. Outros artefatos, como contratos, migração ou pesquisas, ficam na pasta da feature apenas quando agregarem informação distinta.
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

## 6. Perfis de execução

- Light: contexto → critérios verificáveis → plano curto → sdd-implement (código/testes e validação proporcional). Pode usar ticket existente sem criar pasta de especificação.
- Standard: discovery se necessária → PRD se necessário → spec e clarificação → tasks.md → sdd-implement (implementação incremental e validação). Acrescente domínio, roadmap, arquitetura global ou revisão quando acionados. Individualize tarefas somente quando necessário.
- Strict: contexto e discovery conforme necessidade → PRD com requisitos funcionais ou equivalente suficiente (inclusive seção de requisitos com IDs HU/RF/RN/CA na spec, quando justificado e aprovado; não duplique PRD) → spec e clarificação com riscos, testes, segurança e rollback quando aplicável → revisão independente ou humana registrada em review.md ou equivalente → decomposição em tasks.md e task.md individuais → para cada tarefa: elaborar plan.md → aprovação explícita do plano → sdd-implement (testes, revisão, verificação, sincronização, G4 e entrega) → próxima tarefa elegível. O número de aprovações depende de materialidade, não de documentos gerados. Ao final, valide a funcionalidade e atualize o roadmap/backlog se existente. Reabra a etapa anterior se encontrar inconsistência.

## 7. Gates e retomada

- G0: ponto de entrada e tipo de demanda identificados; para Brownfield, contexto afetado e comportamento atual suficientemente compreendidos, lacunas e conflitos registrados.
- G1: problema, escopo e exclusões claros; critérios de aceitação testáveis; dúvidas críticas resolvidas.
- G2: plano coerente com a especificação e princípios; riscos materiais tratados; revisão concluída quando obrigatória.
- G3: tarefas rastreáveis e verificáveis; autorização para implementar quando necessária. No perfil Strict, este gate é repetido por tarefa: dependências satisfeitas, task.md e plan.md alinhados à especificação, cobertura verificável de cada critério e contrato, sem decisões materiais abertas, plano na revisão atual explicitamente aprovado antes de codificar. A aprovação de uma tarefa não autoriza automaticamente as seguintes.
- G4: critérios atendidos, testes executados com resultados registrados; divergências e limitações declaradas; documentação afetada atualizada; no Brownfield, regressões relevantes, compatibilidade e migração verificadas quando aplicáveis. A execução da sdd-implement fornece as evidências; verificação obrigatória não executada ou bloqueio material mantém G4 pendente. Conclusão ainda depende da política de entrega.

Ao entrar ou retomar qualquer gate, confira fatos de estado nas instruções contra Git, fontes canônicas e sessão atual; não use declarações históricas como prova. Corrija instruções somente com autorização aplicável, e nunca grave status transitório novo em AGENTS.md. Ao retomar uma sessão, inspecione os artefatos e o estado do repositório para identificar o último gate comprovadamente atendido. No perfil Strict, consulte tasks.md e os task.md individuais para identificar a próxima tarefa elegível e verifique a aprovação do respectivo plan.md. Não repita entrevistas resolvidas. Se houver conflito entre código e documentos, reporte e resolva na fonte de verdade antes de continuar.

### Verificação automática versus decisão humana

| Gate | Verificação pelo agente, com evidência | Decisão humana necessária |
| --- | --- | --- |
| G0 | Contexto, risco, perfil e módulos justificados | Escopo novo ou classificação materialmente incerta |
| G1 | Critérios testáveis, IDs, contratos aplicáveis e lacunas | Aprovação explícita dos requisitos/design quando exigida pelo perfil; agrupe PRD/equivalente, spec e seams se todos estiverem apresentados |
| G2 | Revisão exigida, resolução de achados e impacto | Revisão humana alternativa, decisão material ou contestação relevante; conclusão automática somente com evidências e sem bloqueio |
| G3 | Dependências, plano e revisão atual, critérios e contratos | Aprovação explícita por tarefa no Strict; agrupe com decomposição se elegível |
| G4 | Testes, critérios, revisão, sincronização e entrega | Somente evidência humana prevista, decisão material ou ação de entrega não autorizada |

Correção editorial ou de clareza sem alteração semântica preserva aprovação; registre delta e verificação pertinente. Mudança material de requisito, contrato, arquitetura, escopo, critério, estratégia de verificação ou risco invalida somente as aprovações afetadas. Não presuma aprovação; ao agrupar, apresente cada decisão e versão de artefato e registre individualmente sua autorização explícita. Autorização condicional só vale se as condições forem comprovadas e não houver outra mudança material. G4 não é uma aprovação humana automática obrigatória. Política opcional de commits locais por feature exige autorização explícita para a feature identificada; padrão desligado. Registre em `tasks.md` da feature ID, escopo/arquivos ou limites, data, evidência da autorização e eventual revogação. AGENTS.md apenas habilita a política, não autoriza uma feature. Só execute commit após G4 da tarefa, dentro do registro vigente; sem registro válido, peça autorização específica. Não crie índice de tarefas só para autorizar commit em Light; nesse caso, use autorização específica por commit. Push, publicação de PR e merge sempre dependem de autorização específica. A autorização Git não autoriza G3 de outra tarefa. Respostas genéricas como `continue`, `prosseguir`, `ok` ou silêncio não autorizam commit, stage, push, PR ou merge. Confirme a ação nomeada e o escopo: por exemplo, “Autorizo o commit local da F002 com os arquivos apresentados, sem push”. Uma autorização anterior específica e vigente continua válida dentro do seu escopo; não pergunte novamente. Não transforme permissão de implementação em permissão Git. Antes de pedir autorização, confira a lista real de arquivos e o diff; se o escopo material mudar, peça nova autorização.

## 8. Encerramento

Informe o que mudou, quais critérios e testes foram verificados, o que não pôde ser verificado, decisões pendentes e próximos passos concretos. Não marque trabalho incompleto como finalizado.

## Instalação e compatibilidade

A instalação é responsabilidade de install.sh, não desta skill. EGM em Claude Code deve utilizar o plugin nativo. No OpenCode, a configuração experimental do EGM é separada e não comprova isolamento; não declare o módulo disponível fora da sessão compatível nem simule revisores. Os sete módulos próprios sdd-hld, sdd-lld, sdd-roadmap, sdd-prd, sdd-spec, sdd-tasks e sdd-plan-task substituem sdd-design; sdd-implement coordena a execução. São inspirados na Full Cycle, não cópias das skills oficiais.
