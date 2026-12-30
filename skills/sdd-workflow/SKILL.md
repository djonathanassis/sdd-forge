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

<!-- Modular SDD release: 0.7.23 -->

# Modular SDD — v0.7.23

## Objetivo

Conduzir mudanças de software com especificação proporcional ao risco, sem impor linguagem, arquitetura, metodologia externa ou documentos redundantes. Cada etapa tem uma skill dona: este arquivo decide a rota e os gates, e não repete o contrato delas.

## Regras

- Leia AGENTS.md, README, documentação, código relevante e configuração antes de propor mudanças. Não sobrescreva decisões existentes silenciosamente.
- Priorize KISS, YAGNI, entregas incrementais, critérios verificáveis e segurança. Não crie arquivos vazios ou etapas cerimoniais. Cada informação tem uma fonte de verdade: referencie em vez de copiar.
- Separe fatos, hipóteses, decisões e perguntas abertas. Não invente requisitos, métricas, execução de skill, aprovação nem evidência.
- Não implemente código antes de alinhar escopo, critérios de aceitação e plano proporcional. Escopo ou arquitetura novos e mudanças de alto risco exigem aprovação explícita; silêncio não é aprovação.
- Pergunte só decisões materiais que as fontes não resolvem: na entrevista nativa, uma por vez; com skill externa, respeite as rodadas dela. Reaproveite respostas e agrupe confirmações relacionadas.
- Na instalação completa, Ponytail é obrigatório para implementação e untangle-codebase para refatoração estrutural Brownfield autorizada; a execução segue o contrato de sdd-implement. Em core-only explicitamente escolhido, essas skills não são exigidas. Simplifique a solução, não os controles obrigatórios do SDD.
- Não instale, habilite ou configure ferramentas sem autorização, nem contorne restrições de invocação.

### Entrada mínima e autonomia

O usuário descreve objetivo, requisitos e restrições; não precisa repetir Docker, layout, gates, documentos, testes, Git ou integrações: recupere essas políticas das fontes canônicas. Decisão técnica reversível e dentro do escopo não vira aprovação de rotina. No Light, requisitos explícitos e critérios diretamente derivados, com plano curto sem decisão material nova, valem como autorização de escopo: indique a evidência real, não invente aprovação dos seams nem de ações Git. Não dispense aprovação obrigatória de Standard/Strict ou de mudança material. Log de validação da metodologia só quando solicitado.

### Aprovações sem repetição

- Conclua G0 (com a análise Brownfield) e invoque a skill dona antes de apresentar o artefato de G1. PRD/spec canônica nova em Standard/Strict: confira a estrutura antes de pedir G1.
- No Strict, G2 vem depois de G1 e antes de elaborar tarefas e plano; aprovação do usuário não substitui a revisão independente. O plan.md da revisão apresentada deve existir antes de pedir aprovação.
- Agrupe na mesma pergunta as decisões prontas e verificadas, como decomposição e primeiro plano elegível. Tarefa única não exige aprovação separada da decomposição.
- Após G3, invoque sdd-implement e execute o escopo aprovado com autonomia; a revisão independente obrigatória já faz parte dele. Peça nova decisão só por mudança material, bloqueio real, ação Git ainda não autorizada ou restrição concreta da ferramenta. Não repita confirmação de seam, plano ou commit já autorizado.
- Permissão de ferramenta do agente e aprovação de negócio são controles distintos.

### Consulta técnica e idioma

Use o idioma confirmado no arquivo canônico (português por padrão); preserve código, identificadores, mensagens de ferramentas e citações no original.

Consulte fontes conforme a dúvida e a versão instalada, só quando a fonte local não a resolve: Context7 se disponível (prefira a instância autenticada configurada pelo usuário e identificável na sessão; em duplicidade ambígua, use a fonte oficial), documentação e repositório oficiais, código instalado e teste isolado. Não leia credenciais, não altere MCPs nem solicite chaves. Após erro de cota ou autenticação, não repita chamadas àquela instância na sessão; outra instância identificada pode ser usada. Fonte indisponível não prova incompatibilidade: registre a limitação, não alegue tê-la consultado, use alternativa confiável e bloqueie apenas a decisão que não puder ser confirmada.

