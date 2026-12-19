---
name: sdd-workflow
description: >-
  Orquestra um processo modular de Spec-Driven Development para projetos novos
  (Greenfield) e existentes (Brownfield), funcionalidades, refatorações, correções
  e modernizações. Entrada de toda demanda de mudança, inclusive correções pequenas,
  testes, refatorações e retomadas: invoque antes de editar, mesmo sem pedido explícito
  de SDD, em projeto que o adota. Seleciona etapas e skills por risco; não se aplica a
  consultas somente leitura nem ao setup solicitado.
---

<!-- Modular SDD release: 0.7.20 -->

# Modular SDD — v0.7.20

## Objetivo

Conduzir mudanças de software com especificações proporcionais ao risco, sem impor linguagem, arquitetura, metodologia externa ou documentos redundantes. Trabalhe em português por padrão, respeitando o idioma e as convenções do repositório.

## Regras

- Leia AGENTS.md, README, documentação, código relevante e configuração disponível antes de propor mudanças. Não sobrescreva decisões existentes silenciosamente.
- Priorize KISS, YAGNI, entregas incrementais, critérios de aceitação verificáveis e segurança.
- Aproveite Ponytail e outras instruções de simplificação compatíveis quando presentes na sessão, inclusive por hook: reduza abstrações, dependências, código e documentação desnecessários. Simplifique a solução, não os controles obrigatórios do SDD. Preserve critérios, gates, autorizações, Docker, testes e revisão aplicável. Não instale, reinvoque ou desative integrações automaticamente; ausência de Ponytail não bloqueia o fluxo.
- Separe fatos, hipóteses, decisões e perguntas abertas. Não invente requisitos nem métricas.
- Cada informação tem uma fonte de verdade. Referencie documentos existentes em vez de copiá-los.
- Use perguntas apenas para decisões materiais que não possam ser resolvidas com as fontes disponíveis. Faça uma pergunta por vez em entrevista; agrupe confirmações relacionadas quando a descoberta já terminou, sem presumir aprovação.
- Não implemente código antes de alinhar escopo, critérios de aceitação e plano proporcional. Solicite aprovação explícita para escopo/arquitetura novos e mudanças de alto risco. Não trate silêncio como aprovação.
- Não crie arquivos vazios ou etapas cerimoniais. Respeite o layout existente.

### Entrada mínima e autonomia

O usuário descreve o objetivo, os requisitos e restrições de produto; não precisa repetir Docker, layout, gates, documentos, testes, Git ou integrações. Recupere essas políticas das fontes canônicas e desta skill. Identifique conflitos e pergunte somente decisões materiais faltantes. Não transforme uma decisão técnica reversível e dentro do escopo em nova aprovação de rotina. No Light, requisitos explícitos e critérios diretamente derivados, com plano curto sem decisão material nova, podem ser registrados como autorização de escopo da demanda; indique a evidência real, não invente aprovação dos seams nem de ações Git. Se a skill externa exigir confirmação específica, respeite-a. Não dispense aprovação obrigatória de Standard/Strict ou de mudança material. Log de validação da metodologia só quando solicitado, sem virar artefato obrigatório.

### Aprovações sem repetição

Conclua G0 (incluindo análise Brownfield) e invoque a skill dona antes de apresentar o artefato de G1. Para PRD/spec canônica nova Standard/Strict, confira a estrutura antes de pedir G1. No Strict, execute G2 após G1 e antes de elaborar tarefas/plano; não transforme a revisão independente em mera aprovação do usuário. Quando as propostas estiverem prontas e verificadas, agrupe decomposição (se necessária) e autorização do primeiro plano elegível na mesma pergunta, com decisões explícitas e pré-requisitos em ordem. No Strict, o plan.md da revisão apresentada deve existir antes de pedir aprovação. Tarefa única não exige aprovação separada da decomposição. Após G3, invoque sdd-implement e execute autonomamente o escopo aprovado; peça nova decisão apenas por mudança material, bloqueio real ou ação Git ainda não autorizada. Não repita confirmação de seam, plano ou commit já autorizado. Permissão de ferramenta do agente e aprovação de negócio são controles distintos. Revisão independente obrigatória integra a execução autorizada: invoque-a conforme a política confirmada e a interface; não aguarde pedido separado de revisão. Se a ferramenta exigir autorização específica ou a política não permitir delegar, solicite a ação necessária sem dispensar o gate.

