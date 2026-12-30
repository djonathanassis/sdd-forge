---
name: sdd-setup
description: >-
  Orquestra toda a preparação do Modular SDD antes do desenvolvimento: diagnóstico,
  configuração, integrações, Git e verificação final. Use no setup inicial,
  na retomada de setup, na migração ou quando a configuração precisar de revisão.
---

<!-- Modular SDD release: 0.7.22 -->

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
  adicionais que o agente consegue invocar legitimamente. Para Matt selecionado,
  reutilize configuração válida, invoque a oficial se permitido ou aplique o
  adaptador nativo SDD quando manual-only. Não invoque skill manual-only por
  ferramenta nem alegue sua execução; intervenção manual é exceção.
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
se o agente realmente carregou as skills e o arquivo canônico de instruções. Após atualização, ou release solicitado, confirme marcador e origem da skill carregada na sessão, não só no disco. Se não comprovável, indique como verificar ou recarregar.

- Identifique raiz, agente e skills efetivamente disponíveis (não confunda arquivo no disco com invocação disponível), escopos local/global, colisões e restrições de invocação. Inspecione Git, estado de trabalho e remotes sem expor credenciais.
- Leia AGENTS.md, CLAUDE.md, README e `docs/agents/` existentes, incluindo instruções relevantes da área. Localize CONTEXT.md, GLOSSARY.md, GLOSSARY-MAP.md, ADRs, brief, HLD, LLD, roadmap/backlog, features e tickets existentes; respeite os caminhos reais. Identifique configuração anterior e conflitos. Não execute bootstrap, não faça inventário completo do código.
- Diferencie Greenfield (preparação mínima) de Brownfield (reutilização de instruções, documentos e comandos reais). Um módulo novo em produto existente é Brownfield. Não crie documentos vazios ou convenções de arquitetura. Se houver ou for criar aplicações (Greenfield: sempre em `apps/<nome>/`), leia `references/apps.md`; gere um AGENTS.md por aplicação a partir da stack detectada ou aprovada, sem inventar comandos, e preserve instruções existentes (Brownfield sem mover código).
- Recomendações de skills, hooks, agentes, MCPs e ferramentas de qualidade: `references/recomendacoes.md` (opcional).
- Mostre o que existe, lacunas, riscos e o que precisa de decisão.

## Política de ambiente e estrutura

Leia `references/ambiente.md` antes de propor a configuração. Docker e Docker Compose são obrigatórios para desenvolvimento e verificações da aplicação em todos os perfis. Em Greenfield, confirme a organização a partir da arquitetura, não da linguagem: aplicação única na raiz; Full Stack com aplicações independentes em monorepo; monorepo de serviços quando pertinente, sem diretório frontend fictício. Em Brownfield, preserve layout e configurações existentes, propondo migração explícita quando o ambiente não atende à política. Não renomeie arquivos Compose existentes só por convenção. A preparação registra a política, verifica disponibilidade do Docker e Compose e identifica pendências; não cria Dockerfiles, containers ou scaffolds, não instala runtimes e não roda builds. Se o daemon não estiver disponível, descoberta e planejamento podem continuar; execução da aplicação e G4 dependentes ficam bloqueados, sem fallback nativo. Agrupe a confirmação dessa política com as demais decisões de setup.

## 2. Configurar o Modular SDD e decidir integrações

Proponha uma configuração proporcional e confirme com o usuário, uma decisão material por rodada quando necessário:

- Perfil padrão Light, Standard, Strict ou seleção por risco (recomendação: seleção por risco; não rebaixa mudanças críticas). Idioma (português por padrão). Para seleção por risco, eleve conforme risco. Para perfil fixo, respeite a escolha; eleve perfis menores quando necessário por segurança/risco, nunca rebaixe Strict. Mantenha a mesma política na seção Execução; não deixe frases contraditórias de seleção por risco em um Strict fixo.
- Guard de edição: após confirmar o perfil, mostre a linha Guard do sdd-doctor. Se não estiver ativo, proponha à pessoa o comando que ele indica; o Strict não abre journal sem o guard ou sem autorização dela. Com o guard ativo, criar `.gitignore`, CI ou Docker exige Git e journal aberto pela sdd-implement; não contorne pelo shell.
- Caminhos canônicos: prefira os existentes; para projeto novo use os do template. CONTEXT.md e GLOSSARY.md são distintos quando ambos existem; glossário separado apenas quando necessário ou quando a integração exigir. Não renomeie, mova ou duplique sem aprovação.
- Política de entrega: commits somente autorizados; ofereça política opcional de autorização local por feature (desligada por padrão, requer autorização explícita da feature identificada, registrada no tasks.md dela com data, escopo, evidência e eventual revogação; AGENTS.md só habilita a política); push, publicação de PR e merge somente com autorização específica; condição de conclusão do projeto (validação local ou merge confirmado). Registre comandos de teste/verificação somente quando conhecidos e referencie as instruções donas. Não invente comandos. Para Greenfield, prefira referência durável ao README como dono dos comandos, sem frases transitórias como “Compose ainda não existe” ou “comandos pendentes”. Não registre Matt como configurado sem evidência, nem pendências de execução como política.
- Confirme junto às decisões de setup a entrada obrigatória de mudanças por sdd-workflow e a política de delegação de revisores: proponha autorização durável para revisão independente obrigatória no escopo da tarefa aprovada, sem confirmação de negócio por rodada. A aprovação deve constar do diff real; não presuma se o usuário recusou ou se a interface exige confirmação específica. Não altere permissões de ferramentas. Projetos já preparados podem precisar de atualização apenas desse bloco, com diff aprovado.
- Confirme o modo de integrações (completo padrão ou core-only explicitamente escolhido); preserve uma escolha existente válida. Registre a política de Ponytail obrigatório na implementação e Untangle obrigatório em refatoração estrutural Brownfield autorizada apenas no modo completo, conforme integracoes.md.
- A localização do tracker externo, triagem e layout de domínio para skills Matt pertencem a `docs/agents/` ou às instruções existentes. Não repita suas configurações; apenas referencie. Se Matt estiver disponível e não houver escolha anterior, recomende configurar agora; ofereça adiar ou dispensar na mesma rodada de decisões. As regras SDD continuam valendo com qualquer tracker.

