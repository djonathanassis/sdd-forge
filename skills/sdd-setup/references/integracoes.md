# Configuração de integrações selecionadas

Confirme o modo de integrações no arquivo canônico: instalação completa (padrão) ou core-only explicitamente escolhido. Na instalação completa, Ponytail é obrigatório na implementação e Untangle obrigatório em refatoração estrutural Brownfield autorizada. Verifique instalação e disponibilidade, sem acioná-los no setup. Reuse a origem compatível efetivamente carregada; a instalação padrão fornece a skill Ponytail por SHA fixado, sem hooks, e Untangle manual-only. Se faltarem, registre pendência da etapa dependente, informe a instrução de preparação e preserve etapas independentes. Não presuma execução, não altere hooks/configuração sem autorização. Core-only usa os procedimentos nativos; não desative integrações existentes nem mude o modo sem aprovação. A política SDD permanece canônica.

## 3. Configurar Matt Pocock, sem duplicar

Inspecione a origem, revisão e disponibilidade das skills consumidoras e a configuração existente. Não confunda instalação com configuração. Se já compatível, reutilize sem escrita. Se Matt não estiver disponível ou foi dispensado/adiado, registre a decisão e prossiga; não instale durante setup.

Escolha a rota:
- Oficial: se `setup-matt-pocock-skills` estiver efetivamente invocável pelo agente e for compatível, delegue de fato, forneça as decisões já aprovadas e respeite as confirmações da skill.
- Nativa: quando a oficial for manual-only (`disable-model-invocation: true`) ou não puder ser invocada, mas as skills consumidoras estiverem disponíveis e seu contrato de configuração for conhecido, execute o adaptador próprio em `references/matt-nativo.md`. Esta é a rota padrão nesse caso. Não leia a skill manual-only como instruções a executar, não altere seu metadado e não simule sua invocação. A configuração nativa é um procedimento SDD independente, baseado no contrato das consumidoras.
- Manual: somente se o usuário preferir a configuração oficial manual ou se o adaptador não puder atender a versão/layout real. Explique o motivo e forneça o comando real e as respostas já decididas; retome sem repetir trabalho.

Para todas as rotas, use tracker Other/personalizado para o caminho canônico SDD (padrão `docs/features/`), domínio conforme evidência e triagem somente quando a skill estiver disponível. Preserve trackers externos existentes e decisões confirmadas; não duplique trabalho em `.scratch/`. Não renomeie CONTEXT.md/CONTEXT-MAP.md nem crie glossário ou ADR vazio. Não crie labels remotos sem consentimento. Preserve o arquivo canônico, inclusive CLAUDE.md como ponteiro `@AGENTS.md`; mantenha um único bloco `## Agent skills`. Agrupe a aprovação dos diffs nativos com a configuração SDD sempre que possível.