### Consulta técnica e idioma

Use o idioma confirmado no arquivo canônico em mensagens, perguntas, relatórios e documentação nova; preserve código, identificadores, mensagens de ferramentas e citações no original. Português por padrão. Consulte fontes proporcionais à dúvida e à versão instalada: Context7 se disponível (prefira a instância autenticada configurada pelo usuário e identificável na sessão, não o conector da conta por padrão), documentação oficial, repositório oficial da revisão pertinente, código-fonte instalado e teste isolado quando necessário. Use nome/namespace real exposto pelo agente, sem presumir autenticação por nome ou ler credenciais. Se houver duplicidade ambígua, respeite preferência confirmada; sem identificação segura use fonte oficial. Após erro de cota/autenticação, não repita chamadas à instância falha durante a sessão, salvo mudança de configuração confirmada; outra instância identificada e não falha pode ser usada. Não altere MCPs, não solicite chaves e não force consulta quando a fonte local já resolve a dúvida. Fonte indisponível (inclusive cota) não prova incompatibilidade: registre limitação, use alternativa confiável sem repetir chamadas falhas; não alegue ter consultado fonte inacessível. Bloqueie apenas a decisão que não puder ser confirmada com segurança. Sondagens de runtime continuam em containers.

## 0. Configuração do projeto

Leia a configuração Modular SDD no arquivo canônico de instruções (AGENTS.md, CLAUDE.md ou equivalente existente) e referências de integração. Respeite o perfil fixo ou a seleção por risco confirmados, elevando quando necessário sem rebaixar Strict, além dos caminhos e políticas de entrega. A preparação integrada é responsabilidade de `sdd-setup`; não repita setup válido. Se o usuário pedir setup ou houver falta/conflito material de configuração, recomende `sdd-setup`; só execute mudanças de configuração mediante aprovação. Para uma demanda simples com contexto suficiente, não torne o setup pré-condição burocrática. Sem configuração de uma integração necessária, declare a pendência e use alternativa autorizada conforme os gates; nunca simule disponibilidade. Não crie configuração duplicada nem contorne invocação manual de setup externo; encaminhe ao sdd-setup, que pode aplicar seu adaptador nativo Matt aprovado sem invocar upstream. Instalação com --no-egm/--no-matt/--no-untangle não remove dependências já instaladas nem libera gates. Ao usar Matt, forneça a spec canônica e respeite confirmação de seams e baseline de revisão; ausência de integração deve ser tratada explicitamente. Use `sdd-doctor` quando houver falha, dúvida de disponibilidade ou diagnóstico solicitado; não torne o diagnóstico obrigatório a cada tarefa. O relatório de instalação não comprova execução real nem aprova gates. Após instalação/atualização ou quando a demanda exige release específico, confirme a versão e origem efetivamente carregadas, não apenas VERSION no disco. Se não verificável, declare a incerteza; se houver divergência material, pause e oriente recarregar/reiniciar quando necessário, sem instalar automaticamente. Não repita diagnóstico de versão a cada tarefa sem motivo.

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

Antes de fechar G0, execute a análise estrutural obrigatória de `references/analise-estrutural.md`, preferindo untangle-codebase quando compatível e disponível. Reutilize achados atuais; diagnóstico sem escrita, refatoração somente autorizada.