## 0. Configuração do projeto

Leia a configuração Modular SDD no arquivo canônico de instruções (AGENTS.md, CLAUDE.md ou equivalente): perfil fixo ou por risco, modo de integrações, caminhos e política de entrega. Preparação é de `sdd-setup`: não repita setup válido, recomende-o em falta ou conflito material e só altere configuração com aprovação. Demanda simples com contexto suficiente não depende de setup. Integração necessária sem configuração fica declarada como pendência ou segue alternativa autorizada; excluí-la na instalação não muda o modo do projeto nem libera gates.

Use `sdd-doctor` em falha, dúvida de disponibilidade ou pedido de diagnóstico, não a cada tarefa. Após instalação ou atualização, ou quando a demanda exige um release, confirme a versão e origem efetivamente carregadas, não apenas VERSION no disco; se não verificável, declare; se divergente, pause e oriente recarregar.

### Ambiente obrigatório (todos os perfis)

Docker e Docker Compose são a política de desenvolvimento; os detalhes são de `sdd-setup` (configuração) e `sdd-implement` (execução).

- Leia o ambiente real no G0. Configuração ausente ou incompatível vai ao setup; infraestrutura necessária vira tarefa aprovada, sem novo gate nem HLD/LLD só por usar Docker.
- Greenfield: aplicação única na raiz; monorepo para Full Stack com aplicações independentes ou serviços relacionados, em que `docker-compose.yml` raiz agrega os locais por `include`. Brownfield: preserve layout e nomes Compose existentes; migração só planejada e explícita. Sem frontend vazio, microserviços ou infraestrutura supérflua.
- Registre requisitos de ambiente e critérios verificáveis no G1. O bootstrap containerizado, inclusive geradores e sondagens de runtime, faz parte da primeira tarefa autorizada.
- Runtime da aplicação nunca roda no host. Sem Compose, daemon ou contexto autorizado, bloqueie só o trabalho dependente; descoberta, documentação e planejamento seguem.
- G4 exige verificações reais nos containers. Baseline histórica do host não comprova G4. Migração e infraestrutura são testadas em cópia ou projeto Compose isolado, nunca nos volumes do projeto original.

## 1. Identifique o ponto de entrada

Antes de classificar contexto ou perfil, procure trabalho em andamento: `active --root .` do verificador da `sdd-implement` (comando no preflight dela). Havendo journal, siga **Retomada**.

Classifique o contexto pela área afetada, não pela idade do repositório: módulo novo em produto existente é Brownfield com descoberta local.

### Greenfield — projeto novo

- Confirme o que já existe no diretório e preserve arquivos e trabalho do usuário.
- Produto novo, mesmo com um único MVP: Discovery conforme `references/descoberta.md`, salvo brief equivalente aprovado → arquitetura compartilhada conforme `references/arquitetura.md` → sdd-roadmap obrigatoriamente → primeira spec. Entregue uma fatia verificável de cada vez.
- Demanda realmente isolada: esclareça apenas o necessário, sem documento global.

### Brownfield — projeto existente

Antes de fechar G0, execute a análise estrutural obrigatória de `references/analise-estrutural.md`: somente leitura, proporcional à área, reutilizando achados atuais.

- Inspecione instruções locais, documentação, manifests, configuração, testes, contratos, migrations e código da área; histórico Git quando útil. Não exponha segredos nem altere arquivos nessa etapa.
- Identifique arquitetura real, convenções, invariantes, contratos públicos, comportamento atual e cobertura de testes, com evidência por caminho/símbolo. Comportamento observado não é comportamento desejado: resolva conflitos materiais com o usuário antes de mudar a fonte de verdade.
- Reaproveite tickets, specs, README, ADRs, roadmap e arquitetura vigentes. Não reinicie a descoberta global nem reescreva o que já atende.
- Especifique o delta: comportamento atual e desejado, itens preservados, critérios, componentes, compatibilidade, regressão e migração/rollback quando aplicáveis. Preserve interfaces públicas salvo mudança aprovada.
- Antes de alterar comportamento crítico, estabeleça linha de base com testes existentes ou de caracterização; se não for possível, registre o impedimento. Não reverta alterações do usuário nem refatore fora do escopo.
- Contexto documental insuficiente: egm-bootstrap se compatível, ou levantamento manual focalizado; escrever READMEs exige proposta e autorização. Divergência relevante entre documento e código: egm-drift-report quando compatível. Escopo ou valor incertos: Discovery local.

