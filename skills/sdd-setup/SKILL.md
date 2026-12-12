---
name: sdd-setup
description: >-
  Orquestra toda a preparação do Modular SDD antes do desenvolvimento: diagnóstico,
  configuração, integrações, Git e verificação final. Use no setup inicial,
  na retomada de setup, na migração ou quando a configuração precisar de revisão.
---

<!-- Modular SDD release: 0.7.19 -->

# Setup do Modular SDD

Ponto de entrada único da preparação após `install.sh`. O usuário solicita `sdd-setup`
(ou `/sdd-setup` quando a interface suportar) e esta skill coordena até entregar um
projeto preparado para `sdd-workflow`. Não inicie descoberta, arquitetura ou código.
Não crie documentos de produto antecipadamente. Setup não aprova G0–G4.

### Contrato de orquestração

- Ordem: diagnóstico contextual → decisões/configuração SDD → configuração Matt
  → verificação EGM → preparação Git e baseline, se aplicável → verificação final.
  Reutilize resultados atuais suficientes do doctor e configurações já válidas.
- Delegue a `sdd-doctor` as verificações contextuais quando disponível. A saída do
  `install.sh`/`doctor.sh` é evidência de arquivos, não de invocação. Se o doctor
  não puder ser invocado, inspecione somente leitura e informe a limitação.
- Mantenha um checklist de sessão com estados PENDENTE, CONCLUÍDO, DISPENSADO,
  AGUARDANDO USUÁRIO ou BLOQUEADO, distinguindo configuração de execução real.
  Não crie arquivo de estado obrigatório: retome pelo estado real do projeto.
- Em cada pausa apresente somente a decisão ou ação necessária, motivo, comando
  real (quando houver) e instrução de retomada: voltar a esta conversa ou invocar
  novamente `sdd-setup` se necessário. Não exija que o usuário coordene skills
  adicionais que o agente consegue invocar legitimamente. Nunca invoque skill
  manual-only por ferramenta, imite sua execução ou alegue retomada automática.
- Não repita decisões confirmadas, não reexecute setup externo já compatível,
  não faça alterações sem aprovação explícita do escopo e diff. Instalações,
  mudanças de versão, permissões de plugins, Git init, stage, commit, branch,
  remote, push/PR/merge exigem autorização específica. Nenhum commit automático. `continue`, `prosseguir`, `ok` ou silêncio não são autorização Git; solicite confirmação inequívoca da ação e do escopo, sem repetir autorização específica vigente.
- Em projeto existente preserve alterações locais, instruções, integrações e
  histórico. Não modifique configurações pessoais nem exponha segredos.
- Leia `templates/agents-section.md` antes de propor a configuração. Para etapas
  Git e conferência final leia `references/preparacao.md`.

## 1. Diagnosticar e inspecionar (somente leitura)

Invoque `sdd-doctor` se não houver diagnóstico contextual atual suficiente; confira
se o agente realmente carregou as skills e o arquivo canônico de instruções. Após atualização, ou release solicitado, confirme marcador da skill efetivamente carregada e origem, distinguindo instalação em disco de sessão. Se não comprovável, indique como verificar ou recarregar; não declare a sessão atualizada por inferência.


- Identifique raiz, agente e skills efetivamente disponíveis (não confunda arquivo no disco com invocação disponível), escopos local/global, colisões e restrições de invocação. Inspecione Git, estado de trabalho e remotes sem expor credenciais.
- Leia AGENTS.md, CLAUDE.md, README e `docs/agents/` existentes, incluindo instruções relevantes da área. Localize CONTEXT.md, GLOSSARY.md, GLOSSARY-MAP.md, ADRs, brief, HLD, LLD, roadmap/backlog, features e tickets existentes; respeite os caminhos reais. Identifique configuração anterior e conflitos. Não execute bootstrap, não faça inventário completo do código.
- Diferencie Greenfield (preparação mínima) de Brownfield (reutilização de instruções, documentos e comandos reais). Um módulo novo em produto existente é Brownfield. Não crie documentos vazios ou convenções de arquitetura.
- Mostre o que existe, lacunas, riscos e o que precisa de decisão. Não repita perguntas já respondidas.

## Política de ambiente e estrutura