- Comece em modo de inspeção: leia instruções locais, documentação, estrutura, manifests, dependências, configuração, testes, contratos, migrations e código da área afetada. Consulte histórico do Git quando útil. Não exponha segredos; não execute operações destrutivas ou altere arquivos nessa etapa.
- Identifique arquitetura real, convenções, limites, dependências, invariantes, contratos públicos, comportamento atual e cobertura de testes relevante. Registre evidências por caminho/símbolo e separe lacunas de hipóteses. Não presuma que a documentação ou o código isoladamente expressem a intenção do negócio.
- Reaproveite tickets, especificações, README, ADRs e outros artefatos existentes. Não reinicie a descoberta global, não imponha uma nova arquitetura e não reescreva documentação que já atende à necessidade.
- Acione Bootstrap apenas se faltar contexto relevante. Prefira egm-bootstrap quando disponível e compatível; a skill cria/atualiza READMEs EGM. Delimite a área, apresente a proposta de documentação e obtenha autorização para escrevê-la; não gere READMEs indiscriminadamente. Se ausente, faça levantamento manual focalizado, com limitações explícitas.
- Acione Discovery apenas para problema, valor ou escopo novos/incertos. Para divergências materiais, compare código, testes, contratos e documentos; use egm-drift-report quando compatível e útil. Não confunda comportamento observado com comportamento desejado. Resolva conflitos materiais com o usuário antes de modificar a fonte de verdade.
- Especifique o delta: comportamento atual, comportamento desejado, itens preservados, critérios de aceitação, componentes afetados, compatibilidade, testes de regressão e migração/rollback quando aplicáveis. Preserve interfaces públicas e decisões existentes salvo mudança aprovada.
- Antes de alterar comportamento crítico, estabeleça uma linha de base com testes existentes ou testes de caracterização quando viáveis. Se não puder executar testes, registre o impedimento. Não reverta alterações do usuário nem faça refatorações fora do escopo.

## 2. Classifique a demanda

Identifique tipo e área afetada (projeto novo, funcionalidade, correção, refatoração, modernização ou arquitetura). Correção: reprodução e regressão; refatoração: comportamento preservado; modernização: compatibilidade, migração e rollback pertinentes.

No G0, avalie duas dimensões independentes, sem criar subperfis:

- **Abrangência:** mudança localizada, funcionalidade ou produto com múltiplas funcionalidades. Identifique o produto e suas capacidades antes de decompor em tarefas. Se houver várias entregas independentes ou contratos compartilhados, avalie a decomposição e o roadmap antes de dispensar módulos; HLD/LLD somente para decisões compartilhadas distintas. Não trate um produto inteiro como uma tarefa Light. Reutilize brief/roadmap existentes; não crie Product Brief paralelo ao Concepts Brief.
- **Risco da mudança:** Light para alteração localizada, clara, reversível e de baixo impacto; Standard para novo comportamento relevante, regras de domínio, componentes ou integrações com impacto relevante; Strict para dinheiro, autenticação/autorização, dados sensíveis, migração destrutiva, contratos públicos, alta disponibilidade, mudança irreversível ou grande impacto operacional. Tamanho, número de funcionalidades/tarefas ou abrangência isoladamente não elevam o risco nem justificam rebaixamento. Uma correção financeira de duas linhas continua Strict; um produto de baixo risco pode exigir roadmap e arquitetura proporcionais, com perfil avaliado por mudança.

Respeite o perfil fixo e seus mínimos; eleve em caso de risco material incerto até esclarecê-lo, nunca rebaixe Strict para simplificar. Registre G0 brevemente na spec ou fonte existente: tipo/área, abrangência, perfil e razão, módulos necessários/dispensados com motivo. Mostre ao usuário e confirme apenas escopo novo ou decisão material não resolvida. Reavalie quando houver mudança material de risco ou abrangência.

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

Descubra somente as capacidades necessárias à etapa e os comandos realmente disponíveis na sessão. Prefira integrações externas compatíveis a reimplementações; a capacidade obrigatória não torna a dependência obrigatória. Use fallback mínimo autorizado quando indisponível, preservando independência real ou revisão humana quando exigida. Leia apenas referências pertinentes; não invente chamadas, não instale dependências sem autorização e não afirme ter executado uma skill indisponível. Políticas de escopo, aprovação, Git, Docker e segurança do SDD prevalecem; se a integração não puder respeitá-las, não a execute.

