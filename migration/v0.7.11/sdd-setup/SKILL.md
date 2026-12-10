---
name: sdd-setup
description: >-
  Configura ou revisa a adoção do Modular SDD em um repositório, preservando
  instruções existentes e delegando a configuração das skills de Matt Pocock.
  Use quando o usuário pedir setup inicial, migração de configuração ou integração.
---

# Setup do Modular SDD

Prepare a configuração do projeto, não a implementação nem a descoberta de produto.
Não instale skills, altere versões, inicialize Git, mude remotes, crie labels remotos,
execute commits ou publique conteúdo sem autorização específica. Leia
`templates/agents-section.md` antes de propor a configuração.

## 1. Inspecionar (somente leitura)

- Identifique raiz, agente e skills efetivamente disponíveis (não confunda arquivo no disco com invocação disponível), escopos local/global, colisões e restrições de invocação. Inspecione Git, estado de trabalho e remotes sem expor credenciais.
- Leia AGENTS.md, CLAUDE.md, README e `docs/agents/` existentes, incluindo instruções relevantes da área. Localize CONTEXT.md, GLOSSARY.md, GLOSSARY-MAP.md, ADRs, brief, HLD, LLD, roadmap/backlog, features e tickets existentes; respeite os caminhos reais. Identifique configuração anterior e conflitos. Não execute bootstrap, não faça inventário completo do código.
- Diferencie Greenfield (preparação mínima) de Brownfield (reutilização de instruções, documentos e comandos reais). Um módulo novo em produto existente é Brownfield. Não crie documentos vazios ou convenções de arquitetura.
- Mostre o que existe, lacunas, riscos e o que precisa de decisão. Não repita perguntas já respondidas.

## 2. Configurar somente o Modular SDD

Proponha uma configuração proporcional e confirme com o usuário, uma decisão material por rodada quando necessário:

- Perfil padrão Light, Standard, Strict ou seleção por risco (recomendação: seleção por risco; não rebaixa mudanças críticas). Idioma (português por padrão). O workflow pode elevar o perfil conforme o risco.
- Caminhos canônicos: prefira os existentes; para projeto novo use os do template. CONTEXT.md e GLOSSARY.md são distintos quando ambos existem; glossário separado apenas quando necessário ou quando a integração exigir. Não renomeie, mova ou duplique sem aprovação.
- Política de entrega: commits somente autorizados, push/PR quando solicitados, merge conforme decisão humana; condição de conclusão do projeto (validação local ou merge confirmado). Registre comandos de teste/verificação somente quando conhecidos e referencie as instruções donas. Não invente comandos.
- A localização do tracker externo, triagem e layout de domínio para skills Matt pertencem a `docs/agents/` ou às instruções existentes. Não repita suas configurações; apenas referencie. Confirme se a integração será utilizada agora, depois ou não se aplica. As regras SDD continuam valendo com qualquer tracker.

## 3. Delegar configuração Matt Pocock, sem duplicar

Inspecione a versão instalada de `setup-matt-pocock-skills` e sua configuração existente. Se já configurada e compatível, reutilize. Se faltar, proponha a configuração oficial. Respeite `disable-model-invocation: true`: quando exigir invocação manual, indique ao usuário que invoque explicitamente a skill no agente, usando a interface/comando realmente disponível; não alegue tê-la chamado, não contorne a restrição lendo-a como substituto. Retome o setup após o usuário executar e confira a saída real. Se indisponível, registre como pendente ou não utilizada, sem instalar automaticamente. Não bloqueie a preparação do núcleo por uma integração opcional ausente.

Antes de delegar, apresente estas condições ao usuário para levar à configuração oficial:

- Tracker local padrão da upstream usa `.scratch/`; para o trabalho SDD, preserve `docs/features/` (ou o caminho canônico existente). Se o usuário quiser que Matt opere diretamente no tracker SDD, proponha a opção Other/personalizado quando suportada, descrevendo o caminho real, `tasks.md` como índice no Strict e fonte para tarefas não individualizadas no Standard, `task.md` como fonte individual no Strict, `plan.md` e critérios por ID. Confirme que as skills consumidoras suportam o layout; se não, registre incompatibilidade e use procedimento autorizado. Não prometa compatibilidade. Se o usuário preferir `.scratch/`, reserve-o a trabalho externo/auxiliar que não duplique PRD/spec/tarefa canônica. Tracker remoto opcional aponta para a fonte SDD; não publique automaticamente.
- Não aceite a sugestão upstream de renomear CONTEXT.md/CONTEXT-MAP.md por padrão. Preserve contexto e glossário existentes; escolha layout single/multi-context conforme evidência. Não crie glossário ou ADR vazio. Se uma skill exigir glossário separado, resolver quando houver termos reais; não copie o contexto inteiro.
- Triagem é responsabilidade upstream e só é necessária quando `triage` estiver instalada. `ready-for-agent` ou equivalente nunca autoriza implementação SDD antes dos gates aplicáveis. Não crie labels remotos sem consentimento.
- Respeite a escolha do arquivo de instruções. A upstream prefere CLAUDE.md existente; se houver apenas AGENTS.md, usa-o; se nenhum existir, confirme a escolha antes de criar. Preserve ambos quando já existirem, sem duplicar a seção Modular SDD. Se houver um arquivo canônico distinto, proponha um ponteiro mínimo apenas se necessário e autorizado.