Leia `references/ambiente.md` antes de propor a configuração. Docker e Docker Compose são obrigatórios para desenvolvimento e verificações da aplicação em todos os perfis. Em Greenfield, confirme a organização a partir da arquitetura, não da linguagem: aplicação única na raiz; Full Stack com aplicações independentes em monorepo; monorepo de serviços quando pertinente, sem diretório frontend fictício. Em Brownfield, preserve layout e configurações existentes, propondo migração explícita quando o ambiente não atende à política. Não renomeie arquivos Compose existentes só por convenção. A preparação registra a política, verifica disponibilidade do Docker e Compose e identifica pendências; não cria Dockerfiles, containers ou scaffolds, não instala runtimes e não roda builds. Se o daemon não estiver disponível, descoberta e planejamento podem continuar; execução da aplicação e G4 dependentes ficam bloqueados, sem fallback nativo. Agrupe a confirmação dessa política com as demais decisões de setup.

## 2. Configurar somente o Modular SDD

Proponha uma configuração proporcional e confirme com o usuário, uma decisão material por rodada quando necessário:

- Perfil padrão Light, Standard, Strict ou seleção por risco (recomendação: seleção por risco; não rebaixa mudanças críticas). Idioma (português por padrão). Para seleção por risco, eleve conforme risco. Para perfil fixo, respeite a escolha; eleve perfis menores quando necessário por segurança/risco, nunca rebaixe Strict. Mantenha a mesma política na seção Execução; não deixe frases contraditórias de seleção por risco em um Strict fixo.
- Caminhos canônicos: prefira os existentes; para projeto novo use os do template. CONTEXT.md e GLOSSARY.md são distintos quando ambos existem; glossário separado apenas quando necessário ou quando a integração exigir. Não renomeie, mova ou duplique sem aprovação.
- Política de entrega: commits somente autorizados; ofereça política opcional de autorização local por feature (desligada por padrão, requer autorização explícita da feature identificada, registrada no tasks.md dela com data, escopo, evidência e eventual revogação; AGENTS.md só habilita a política); push, publicação de PR e merge somente com autorização específica; condição de conclusão do projeto (validação local ou merge confirmado). Registre comandos de teste/verificação somente quando conhecidos e referencie as instruções donas. Não invente comandos. Para Greenfield, prefira referência durável ao README como dono dos comandos, sem frases transitórias como “Compose ainda não existe” ou “comandos pendentes”. Não registre Matt como configurado sem evidência, nem pendências de execução como política.
- A localização do tracker externo, triagem e layout de domínio para skills Matt pertencem a `docs/agents/` ou às instruções existentes. Não repita suas configurações; apenas referencie. Confirme se a integração será utilizada agora, depois ou não se aplica. As regras SDD continuam valendo com qualquer tracker.

Antes de seguir, mostre o diff e grave somente o bloco SDD aprovado conforme a seção 2.1 abaixo. Registre somente políticas/configuração duráveis, nunca estado transitório de gates, HEAD, baseline ou revisão executada; pendências da sessão ficam no resumo do setup ou fonte canônica existente.

### 2.1 Gravar a configuração SDD aprovada

Escolha o arquivo canônico com o usuário. Para `CLAUDE.md` que apenas importa `@AGENTS.md`, preserve o ponteiro e edite AGENTS.md. Se não houver instruções, proponha AGENTS.md e, no Claude Code, o ponteiro `@AGENTS.md` se necessário. Mostre diff, aguarde aprovação, atualize somente `## Modular SDD`, preserve `## Agent skills` e outras seções; releia para verificar unicidade, placeholders e contradições. Não sobrescreva mudanças concorrentes.

## 3. Delegar configuração Matt Pocock, sem duplicar

Inspecione a versão instalada de `setup-matt-pocock-skills` e sua configuração existente. Se já configurada e compatível, reutilize. Se faltar, proponha a configuração oficial. Respeite `disable-model-invocation: true`: quando exigir invocação manual, indique ao usuário que invoque explicitamente a skill no agente, usando a interface/comando realmente disponível; não alegue tê-la chamado, não contorne a restrição lendo-a como substituto. Antes da pausa, entregue as respostas personalizadas já decididas (arquivo canônico, tracker Other, contexto separado, domínio, triagem). Peça apenas a invocação manual necessária; retome o setup após o usuário executar e confira a saída real. Se a sessão não retomar automaticamente, peça `/sdd-setup` novamente, sem repetir a configuração. Se indisponível, registre como pendente ou não utilizada, sem instalar automaticamente. Não bloqueie a preparação do núcleo por uma integração opcional ausente.

Antes de delegar, apresente estas condições ao usuário para levar à configuração oficial (um bloco copiável de respostas já aprovadas, incluindo comando manual `/setup-matt-pocock-skills` quando disponível em Claude Code e retomada `/sdd-setup`):