- Contexto: preferir egm-bootstrap para documentação de código existente quando necessário e com suporte a seus agentes; egm-drift-report para divergências relevantes quando houver artefatos compatíveis. Não execute varredura global por padrão.
- Discovery: preferir egm-brainstorm. Para EGM 0.1.1 em Claude Code, confirme os parâmetros da versão instalada. Se exigir invocação manual, forneça `/egm:egm-brainstorm <problema>. EGM artifact directory: docs. Registre em docs/concepts_brief.md no idioma confirmado; classifique decisões abertas como produto (PRD) ou técnica (spec).` Use o caminho real do brief, não selecione Publish as RFC quando o brief for canônico e confira o artefato gravado. Descoberta local registra no PRD/spec. Se não houver suporte aos subagentes independentes exigidos pelo EGM, informe o bloqueio e ofereça descoberta simples, sem chamá-la de revisão EGM.
- Domínio: preferir as primitivas grilling e domain-modeling, respeitando as restrições de invocação da versão instalada; grill-with-docs pode exigir invocação explícita pelo usuário. Encaminhe a configuração inicial ou incompatível para sdd-setup, que reutiliza configuração válida, delega à oficial se invocável ou aplica o adaptador nativo aprovado quando manual-only, preservando os caminhos desta metodologia.
- Arquitetura e requisitos: invoque efetivamente sdd-hld para HLD, sdd-lld para LLD e ADRs, sdd-roadmap para roadmap, sdd-prd para PRD e sdd-spec para especificação técnica. Carregue apenas a skill pertinente; ler seu arquivo pelo shell não equivale a invocá-la. Confira disponibilidade real e declare fallback quando necessário.
- HLD/LLD: use criar, atualizar pontualmente ou revisar somente a pedido explícito. Registre decisões compartilhadas na fonte dona, sem duplicar design da feature; não altere código fora da tarefa. Revalide mudanças materiais; revisão editorial não substitui G2. Confira sincronização no G4.
- PRD/spec: use as skills donas para requisitos e design; sem PRD, a spec possui os critérios. Não reinicie descoberta. Agrupe rascunhos e aprovação explícita dos requisitos, spec e seams quando completos; confirme conflitos de critérios entre features e contratos compartilhados antes de G1. Sem resolução material, mantenha G1 pendente. PRD pronto não encerra G1; `Spec pronta` exige G1, não comprova G2/G3. Atualize roadmap existente via sdd-roadmap. No Strict, G2 precede a decomposição. A revisão interna da spec não substitui G2. Se uma skill externa exigir product-brief.md, forneça concepts_brief.md ou contexto equivalente sem duplicá-lo.
- Tarefas/plano: use sdd-tasks e sdd-plan-task conforme seus contratos de fatias verticais, fontes, dependências e critérios. Confirme decomposição; pode agrupá-la com rascunho do primeiro plano elegível, com aprovações explícitas distintas na mesma resposta. O plano só é válido após aprovação da quebra e G3 aplicável; revalide se ela mudar. Não planeje tarefas futuras. Não exija plan.md separado fora do Strict; preserve task.md e plan.md separados no Strict. Ondas não autorizam paralelismo. Tracker opcional, sem ready-for-agent automático. Se uma skill estiver indisponível, procedimento manual equivalente respeita as mesmas regras.
- Revisão: use egm-review/egm-resolve apenas com artefatos e ambiente compatíveis; não presuma que um spec.md é aceito diretamente. Em risco rigoroso, exija revisão independente ou revisão humana explicitamente registrada. Se não for possível, mantenha o gate pendente.
- Implementação: delegue a execução de uma única tarefa/mudança elegível à sdd-implement após os gates e aprovações aplicáveis. Ela coordena TDD, simplify opcional, code-review, conferência de critérios e contratos, sincronização documental, verificação completa e entrega. Invoque efetivamente `sdd-implement` antes da primeira alteração de implementação, inclusive bootstrap/scaffold, em todos os perfis. Não execute diretamente essas etapas no workflow nem confunda citar a skill com invocá-la; receba as evidências, verifique G4 e a condição de entrega antes de avançar. Se indisponível, procedimento manual equivalente somente quando autorizado. Não declare testes aprovados sem executá-los.

Confirme capacidade por finalidade na etapa que a usa: origem/versão carregada, interface e permissões necessárias, e execução observada (ou pendência). Reutilize a confirmação na mesma sessão enquanto a configuração e o contrato não mudarem; não execute doctor, setup, consultas pagas ou sondagens repetidas por rotina. Instalação e leitura não comprovam execução. Se a interface estiver indisponível, ofereça uma única alternativa compatível e autorizada para a capacidade afetada, sem rebaixar risco nem simular subagentes independentes. Quando o pedido natural não acionar o workflow, oriente a entrada explícita suportada pelo agente (`/sdd-workflow` em Claude Code, se exposta); ela não constitui enforcement nem aprovação.