## 2. Classifique a demanda

Identifique o tipo e a área afetada. Correção: reprodução e regressão; refatoração: comportamento preservado; modernização: compatibilidade, migração e rollback pertinentes.

No G0, avalie duas dimensões independentes, sem criar subperfis:

- **Abrangência:** mudança localizada, funcionalidade ou produto com múltiplas funcionalidades. Várias entregas independentes ou contratos compartilhados pedem decomposição e roadmap. Não trate um produto inteiro como uma tarefa Light.
- **Risco da mudança:** Light para alteração localizada, clara, reversível e de baixo impacto; Standard para novo comportamento relevante, regras de domínio, componentes ou integrações com impacto relevante; Strict para dinheiro, autenticação/autorização, dados sensíveis, migração destrutiva, contratos públicos, alta disponibilidade, mudança irreversível ou grande impacto operacional. Tamanho e número de tarefas não elevam nem rebaixam o risco: uma correção financeira de duas linhas continua Strict.

Respeite o perfil fixo e seus mínimos; eleve em risco material incerto até esclarecê-lo, nunca rebaixe Strict para simplificar. Registre G0 brevemente na spec ou fonte existente (em Light, no próprio chat): tipo/área, abrangência, perfil e razão, módulos necessários e dispensados com motivo. Confirme com o usuário apenas escopo novo ou decisão material não resolvida. Reavalie em mudança material.

## 3. Selecione módulos

| Módulo | Ative quando | Skill ou referência | Saída |
| --- | --- | --- | --- |
| Discovery | Produto novo sem brief aprovado; problema, valor ou escopo local incertos | `references/descoberta.md` | concepts_brief.md; descoberta local no PRD/spec |
| Domínio | Termos ambíguos, invariantes ou regras complexas | grilling e domain-modeling | CONTEXT.md; GLOSSARY.md e ADRs só se justificados |
| Arquitetura | Produto novo ou mudança em decisão compartilhada | sdd-hld, sdd-lld e `references/arquitetura.md` | hld.md, lld.md, ADRs, ou dispensa justificada |
| Roadmap | Produto novo; evolução relevante em Brownfield | sdd-roadmap | roadmap.md ou backlog aprovado |
| PRD | Requisitos de produto que justifiquem documento separado | sdd-prd | prd.md |
| Especificação | Comportamento ou requisito novo | sdd-spec | spec.md; em mudança leve, critérios e plano no ticket |
| Revisão (G2) | Strict, risco relevante ou decisão difícil | `references/revisao.md` | review.md |
| Tarefas e plano | Múltiplos passos ou dependências | sdd-tasks, sdd-plan-task | Light: plano curto; Standard: tasks.md; Strict: tasks.md como índice e task.md + plan.md por tarefa |
| Implementação | Critérios e plano alinhados e aprovados | sdd-implement | Código, testes e evidências |
| Princípios | Projeto novo sem regras, ou regras a mudar | sdd-setup | AGENTS.md ou equivalente existente |

## 4. Roteamento para ferramentas