Após qualquer rota, releia `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, `docs/agents/triage-labels.md` somente se triage configurada, ou equivalentes existentes; confira instruções, caminhos e conflitos. Proponha correções pontuais e confirme antes de editar. Se houver conflito não resolvido, registre integração pendente; não use tracker incompatível nem chame a configuração de completa.

### Verificação do contrato com as skills consumidoras

Ao selecionar Other/personalizado na configuração Matt, confirme o texto abaixo no `docs/agents/issue-tracker.md` (adapte os caminhos reais, sem duplicar documentos):

- Localizar feature por ID do roadmap ou caminho informado; ler a spec canônica `docs/features/<feature>/spec.md`, o PRD se existir, e a tarefa canônica indicada.
- Ler índice `tasks.md`; no Strict, status e critérios ficam exclusivamente no `tasks/<tarefa>/task.md`, e o plano em `plan.md` ao lado; no Standard, tarefa não individualizada fica no índice.
- Publicar/atualizar tarefas SDD apenas pelas skills responsáveis e com aprovação exigida. Não criar cópias em `.scratch/`. Para trabalho auxiliar separado, preserve a política existente.
- Não interpretar status de triagem como autorização. Informar explicitamente origem da spec e baseline Git ao `code-review`; confirmar seams aprovados antes do `tdd`.

Confirme se as duas sub-revisões do `code-review` podem rodar na sessão com contexto fresco; se não, registre limitação e procedimento manual autorizado, nunca simule execução. Não modifique a configuração Matt diretamente sem autorização.

### Handoff de preparação incompleta

Se a configuração Matt exigir intervenção manual mesmo após avaliar o adaptador nativo, informe explicitamente o motivo, quais etapas podem seguir e quais dependem dela. Entregue o comando real e a retomada; não recomende o workflow como se toda a preparação estivesse completa. Ao retomar, confira as saídas reais e as integrações escolhidas. Uma pendência opcional ou futura não bloqueia descoberta/spec. Antes da etapa dependente, confirme a configuração exigida pela skill instalada ou uma entrada explícita equivalente oficialmente aceita; caso contrário, retome a preparação ou solicite alternativa autorizada. Não repita configuração válida. O checklist de sessão e os artefatos existentes bastam; não crie arquivo de estado.

## 4. EGM e dependências

Verifique a versão e escopo do plugin/adaptador e as skills egm-bootstrap, egm-brainstorm, egm-review, egm-resolve e egm-drift-report; inventarie também egm-draft, egm-lite e egm-review-loop se a versão os oferecer. Verifique se estão efetivamente disponíveis e se há evidência de compatibilidade do ambiente/isolamento e dos artefatos. Verifique restrições de invocação. A existência de arquivos não prova execução. Não baixe adaptadores, não altere versões e não execute revisão para testar setup. Se plugin nativo estiver ausente e o usuário desejar integração, oriente a instalação/ativação oficial no escopo aprovado, na referência EGM informada pelo sdd-doctor e retome a conferência; não mude permissões ou marketplace silenciosamente. G2 futuro é pendente, não erro de setup; só bloqueia avanço quando a revisão for exigível. Sem EGM compatível, use a rota de descoberta do sdd-workflow (Product Brief opcional ou procedimento nativo) e ofereça bootstrap manual autorizado quando necessário e, no Strict, revisão humana explicitamente registrada para G2; nunca simule revisão independente. Se a integração estiver pendente, informe. Verifique disponibilidade de tdd, code-review e demais skills apenas quando necessárias; não declare testes ou revisões concluídos. Use `sdd-doctor` se disponível para o inventário inicial ou validação final, sem repetir diagnóstico atual suficiente. Não torne a ausência do doctor bloqueio do setup e não invente sua execução.

Antes de decidir sobre capacidades externas, use o procedimento de evidência do sdd-doctor; consulte também a documentação distribuída com a versão instalada (para EGM, inclusive `docs/claude.md` no plugin, quando existente). Proponha `EGM artifact directory: docs` (ou diretório do brief existente) como configuração durável quando o suporte estiver confirmado. Se a evidência faltar, registre NÃO VERIFICADO, não “não suportado”; informe caminho consultado, versão e impacto. Não suponha que procurar apenas no SKILL.md esgota a documentação. Para revisão, workflow usa diretório temporário exclusivo fora da árvore de trabalho e o GoldfishContext real; consolida um único review.md por feature, preservando evidências. O diretório docs do brief não é destino padrão dos relatórios de revisão. Confirme a configuração e as restrições na sessão; não trate cache ou arquivo como execução comprovada. Para Matt, reutilize as respostas e o contrato da seção 3, sem duplicá-los. Não mude skills externas.

Para Brownfield, explique a distinção: G0 exige diagnóstico restrito somente leitura; a referência Untangle fixada é manual-only e não oferece diagnóstico isolado. Em modo completo, refatoração estrutural autorizada exige Untangle na implementação; em core-only, procedimento nativo. Não execute refatoração no setup.

## Context7 (opcional)

Reutilize a preferência do usuário e a instância identificável na sessão; o template registra apenas a política durável. Não crie `.mcp.json`, não altere configuração global/local, não instale/desative conectores e não peça API Key durante setup. Se houver conflito ou cota esgotada, informe a origem observada e a alternativa do workflow; não bloqueie preparação. O doctor distingue presença de consulta comprovada. Não grave estado transitório da cota ou nomes de instâncias não confirmados no arquivo canônico.

## MCPDoc (opcional, experimental)

Servidor MCP que expõe arquivos `llms.txt` oficiais escolhidos para o projeto (langchain-ai/mcpdoc, MIT). O repositório upstream está arquivado; a versão fica fixada em `MCPDOC_DEFAULT_VERSION` (DEPENDENCIES) e roda em Docker. Proponha por padrão no modo completo, no mesmo diff e na mesma aprovação do setup, sem gravar antes dela. Nunca em core-only. Pule com nota quando o Docker não estiver disponível ou nenhuma dependência tiver fonte oficial comprovada. Se o usuário recusar, deixe a recusa registrada na política canônica (`MCPDoc: recusado`) e não proponha de novo; uma configuração existente é revisada, não recriada.

1. Por aplicação (`apps.md`), leia manifests e lockfiles e identifique dependências relevantes com versão. Não deduza versão sem arquivo.
2. Para cada uma, procure o `llms.txt` (ou `llms-full.txt`) no site oficial da documentação. Não invente URL nem versão; sem fonte oficial comprovada, não inclua e use Context7. Prefira a fonte da versão em uso; se só houver a mais recente, diga isso.
3. Proponha `docs/agents/mcpdoc.json` (lista `{name, llms_txt, description?}`, `name` com a aplicação, ex. `apps/web: Next.js 16`) e valide com o script `mcpdoc.py` da skill sdd-doctor: `python3 mcpdoc.py check --probe PROJETO`. Fonte indisponível sai da lista ou fica pendente com o usuário.
4. Gere a entrada do agente com `mcpdoc.py render --agent claude-code|opencode PROJETO` (somente stdout; preserva os servidores existentes e recusa conflito de nome). Grave a saída em arquivo temporário e só depois substitua o destino; nunca redirecione direto para o próprio `.mcp.json`/`opencode.json`, pois o shell o trunca antes da leitura. Mostre o diff dos dois arquivos e grave só após aprovação. No Claude Code, o servidor do `.mcp.json` ainda pede aprovação na sessão; não edite settings para aprová-lo. A primeira subida baixa a imagem e o pacote (cerca de 90 s observados) e pode exceder o timeout de MCP do agente: antes de reiniciar o agente, rode uma vez o comando gerado, dentro do projeto, para aquecer o cache.
5. Para incluir, alterar ou remover fontes depois, edite apenas `docs/agents/mcpdoc.json`, repita o `check` e reinicie o servidor no agente. Após mudança de `MCPDOC_DEFAULT_VERSION`, o `render` substitui a entrada gerada antes (com aviso) e recusa entrada personalizada; mostre o diff. Para desligar, remova a entrada `sdd-mcpdoc` (com aprovação); a política volta ao Context7.

Limite conhecido: `mcp<2` e as dependências transitivas do mcpdoc não são fixadas, e a imagem uv é fixada por tag; uma nova subida pode resolver versões diferentes. Não instale uv, Python ou imagens no host fora do Docker, não use `--allowed-domains '*'` nem `--follow-redirects` sem pedido, não altere configuração global.

### Product Brief opcional (A01)

Quando o usuário optar pelo fallback Product Brief da Full Cycle, registre sua seleção na política canônica, por diff aprovado, respeitando a revisão e a conferência de origem descritas no documento descoberta.md da skill sdd-workflow. Não instale automaticamente nem altere configuração global. A ausência dessa skill não é pendência bloqueante do setup: o workflow tem procedimento nativo. Em core-only mantenha integrações complementares dispensadas. Não repita o setup apenas para efetuar a descoberta.