### Revisão independente

Quando G2 for aplicável, leia `references/revisao.md` e execute o caminho compatível automaticamente até uma decisão humana necessária. G2 não é conclusão do EGM: exige confirmação independente de Major/Blocker no alvo final, G1 vigente e evidências consolidadas no único `review.md`.

### Integração Matt e retomada

Use configuração existente de `sdd-setup`, origem/namespace confirmados e tracker canônico. Antes de cada integração Matt necessária, confira o pré-requisito real segundo a versão instalada (ver política de preparação em sdd-setup). Se o setup foi interrompido, recupere pendências pelos arquivos e pela sessão; configuração incompleta não impede etapas independentes. Não declare Matt configurado apenas por ter as skills disponíveis. Antes de TDD, code-review ou domínio dependente, retome somente a parte faltante ou registre alternativa autorizada; quando a skill aceitar entrada explícita equivalente, confirme essa capacidade e forneça as entradas reais, sem fingir setup completo. Passe à tdd seams confirmados e critérios novos/regressão; siga a skill instalada (na revisão Matt validada, Red → Green, refatoração na revisão). Teste que nasce verde é evidência de regressão, sem fabricar falha. `sdd-implement` passa ao code-review o baseline resolvível, spec canônica e escopo de arquivos do plano/tarefa, incluindo untracked e excluindo trabalho alheio. Preserve os dois eixos independentes ou declare alternativa autorizada. Não invoque Matt manual-only automaticamente. Para configuração, retome sdd-setup e sua rota nativa quando aplicável; `/setup-matt-pocock-skills` é exceção quando escolhida ou necessária. Para `/grill-with-docs`, respeite a invocação explícita quando exigida.

### Handoff e retomada

Após cada módulo, acione automaticamente a próxima skill própria elegível na mesma sessão; após G4 e entrega exigida, prepare o plano da próxima tarefa elegível, não a implemente antes de G3 aplicável. Respeite dependências e prioridade aprovadas; ondas não autorizam paralelismo. Pause apenas por aprovação necessária, decisão material, pré-requisito impeditivo, integração manual, entrega não autorizada ou encerramento.

Defeito em tarefa concluída que afete fonte compartilhada: reproduza, identifique tarefa e documento donos, efeito em critérios e consumidores. Proponha (a) exceção pequena na tarefa atual, autorizada e com atualização pontual da fonte dona, critério de regressão e registro nas tarefas afetadas; (b) reabrir a dona ou criar tarefa separada quando mudança relevante/independente; (c) aceitar risco somente se não violar requisito obrigatório. A escolha humana fica registrada. Preserve IDs, baseline e histórico de G4; revalide critérios e gates afetados por materialidade. Não marque defeito corrigido até obter evidência. Não faça alteração de contrato por decisão unilateral da consumidora.

## 5. Estrutura de documentação

Leia `references/artefatos.md` somente para criar, localizar ou atualizar artefatos e planejar tarefas individualizadas. Antes de fechar a decomposição/G3, execute a conferência estrutural aplicável de `references/validacao-estrutural.md`; resultado mecânico não substitui aprovação nem revisão. Para propostas ainda não gravadas, confira em memória ou cópia temporária autorizada, sem criar documentos canônicos antes da aprovação. Preserve caminhos existentes e uma fonte canônica por informação. Nunca crie documentos vazios; use apenas os necessários ao perfil. `review.md` é o único artefato permanente de revisão por feature revisada.

## 6. Perfis de execução