- **Invoque efetivamente** a skill dona antes de elaborar o artefato dela, e só a pertinente à etapa. Ler SKILL.md pelo shell não equivale a invocá-la. Sem capacidade nativa, registre a indisponibilidade e use o procedimento manual equivalente somente com autorização explícita, sem simular a chamada.
- Descubra somente as capacidades necessárias à etapa e confirme origem/versão, interface e permissões quando for usá-las. Reutilize a confirmação na mesma sessão enquanto nada mudar; não repita doctor, setup, leitura de SKILL.md ou sondagem por rotina. Dúvida, auditoria ou retomada com evidência incompleta: `references/invocacao.md`.
- Prefira integração externa compatível a reimplementá-la. Políticas de escopo, aprovação, Git, Docker e segurança do SDD prevalecem; se a integração não puder respeitá-las, não a execute e ofereça uma única alternativa autorizada, sem rebaixar risco nem simular revisores independentes.
- **Ordem das fontes:** decisões compartilhadas são resolvidas na fonte dona (HLD, LLD, ADR) antes de fechar G1, inclusive se descobertas durante a spec. Produto novo exige brief, HLD/LLD e roadmap aprovados antes do PRD/spec; faltando um, volte à etapa dele. Demanda fora do roadmap aplicável ou bloqueada volta a sdd-roadmap, sem trocar escopo. Não crie pastas, specs, designs ou planos futuros.
- **PRD/spec:** confirme funcionalidade elegível, ID, escopo e fontes vigentes; sem PRD, a spec possui os critérios. Confirme conflitos de critérios entre features e contratos compartilhados antes de G1. PRD pronto não encerra G1; `Spec pronta` exige G1 e não comprova G2/G3. A revisão interna da spec não substitui G2.
- **Tarefas/plano:** decomponha a funcionalidade selecionada inteira e planeje só a próxima tarefa elegível. O plano vale após aprovação da quebra e G3 aplicável. Sem tarefa elegível, mantenha a pendência; com todas concluídas, valide a funcionalidade, sem concluir por contagem de tarefas. Ondas não autorizam paralelismo.
- **Implementação:** Invoque efetivamente `sdd-implement` antes da primeira alteração de implementação, inclusive bootstrap/scaffold, em todos os perfis: Light reduz documentos, não dispensa a skill, o journal, o Ponytail do modo completo, TDD ou revisão. Uma tarefa por vez, após os gates aplicáveis. Ela executa; o workflow recebe as evidências e decide G4.
- Se o pedido natural não acionar o workflow, oriente a entrada explícita (`/sdd-workflow` em Claude Code); ela não constitui aprovação.

### Revisão independente

Quando G2 for aplicável, leia `references/revisao.md` e execute o caminho compatível automaticamente até uma decisão humana necessária. G2 não é conclusão do EGM: exige confirmação independente de Major/Blocker no alvo final, G1 vigente e evidências consolidadas no único `review.md`. Sem revisão independente nem revisão humana registrada, o gate fica pendente.

### Integração Matt

- Antes de consumir tdd, code-review ou domínio, compare a revisão da cópia identificada com DEPENDENCIES (seção Origem Matt focalizada do sdd-doctor). Divergência ou origem UNKNOWN exige conferir o contrato efetivo e registrar limites ou alternativa autorizada, inclusive em Light; o SHA sozinho não prova nem nega compatibilidade.
- Confira só o pré-requisito real da integração que vai usar. Setup incompleto não impede etapas independentes: retome a parte faltante por sdd-setup, que tem rota nativa; `/setup-matt-pocock-skills` é exceção. Skills disponíveis não significam Matt configurado.
- Passe à tdd os seams confirmados e os critérios novos e de regressão; ao code-review, baseline resolvível, spec canônica e escopo de arquivos. Preserve os dois eixos independentes. `/grill-with-docs` pode exigir invocação pelo usuário.

### Handoff entre módulos

Após cada módulo, acione a próxima skill elegível na mesma sessão. Após G4 e entrega exigida confirmada, prepare o plano da próxima tarefa elegível, sem implementá-la antes do G3 dela. Pause apenas por aprovação necessária, decisão material, pré-requisito impeditivo, integração manual, entrega não autorizada ou encerramento.

Defeito em tarefa concluída que afete fonte compartilhada: reproduza, identifique tarefa e documento donos e o efeito em critérios e consumidores. Proponha (a) exceção pequena na tarefa atual, com atualização da fonte dona e critério de regressão; (b) reabrir a dona ou criar tarefa separada; ou (c) aceitar o risco, se não violar requisito obrigatório. A escolha humana fica registrada. Preserve IDs e histórico de G4, revalide os gates afetados, não marque o defeito corrigido sem evidência e não altere contrato por decisão unilateral da consumidora.