- Tracker local padrão da upstream usa `.scratch/`; para o trabalho SDD, preserve `docs/features/` (ou o caminho canônico existente). Se o usuário quiser que Matt opere diretamente no tracker SDD, proponha a opção Other/personalizado quando suportada, descrevendo o caminho real, `tasks.md` como índice no Strict e fonte para tarefas não individualizadas no Standard, `task.md` como fonte individual no Strict, `plan.md` e critérios por ID. Confirme que as skills consumidoras suportam o layout; se não, registre incompatibilidade e use procedimento autorizado. Não prometa compatibilidade. Se o usuário preferir `.scratch/`, reserve-o a trabalho externo/auxiliar que não duplique PRD/spec/tarefa canônica. Tracker remoto opcional aponta para a fonte SDD; não publique automaticamente.
- Não aceite a sugestão upstream de renomear CONTEXT.md/CONTEXT-MAP.md por padrão. Preserve contexto e glossário existentes; escolha layout single/multi-context conforme evidência. Não crie glossário ou ADR vazio. Se uma skill exigir glossário separado, resolver quando houver termos reais; não copie o contexto inteiro.
- Triagem é responsabilidade upstream e só é necessária quando `triage` estiver disponível na integração escolhida; uma skill de plugin fora da seleção local não obriga triagem. `ready-for-agent` ou equivalente nunca autoriza implementação SDD antes dos gates aplicáveis. Não crie labels remotos sem consentimento.
- Respeite a escolha do arquivo de instruções. A upstream prefere CLAUDE.md existente; se houver apenas AGENTS.md, usa-o; se nenhum existir, confirme a escolha antes de criar. Preserve ambos quando já existirem, sem duplicar a seção Modular SDD. Se houver um arquivo canônico distinto, proponha um ponteiro mínimo apenas se necessário e autorizado. Quando CLAUDE.md apenas importa AGENTS.md, oriente Matt a gravar `## Agent skills` no AGENTS.md; preserve o ponteiro.