Se Matt selecionado precisar do adaptador nativo, leia `references/integracoes.md` e `references/matt-nativo.md` antes da confirmação: agrupe os diffs SDD e Matt em uma única aprovação explícita de configuração. Se a oficial for invocável, respeite suas confirmações próprias. Antes de gravar, antecipe a seção 5 quando aplicável e mostre diff integral e ações Git em proposta agrupada, distinguindo cada autorização; grave somente os arquivos e blocos aprovados conforme a seção 2.1 e o procedimento de integração. Registre somente políticas/configuração duráveis, nunca estado transitório de gates, HEAD, baseline ou revisão executada; pendências da sessão ficam no resumo do setup ou fonte canônica existente.

### 2.1 Gravar a configuração SDD aprovada

Escolha o arquivo canônico com o usuário. Para `CLAUDE.md` que apenas importa `@AGENTS.md`, preserve o ponteiro e edite AGENTS.md. Se não houver instruções, proponha AGENTS.md; no Claude Code, o ponteiro `@AGENTS.md` é obrigatório (raiz e cada aplicação, `references/apps.md`). Mostre diff, aguarde aprovação, atualize somente `## Modular SDD` nesta etapa; preserve `## Agent skills` e outras seções. O adaptador nativo pode atualizar o bloco `## Agent skills` e docs Matt no escopo do mesmo diff aprovado. Prepare conteúdo integral em staging temporário; para arquivo novo grave diretamente os bytes aprovados, sem substituição por substring. Em existente use limites de heading ancorados e únicos; aborte se ambíguos. Mostre o diff integral de todos os arquivos (inclusive novos docs/agents e ignores), sem substituir conteúdo por resumo; vincule a aprovação à lista exata e aos bytes em staging. Antes da primeira escrita, confira existência/bytes originais e destinos de todos os caminhos aprovados; se houver mudança concorrente, pare. Compare conteúdo/diff com a proposta antes de stage; releia para verificar unicidade, placeholders e contradições. Não sobrescreva mudanças concorrentes.

## 3–4. Integrações externas

Leia `references/integracoes.md` apenas para as integrações selecionadas ou pendentes (MCPDoc só quando o usuário pedir ou o projeto já o tiver configurado). Configure Matt dentro do próprio `sdd-setup`: reutilize configuração compatível, delegue à oficial se invocável ou execute o adaptador nativo aprovado quando manual-only. Não exija `/setup-matt-pocock-skills` no fluxo normal. Se já aprovado em conjunto, não solicite nova aprovação para gravar o mesmo diff. Confirme capacidades na sessão, respeite manual-only e retome pelo estado real. Untangle Codebase é obrigatório em refatoração estrutural Brownfield autorizada no modo completo; diagnóstico somente leitura pode usar procedimento nativo. Ponytail é obrigatório na implementação completa. Core-only preserva procedimento nativo. Não instale nem execute refatoração durante setup. Configuração opcional ausente não impede etapas independentes; nunca simule TDD ou revisão.

## 5. Preparar Git e baseline

Leia `references/preparacao.md`. Inspecione a raiz real do Git, branch, HEAD,
status, ignores e arquivos candidatos. Se não houver Git ou baseline, proponha
apenas as ações necessárias ao perfil e à revisão por diff. Em projeto existente,
reutilize baseline válido sem criar commit de setup desnecessário. Em Greenfield,
agrupe a proposta de configuração, `.gitignore` mínimo e baseline na mesma aprovação quando possível, com lista exata de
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
necessidade de reiniciar sessão. Após setup substancial, recomende começar a demanda em sessão nova no mesmo projeto, com instruções duráveis e baseline conferidos; não reimporte transcript nem repita setup válido. Se a validação comparativa exigir sessão nova, encerre setup antes da demanda e registre se houve reinício real. Não interrompa tarefa em curso por rotina. Não declare invocação ou isolamento não testado.
Mostre checklist final, arquivos alterados, verificações, pendências e impacto
por etapa. Classifique núcleo PREPARADO, PREPARADO COM PENDÊNCIAS FUTURAS ou
BLOQUEADO (apenas impedimento atual). Não confunda G2/G3/G4 futuros com falha
atual; revisão humana registrada permanece alternativa G2 quando aplicável.
Finalize recomendando `sdd-workflow` quando o núcleo estiver preparado. Não o
execute automaticamente. Se houver bloqueio atual, indique ação mínima e
retomada. Repetir setup sem mudança aprovada não deve escrever arquivos nem
criar commits. Não grave relatórios ou documentos vazios sem pedido.

Referência de integração: https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills (SKILL.md blob 200b2da1d7b759971d3c2fa9a2f4aabfe671c9e0). Esta skill é uma camada própria; seu adaptador configura o contrato local de consumo, sem copiar, alterar ou executar a skill upstream manual-only.