## 5. Estrutura de documentação

Leia `references/artefatos.md` somente para criar, localizar ou atualizar artefatos e planejar tarefas individualizadas. Antes de fechar a decomposição/G3, execute a conferência de `references/validacao-estrutural.md`; resultado mecânico não substitui aprovação nem revisão. Confira propostas ainda não aprovadas em memória ou cópia temporária autorizada. Preserve caminhos existentes e crie apenas os documentos necessários ao perfil. `review.md` é o único artefato permanente de revisão por feature.

## 6. Perfis de execução

- **Light:** contexto → critérios verificáveis → plano curto → sdd-implement.
  - Um só registro, no ticket existente ou no chat, apresentado antes de codificar: G0; cada CA com ID estável, categoria (new/regression/environment/manual) e prova prevista; arquivos/componentes, passos, verificações e seam. Reutilize IDs do pedido ou atribua-os antes do init; os mesmos vão no journal e no handoff.
  - Mapeie requisito → CA → cenário/prova, com limites, erros e combinações relevantes de classes de entrada. Cruze classes literalmente nomeadas quando coexistem validamente no mesmo domínio (por exemplo sinal × decimal), ou justifique a exclusão pelo contrato, não pelo custo; não estreite o pedido nem imponha produto cartesiano.
  - Sem sdd-tasks ou sdd-plan-task separados, salvo decomposição ou plano formal aplicável. Sem pasta de especificação, README, tracker, roadmap ou configuração só para preencher etapas. Sem skill opcional ou serviço externo sem dúvida concreta. Dispensa de revisão independente de design não dispensa revisão de código aplicável.
- **Standard:** discovery quando necessária → arquitetura e roadmap quando aplicáveis → PRD se necessário → spec e clarificação → tasks.md → sdd-implement. Domínio e G2 quando acionados; tarefas individualizadas só quando necessário.
- **Strict:** como o Standard, mais requisitos com IDs HU/RF/RN/CA (PRD ou seção da spec) → spec com riscos, testes, segurança e rollback → G2 em review.md → tasks.md e task.md individuais → para cada tarefa, plan.md → aprovação explícita do plano → sdd-implement até G4 e entrega → próxima elegível. Ao final, valide a funcionalidade e atualize o roadmap.

## 7. Gates, aprovações e retomada

| Gate | Evidência necessária | Decisão humana necessária |
| --- | --- | --- |
| G0 | Contexto, tipo, abrangência, risco e módulos justificados; Brownfield com análise estrutural registrada e lacunas identificadas | Escopo novo ou classificação materialmente incerta |
| G1 | Problema, escopo, exclusões, CA testáveis, IDs e contratos coerentes; dúvidas críticas resolvidas; decisões compartilhadas formalizadas na fonte aprovada, ou dispensa justificada | Aprovação explícita dos requisitos/design quando exigida pelo perfil; PRD, spec e seams podem ser agrupados |
| G2 | Design coerente com princípios, riscos materiais tratados, revisão exigida e achados resolvidos no alvo final; obrigatório e vigente antes da decomposição Strict | Revisão humana alternativa, decisão material ou contestação relevante; sem bloqueio e com evidências, conclusão automática |
| G3 | Tarefas rastreáveis, dependências satisfeitas, critérios e contratos cobertos, sem decisão material aberta; no Strict, task.md e plan.md alinhados à spec, plano na revisão atual explicitamente aprovado antes de codificar | Aprovação da decomposição, autorização para implementar quando necessária e, no Strict, aprovação explícita por tarefa; não autoriza tarefas seguintes |
| G4 | CA, testes, revisão final e documentos sincronizados; Brownfield com regressões, compatibilidade e migração pertinentes; limites declarados, sem bloqueio ou verificação obrigatória pendente | Evidência humana prevista, decisão material ou ação de entrega ainda não autorizada; não exige aprovação humana de rotina |

### Agrupamento e validade