- Light: contexto → critérios verificáveis → plano curto → sdd-implement (código/testes e validação proporcional). Antes de codificar, apresente critérios, arquivos/componentes previstos, passos e verificações; o pedido explícito pode autorizar o escopo conforme Entrada mínima e autonomia. Use ticket existente ou registro no chat, sem criar pasta de especificação. Dispensa de revisão independente de design não dispensa revisão de código aplicável.
- Standard: discovery se necessária → PRD se necessário → spec e clarificação → tasks.md → sdd-implement (implementação incremental e validação). Acrescente domínio, roadmap, arquitetura global ou revisão quando acionados. Individualize tarefas somente quando necessário.
- Strict: contexto e discovery conforme necessidade → PRD com requisitos funcionais ou equivalente suficiente (inclusive seção de requisitos com IDs HU/RF/RN/CA na spec, quando justificado e aprovado; não duplique PRD) → spec e clarificação com riscos, testes, segurança e rollback quando aplicável → revisão independente ou humana registrada em review.md ou equivalente → decomposição em tasks.md e task.md individuais → para cada tarefa: elaborar plan.md → aprovação explícita do plano → sdd-implement (testes, revisão, verificação, sincronização, G4 e entrega) → próxima tarefa elegível. O número de aprovações depende de materialidade, não de documentos gerados. Ao final, valide a funcionalidade e atualize o roadmap/backlog se existente. Reabra a etapa anterior se encontrar inconsistência.

## 7. Gates, aprovações e retomada

| Gate | Evidência necessária | Decisão humana necessária |
| --- | --- | --- |
| G0 | Contexto, tipo, abrangência, risco e módulos justificados; Brownfield com análise estrutural registrada, comportamento atual compreendido e lacunas identificadas | Escopo novo ou classificação materialmente incerta |
| G1 | Problema, escopo, exclusões, CA testáveis, IDs e contratos coerentes; dúvidas críticas resolvidas | Aprovação explícita dos requisitos/design quando exigida pelo perfil; PRD/equivalente, spec e seams podem ser agrupados |
| G2 | Design coerente com princípios, riscos materiais tratados, revisão exigida e achados resolvidos no alvo final; G2 obrigatório e vigente antes da decomposição Strict | Revisão humana alternativa, decisão material ou contestação relevante; sem bloqueio e com evidências, conclusão automática |
| G3 | Tarefas rastreáveis, dependências satisfeitas, critérios/contratos cobertos e sem decisões materiais abertas; no Strict, task.md e plan.md alinhados à spec, plano na revisão atual explicitamente aprovado antes de codificar | Aprovação da decomposição, autorização para implementar quando necessária e, no Strict, aprovação explícita por tarefa; não autoriza tarefas seguintes |
| G4 | Evidências de sdd-implement: CA, testes, revisão final, documentos sincronizados; Brownfield com regressões, compatibilidade e migração pertinentes; divergências/limites declarados, sem bloqueio ou verificação obrigatória pendente. Conclusão depende da condição de entrega | Evidência humana prevista, decisão material ou ação de entrega ainda não autorizada; não exige aprovação humana de rotina |

### Agrupamento e validade

Quando todas as propostas estiverem completas, uma resposta pode aprovar várias decisões identificadas: apresente cada decisão, fonte e revisão, e registre a autorização de cada uma no artefato dono. Por exemplo, G1: requisitos + spec + seams; após G1 e G2 aplicável: decomposição + primeiro plano condicional. Valide as dependências em ordem: aprovação parcial não libera decisão omitida; plano condicional só vale com a quebra aprovada e os demais pré-requisitos satisfeitos, sem mudança material. Não agrupe uma decisão ainda não elaborada nem peça nova confirmação de autorização vigente. Correção editorial sem efeito semântico preserva aprovação, com delta conferido; mudança material de requisito, contrato, arquitetura, escopo, CA, estratégia de verificação ou risco invalida somente as aprovações afetadas. Na dúvida, trate como material. Preserve as exigências de cada perfil e das skills externas.

### Retomada

Na entrada ou retomada (interrupção, compactação, falha), confira fontes canônicas, Git quando houver, aprovações da revisão atual, diff e evidências; use tasks.md e task.md individuais no Strict. Derive o último gate comprovado; não repita módulos válidos nem entrevistas resolvidas. Resolva conflitos na fonte dona antes de avançar. Corrija instruções só com autorização, sem estado transitório em AGENTS.md. Se houver journal, use report do verificador instalado quando disponível para localizar pendências; CONSISTENTE_SEM_CLOSE não significa aprovação, ATENDIDO_HISTORICO não valida o alvo atual. O resumo não substitui decisão, revisão ou check atual. Não prometa execução em segundo plano.