Após a delegação, confira `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, `docs/agents/triage-labels.md` somente se triage configurada, ou equivalentes existentes; confira instruções e conflitos. Proponha correções pontuais e confirme antes de editar. Não sobrescreva arquivos geridos por Matt nem replique seus templates. Se houver conflito não resolvido, registre integração pendente; não use tracker incompatível nem chame a configuração de completa.

### Verificação do contrato com as skills consumidoras

Ao selecionar Other/personalizado na configuração Matt, confirme o texto abaixo no `docs/agents/issue-tracker.md` (adapte os caminhos reais, sem duplicar documentos):

- Localizar feature por ID do roadmap ou caminho informado; ler a spec canônica `docs/features/<feature>/spec.md`, o PRD se existir, e a tarefa canônica indicada.
- Ler índice `tasks.md`; no Strict, status e critérios ficam exclusivamente no `tasks/<tarefa>/task.md`, e o plano em `plan.md` ao lado; no Standard, tarefa não individualizada fica no índice.
- Publicar/atualizar tarefas SDD apenas pelas skills responsáveis e com aprovação exigida. Não criar cópias em `.scratch/`. Para trabalho auxiliar separado, preserve a política existente.
- Não interpretar status de triagem como autorização. Informar explicitamente origem da spec e baseline Git ao `code-review`; confirmar seams aprovados antes do `tdd`.

Confirme se as duas sub-revisões do `code-review` podem rodar na sessão com contexto fresco; se não, registre limitação e procedimento manual autorizado, nunca simule execução. Não modifique a configuração Matt diretamente sem autorização.

## 4. EGM e dependências

Verifique se egm-bootstrap, egm-brainstorm, egm-review, egm-resolve e egm-drift-report estão efetivamente disponíveis e se há evidência de compatibilidade do ambiente/isolamento e dos artefatos. Verifique restrições de invocação. A existência de arquivos não prova execução. Não baixe adaptadores, não altere versões e não execute revisão para testar setup. Sem EGM compatível, ofereça descoberta/bootstrap manual autorizado e, no Strict, revisão humana explicitamente registrada para G2; nunca simule revisão independente. Se a integração estiver pendente, informe. Verifique disponibilidade de tdd, code-review e demais skills apenas quando necessárias; não declare testes ou revisões concluídos. Use `sdd-doctor` se disponível para o inventário inicial ou validação final, sem repetir diagnóstico atual suficiente. Não torne a ausência do doctor bloqueio do setup e não invente sua execução.

## 5. Confirmar, gravar e encerrar

Escolha com o usuário o arquivo de instruções canônico (AGENTS.md para projeto novo como recomendação, ou CLAUDE.md/equivalente quando já adotado). Mostre o diff proposto da seção `## Modular SDD`, caminhos, integrações e pendências. Aguarde aprovação explícita antes de gravar. Atualize somente o bloco próprio; preserve texto externo, inclusive `## Agent skills`. Se houver múltiplas seções conflitantes, não acrescente outra: solicite resolução. Não sobrescreva alteração concorrente. Preencha o template com decisões confirmadas, remova comentários e placeholders; não registre integrações não verificadas como prontas. Não grave segredos.

Reler o arquivo e conferir que há uma única configuração, caminhos válidos ou planejados identificados, política compatível e nenhum documento de produto vazio criado. Repetir setup deve ser idempotente: se não houver mudança aprovada, não escreva. Reporte o que foi alterado, o que foi verificado, o que falta, e se o núcleo está configurado ou se há bloqueio. Não declare integração ponta a ponta sem execução real. Encerre recomendando `sdd-workflow`; setup não libera G1–G4. Se o usuário não aprovar, permaneça em modo de proposta.

Referência de integração: https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills (SKILL.md blob 200b2da1d7b759971d3c2fa9a2f4aabfe671c9e0). Esta skill é uma camada própria; não é cópia nem substituição do setup upstream.