Após a delegação, confira `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, `docs/agents/triage-labels.md` somente se triage configurada, ou equivalentes existentes; confira instruções e conflitos. Proponha correções pontuais e confirme antes de editar. Não sobrescreva arquivos geridos por Matt nem replique seus templates. Se houver conflito não resolvido, registre integração pendente; não use tracker incompatível nem chame a configuração de completa.

### Verificação do contrato com as skills consumidoras

Ao selecionar Other/personalizado na configuração Matt, confirme o texto abaixo no `docs/agents/issue-tracker.md` (adapte os caminhos reais, sem duplicar documentos):

- Localizar feature por ID do roadmap ou caminho informado; ler a spec canônica `docs/features/<feature>/spec.md`, o PRD se existir, e a tarefa canônica indicada.
- Ler índice `tasks.md`; no Strict, status e critérios ficam exclusivamente no `tasks/<tarefa>/task.md`, e o plano em `plan.md` ao lado; no Standard, tarefa não individualizada fica no índice.
- Publicar/atualizar tarefas SDD apenas pelas skills responsáveis e com aprovação exigida. Não criar cópias em `.scratch/`. Para trabalho auxiliar separado, preserve a política existente.
- Não interpretar status de triagem como autorização. Informar explicitamente origem da spec e baseline Git ao `code-review`; confirmar seams aprovados antes do `tdd`.

Confirme se as duas sub-revisões do `code-review` podem rodar na sessão com contexto fresco; se não, registre limitação e procedimento manual autorizado, nunca simule execução. Não modifique a configuração Matt diretamente sem autorização.

### Handoff de preparação incompleta

Se a configuração Matt exigir intervenção manual, informe explicitamente que o setup ainda não terminou, quais etapas podem seguir e quais dependem dela. Entregue o comando real e a retomada; não recomende o workflow como se toda a preparação estivesse completa. Ao retomar, confira as saídas reais e as integrações escolhidas. Uma pendência opcional ou futura não bloqueia descoberta/spec. Antes da etapa dependente, confirme a configuração exigida pela skill instalada ou uma entrada explícita equivalente oficialmente aceita; caso contrário, retome a preparação ou solicite alternativa autorizada. Não repita configuração válida. O checklist de sessão e os artefatos existentes bastam; não crie arquivo de estado.

## 4. EGM e dependências

Verifique a versão e escopo do plugin/adaptador e as skills egm-bootstrap, egm-brainstorm, egm-review, egm-resolve e egm-drift-report; inventarie também egm-draft, egm-lite e egm-review-loop se a versão os oferecer. Verifique se estão efetivamente disponíveis e se há evidência de compatibilidade do ambiente/isolamento e dos artefatos. Verifique restrições de invocação. A existência de arquivos não prova execução. Não baixe adaptadores, não altere versões e não execute revisão para testar setup. Se plugin nativo estiver ausente e o usuário desejar integração, oriente a instalação/ativação oficial no escopo aprovado e retome a conferência; não mude permissões ou marketplace silenciosamente. G2 futuro é pendente, não erro de setup; só bloqueia avanço quando a revisão for exigível. Sem EGM compatível, ofereça descoberta/bootstrap manual autorizado e, no Strict, revisão humana explicitamente registrada para G2; nunca simule revisão independente. Se a integração estiver pendente, informe. Verifique disponibilidade de tdd, code-review e demais skills apenas quando necessárias; não declare testes ou revisões concluídos. Use `sdd-doctor` se disponível para o inventário inicial ou validação final, sem repetir diagnóstico atual suficiente. Não torne a ausência do doctor bloqueio do setup e não invente sua execução.

Antes de decidir sobre capacidades externas, use o procedimento de evidência do sdd-doctor; consulte também a documentação distribuída com a versão instalada (para EGM, inclusive `docs/claude.md` no plugin, quando existente). Proponha `EGM artifact directory: docs` (ou diretório do brief existente) como configuração durável quando o suporte estiver confirmado. Se a evidência faltar, registre NÃO VERIFICADO, não “não suportado”; informe caminho consultado, versão e impacto. Não suponha que procurar apenas no SKILL.md esgota a documentação. Para revisão, workflow passa explicitamente a pasta `docs/features/<feature>/review/` e o GoldfishContext real. Confirme a configuração e as restrições na sessão; não trate cache ou arquivo como execução comprovada. Para Matt, reutilize as respostas e o contrato da seção 3, sem duplicá-los. Não mude skills externas.

Para Brownfield, informe untangle-codebase como integração preferencial de análise estrutural. Detecte por diagnóstico contextual, sem instalar automaticamente; se indisponível, a capacidade será atendida pelo procedimento nativo do workflow. Não execute refatoração no setup.

## 5. Preparar Git e baseline

Leia `references/preparacao.md`. Inspecione a raiz real do Git, branch, HEAD,
status, ignores e arquivos candidatos. Se não houver Git ou baseline, proponha
apenas as ações necessárias ao perfil e à revisão por diff. Em projeto existente,
reutilize baseline válido sem criar commit de setup desnecessário. Em Greenfield,
proponha `.gitignore` mínimo e baseline de configuração, com lista exata de
arquivos, inspeção de segredos e licenças e mensagem. Registre revisão/origem
quando skills externas forem versionadas; não invente licença ou SHA.
Aguarde autorização explícita para Git init/rename/stage/commit, conforme ações
propostas. Sem autorização, registre baseline pendente e continue a verificação;
não bloqueie descoberta por um baseline que só será necessário para code-review.
Não execute `git add .`, não inclua trabalho não relacionado e não faça push.

## 6. Verificação final e handoff

Releia instruções, confira consistência de perfil e política Git entre todas as
seções, integração Matt efetivamente configurada, caminhos reais, versões e
pendências EGM. Invoque `sdd-doctor` quando disponível para verificar o estado
final; se não houver mudança desde diagnóstico suficiente, reutilize-o.
Confirme que o arquivo de instruções canônico é carregado pelo agente ou indique
necessidade de reiniciar sessão. Não declare invocação ou isolamento não testado.
Mostre checklist final, arquivos alterados, verificações, pendências e impacto
por etapa. Classifique núcleo PREPARADO, PREPARADO COM PENDÊNCIAS FUTURAS ou
BLOQUEADO (apenas impedimento atual). Não confunda G2/G3/G4 futuros com falha
atual; revisão humana registrada permanece alternativa G2 quando aplicável.
Finalize recomendando `sdd-workflow` quando o núcleo estiver preparado. Não o
execute automaticamente. Se houver bloqueio atual, indique ação mínima e
retomada. Repetir setup sem mudança aprovada não deve escrever arquivos nem
criar commits. Não grave relatórios ou documentos vazios sem pedido.

Referência de integração: https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills (SKILL.md blob 200b2da1d7b759971d3c2fa9a2f4aabfe671c9e0). Esta skill é uma camada própria; não é cópia nem substituição do setup upstream.