Uma resposta pode aprovar várias decisões completas: apresente cada uma com fonte e revisão e registre a autorização no artefato dono. Exemplo: G1 com requisitos + spec + seams; depois, decomposição + primeiro plano. Aprovação parcial não libera decisão omitida; plano condicional só vale com a quebra aprovada e os demais pré-requisitos satisfeitos. Correção editorial preserva a aprovação, com delta conferido; mudança material de requisito, contrato, arquitetura, escopo, CA, verificação ou risco invalida somente as aprovações afetadas. Na dúvida, trate como material.

### Retomada

Em interrupção, compactação ou falha, confira fontes canônicas, Git, aprovações da revisão atual, diff e evidências, e derive o último gate comprovado; não repita módulos válidos nem entrevistas resolvidas. O journal localizado (`active`) mostra perfil, decisões e próxima ação: não peça de novo aprovação cujo alvo e revisão não mudaram. Detalhes com `report --resume` (`references/retomada.md`). Não repita leitura ou invocação comprovada para a mesma etapa sem mudança ou perda de contexto. CONSISTENTE_SEM_CLOSE não significa aprovação e ATENDIDO_HISTORICO não valida o alvo atual.

### Autorização Git (separada)

- Permissão de implementação não é permissão Git. Respostas genéricas como `continue`, `prosseguir`, `ok` ou silêncio não autorizam commit, stage, push, PR ou merge. Confirme a ação nomeada e o escopo, por exemplo: “Autorizo o commit local da F002 com os arquivos apresentados, sem push”.
- Antes de pedir, confira G4, a lista real de arquivos e o diff. Autorização vigente vale no seu escopo, sem nova pergunta; se o escopo mudar, peça outra. Ela não autoriza G3 de outra tarefa.
- Push, publicação de PR e merge sempre dependem de autorização específica.
- Commits locais por feature são opcionais e desligados por padrão: AGENTS.md só habilita; a autorização explícita da feature fica em `tasks.md` (ID, arquivos ou limites, data, evidência, eventual revogação). Em Light, use autorização por commit.
- O preflight experimental (`references/preflight-experimental.md`) é opt-in e não é autorização. Não crie recibos em nome do humano.

## 8. Encerramento

Receba o handoff de sdd-implement na mesma sessão, sem reiniciar G0–G3, e decida G4:

1. Rode o check em modo journal e o report. Confira o alvo atual, logs, critérios, TDD, revisão final, bootstrap aplicável, verificação completa, `reference_access` e `verification`.
2. Confronte o pedido original com os testes, mesmo após PASS, e cada afirmação material do resumo fiel com a evidência. Exit ou recibo não prova cobertura; hipótese não é causa; referência recuperada não é compreensão. Lacuna obrigatória não vira sugestão por baixo risco ou custo de re-revisão.
3. Confronte `review.rounds` com os pareceres originais e leve ao resumo final cada rodada BLOCKED, sua resolução e a rodada PASS. Rodada em `review.interruptions` ou `review.open_target` nunca conta como PASS. O check não comprova independência.
4. Antes do close ATENDIDO, siga Registro de entrega e histórico de evidencias-casos.md da sdd-implement.
5. Registre a decisão com close: G4 ATENDIDO só com evidências válidas, PENDENTE se faltar prova ou etapa, BLOQUEADO se houver impedimento material. Faltando algo, retome só a etapa, sem reconstruir Red, aprovação ou revisão retroativamente. `close-manual` exige autorização explícita e evidência equivalente, e não serve para contornar erro de registro.

Sem G4 ATENDIDO, não solicite commit nem avance. Sem evidência da execução de `sdd-implement` (ou fallback autorizado) e de G4, informe implementação realizada e validação pendente, nunca conclusão. Preserve journal, logs e pareceres em diretório privado persistente.

Informe mudanças relevantes, critérios e testes verificados, limitações, decisões pendentes e próxima ação, referenciando artefatos em vez de reproduzi-los. Métricas só reais, sem estimar tokens.

## Instalação e compatibilidade

A instalação é de install.sh, não desta skill. EGM em Claude Code usa o plugin nativo; no OpenCode a configuração é experimental, separada e não comprova isolamento: não declare o módulo disponível fora da sessão compatível.