### Autorização Git (separada)

O preflight experimental é opt-in, descrito em `references/preflight-experimental.md`; não é uma autorização nem uma fronteira de escrita. Não o imponha por rotina, nem crie recibos em nome do humano para contornar aprovações.

Política opcional de commits locais por feature exige autorização explícita para a feature identificada; padrão desligado. Registre em `tasks.md` da feature ID, escopo/arquivos ou limites, data, evidência da autorização e eventual revogação. AGENTS.md apenas habilita a política, não autoriza uma feature. Só execute commit após G4 da tarefa, dentro do registro vigente; sem registro válido, peça autorização específica. Não crie índice de tarefas só para autorizar commit em Light; nesse caso, use autorização específica por commit. Push, publicação de PR e merge sempre dependem de autorização específica. A autorização Git não autoriza G3 de outra tarefa. Respostas genéricas como `continue`, `prosseguir`, `ok` ou silêncio não autorizam commit, stage, push, PR ou merge. Confirme a ação nomeada e o escopo: por exemplo, “Autorizo o commit local da F002 com os arquivos apresentados, sem push”. Uma autorização anterior específica e vigente continua válida dentro do seu escopo; não pergunte novamente. Não transforme permissão de implementação em permissão Git. Antes de pedir autorização, confira a lista real de arquivos e o diff; se o escopo material mudar, peça nova autorização.

## 8. Encerramento

Receba o handoff de sdd-implement na mesma sessão (sem reiniciar G0–G3); confira journal, logs, critérios, TDD, revisão final, bootstrap aplicável e verificação completa. Execute o check em modo journal, não JSON retrospectivo. Confronte referências e resultados reais, fingerprint da revisão/verificação e alvo atual; check não comprova independência. No modo reviewer-verdicts, consulte report e confronte review.rounds com os pareceres originais: inclua no handoff e resumo final cada rodada BLOCKED, resolução e nova rodada PASS, sem omitir histórico. Se houver divergência, mantenha G4 pendente até esclarecer. Registre conferência distinta no workflow, mesmo contexto, sem reiniciar gates. Registre decisão explícita pelo comando close do verificador instalado (veja handoff e evidencias.md da sdd-implement): G4 ATENDIDO somente com evidências válidas, G4 PENDENTE se faltar prova/etapa, G4 BLOQUEADO se houver impedimento material. Alternativa manual só com autorização explícita informada e evidência equivalente; registre close-manual com referência à autorização, provas e limitações quando journal disponível (check não zero), senão no registro canônico. Não recomende exceção só para contornar erro de registro; não simule journal. Retome somente a etapa faltante; não reconstrua Red, aprovação ou revisão retroativamente. Sem G4 ATENDIDO, não solicite commit nem avance. Para status/evidências canônicos posteriores, capture snapshot no close, confira o delta, use record-delivery e check atual antes de Git ou próxima tarefa. Preserve journal/logs/pareceres em diretório privado persistente; check --historical confirma somente fechamento anterior, não elegibilidade do alvo atual. Não reconstrua snapshots de journals antigos; confira baseline e delta real antes de retomar.

Informe mudanças relevantes, critérios/testes verificados, limitações, decisões pendentes e próxima ação. Confronte afirmações com evidências (incluindo rotas implícitas e testes relevantes); informe métricas reais quando disponíveis, sem estimar tokens. Referencie artefatos em vez de reproduzi-los, salvo pedido do usuário. Não marque trabalho incompleto como finalizado. Sem evidência da execução de `sdd-implement` (ou fallback autorizado) e de G4, informe implementação realizada e validação pendente, nunca conclusão.

## Instalação e compatibilidade

A instalação é responsabilidade de install.sh, não desta skill. EGM em Claude Code deve utilizar o plugin nativo. No OpenCode, a configuração experimental do EGM é separada e não comprova isolamento; não declare o módulo disponível fora da sessão compatível nem simule revisores. Os sete módulos próprios sdd-hld, sdd-lld, sdd-roadmap, sdd-prd, sdd-spec, sdd-tasks e sdd-plan-task substituem sdd-design; sdd-implement coordena a execução. São inspirados na Full Cycle, não cópias das skills oficiais.
