# Changelog — SDD Forge

## v0.7.23 — publicada (Stable Release, tag `v0.7.23`, 2026-12-30)

Eficiência, simplicidade e estabilidade das integrações. As 11 skills, os três perfis e os gates G0–G4 não mudaram. Medições e limites em VALIDATION.md; diagnósticos em BACKLOG.md.

- **Muda o uso:**
  - Journal (I4): `init` exige só `--integrations` e `--profile`. As oito opções de evidência ficam sempre ligadas; as antigas são aceitas sem efeito. Journals existentes mantêm o modo em que foram abertos.
  - Evidência por critério (I4): `review-start` aceita intervalo ("CA01 a CA03") e recusa "CA01: pendente", exceto em critério manual, que pode aguardar a pessoa.
  - MCPDoc (I2): só é configurado quando a pessoa pedir; sem ele, a documentação sob demanda usa o Context7. Imagem por digest, pacotes com data-limite e contêiner com privilégios reduzidos. A entrada gerada até a v0.7.22 precisa de novo `render`.
  - Documentação sob demanda (I2): quando um provedor falha, o agente deve dizer qual.
  - G2 com EGM (I3): o padrão passa a três revisores isolados; a revisão completa fica para pedido ou risco que a justifique.
- **Novidades:**
  - Setup inteligente (I5, MEL-102): inventário somente leitura por aplicação (`inventory.py`) e recomendações justificadas, com aprovação item por item e recusa registrada. Nada é instalado por rotina.
  - EGM 0.2.0 (I3, MEL-032): validado no Claude Code, em amostra pequena e com aprovações simuladas.
- **Correções (I4):** `--ca` repetido soma os critérios em vez de ficar só com o último; o `handoff` sem reconhecimento mostra as recusas e o hash, sem registrar nova recusa; ressalva sobre o que `docker compose -p` não isola (A13); intervalo e pendência na evidência (A14); cálculo do hash da arquitetura aprovada (A16).
- **Menos leitura obrigatória (I4, MEL-030):** os cinco arquivos lidos em toda implementação caíram de 119,8 KB para 74,9 KB. Testes de frase exata deram lugar a um contrato dos controles críticos.
- **Medições (I1, I6, MEL-103):** menos contexto que a v0.7.22 na amostra; custo e tempo inconclusivos. Headroom avaliado só pela documentação e não integrado (MEL-104).
- **Aplicações reais (I7, MEL-039):** cinco tarefas em uma aplicação Laravel existente e uma nova passaram na conferência independente, nos três perfis. **Light e Standard ficaram acima das metas de custo:** 4,3 e 3,9 vezes o mesmo pedido sem o SDD Forge, um par de cada. Os 12 atritos encontrados estão no BACKLOG, sem correção nesta versão.
- **Distribuição (I8):** VERSION e marcadores 0.7.23; snapshot integral da tag v0.7.22 em `migration/v0.7.22`; ensaio de instalação nova e de atualização da v0.7.22, com configurações, hooks, plugins, arquivos do usuário, credenciais fictícias e journals preservados. No ensaio, o download foi simulado; depois da publicação, a instalação e a atualização pela release real foram validadas no macOS (150 verificações, VALIDATION.md). O instalador, o atualizador, o guard e os snapshots anteriores não mudaram neste ciclo.
- **Escopo:** uso supervisionado no Claude Code. OpenCode e MCPDoc experimentais; Codex não validado.

## v0.7.22 — publicada (Stable Release, tag `v0.7.22`, 2026-12-29)

- MEL-112 (Ponytail/Untangle): instalação completa fixa e copia a skill oficial Ponytail, sem instalar plugins/hooks, e preserva Untangle manual-only, ambos no mesmo escopo do núcleo. Ponytail é obrigatório para implementar; Untangle para refatoração estrutural Brownfield autorizada. Core-only preservado; diagnóstico G0 somente leitura, nenhum gate/journal alterado. Doctor diferencia presença e invocação. CI aprovado (cumulativo em 51868564713, `d5f7703`, 3/3); validação em agentes reais parcial, no Claude Code (I6).

- A01 (MEL-111, primeira etapa): descoberta explícita do produto, brief global único aprovado antes das próximas etapas, reutilização de equivalente existente e descoberta local proporcional. EGM permanece primeira opção; Product Brief da Full Cycle em revisão fixada é fallback externo opcional, com Matt como aprofundamento complementar e procedimento nativo no core-only. Contrato, template e testes de distribuição/política; instalação externa pelo operador. Sem registro de uso com agente real. Sem nova skill própria, novo gate, alteração do journal ou mudança de versão nesta etapa.

- A02 (MEL-111, segunda etapa): requisitos gerais e arquitetura compartilhada antes do roadmap do produto novo, inclusive MVP único; HLD e LLD proporcionais, aprovação em sequência, reutilização de equivalentes e dispensa justificada em Brownfield/mudança local. Contrato centralizado no workflow; skills HLD/LLD/roadmap existentes, gates G0–G4, modos de instalação, journal e versão preservados. Testes offline de roteamento e distribuição; exercitada em parte com agente real, no Claude Code (I6).

- A03 (MEL-111, terceira etapa): roadmap obrigatório de produto novo, inclusive MVP único, após brief e arquitetura aprovados e antes de PRD/spec; Brownfield preserva planejamento vigente com dispensa justificada para mudanças locais. Roteamento e pré-requisitos da skill sdd-roadmap, validação instrucional de dependências, seleção de funcionalidade elegível, status com evidências e template compatível com a entrega canônica. Mecanismos anteriores da skill preservados; testes históricos permitem apenas seções alteradas autorizadas, sem alteração de snapshots. Sem mudança de gates, journal, instalador ou versão. Exercitada em parte com agente real, no Claude Code (I6).

- A04 (MEL-111, quarta etapa): confirmação de funcionalidade elegível e respectivas fontes antes de PRD/spec, inclusive em pedidos diretos; preservação de IDs e aprovação da revisão atual, fonte única dos requisitos e resolução de conflitos com arquitetura vigente, sem documentos vazios ou futuros. Moldes e regressões de contrato/distribuição atualizados. Restabelecida a indicação explícita de aprovações aplicáveis e dispensa justificada no roteamento HLD/LLD, que faltava desde A02 e causava falha no CI. Sem mudança de gates, journal, instalador ou versão. Exercitada em parte com agente real, no Claude Code (I6).

- A05 (MEL-111, quinta etapa): decomposição completa da funcionalidade selecionada após aprovação vigente das fontes e gates aplicáveis, incluindo pedidos diretos de sdd-tasks, cobertura na fonte dona, conferência estrutural antes da aprovação e após persistência, preservação de histórico e separação entre decomposição e planejamento individual sob demanda (opção B). Índice e tarefas individuais mantêm o formato anterior; sem planos antecipados, novos gates, alterações do checker, instalador ou integrações. Exercitada em parte com agente real, no Claude Code (I6).

- A06 (MEL-111, sexta etapa): planejamento sob demanda da tarefa elegível com identidade canônica, conferência estrutural antes do G3 e após persistência, inclusive chamada direta; revisão vigente aprovada, preflight de implementação, baseline Brownfield e TDD na fatia. Sem novos artefatos obrigatórios, gates, alterações no checker, schema, instalador ou integrações. MEL-112 preservado. Exercitada em parte com agente real, no Claude Code (I6).

- A07 (MEL-111, sétima etapa): pré-checagem de cobertura e qualidade por stack antes da revisão, reutilizando provas válidas; conferência de seleção, asserções, falhas e skips, sem confundir exit 0 com prova funcional. Preserva Standards/Spec, barreira de sincronização, verificação final tipada no alvo revisado, Docker, alternativas autorizadas e limites de integração. Sem novo relatório por tarefa, checker, schema ou gates; CI aprovado (bcbd7ba, run 50603100790, e cumulativo em 51868564713); exercitada em parte com agente real, no Claude Code (I6).

- A08 (MEL-111, oitava etapa): snapshot canônico antes do close, conferência de alteração administrativa e condição de entrega, distinção entre G4 e entrega efetiva, inspeção de caminhos/bytes/modos staged e do commit real, retomada sem reconstruir evidências e encaminhamento da próxima tarefa elegível a G3. Reutiliza os comandos existentes; checagem semântica e de conteúdo é responsabilidade do executor/workflow, não nova trava mecânica. Sem mudança de checker, schema, gates, integrações ou nova skill. CI aprovado (cumulativo em 51868564713, `d5f7703`, 3/3); exercitada em parte com agente real, no Claude Code (I6).

- MEL-114 (apps/): Greenfield: aplicações em `apps/<nome>/` com `AGENTS.md` próprio, mesmo com uma só; raiz mantém SDD, gates e regras compartilhadas. Contrato em `sdd-setup/references/apps.md`; layout e Compose por app em `ambiente.md`. Brownfield preservado, sem migração forçada.

- MEL-114 (doctor): `check-apps.py` valida layout e referências (erro/aviso); prova só a estrutura, não o carregamento (resultado real por agente na entrada "Agentes" abaixo).

- MEL-114: spec, tasks e plan-task: registram e leem o `AGENTS.md` das aplicações afetadas. HLD, LLD, roadmap e implement inalterados (testes de arquitetura/tamanho).

- MEL-115 (MCPDoc, experimental): fontes `llms.txt` por projeto em `docs/agents/mcpdoc.json`; `mcpdoc.py check [--probe]` e `render` (sem escrita, preserva servidores, recusa conflito); servidor Docker `mcpdoc==0.0.10`; política de um provedor por pergunta com Context7; proposto por padrão pelo `sdd-setup` no modo completo (uma aprovação, recusa registrada); fora do instalador e do `--core-only`.

- MEL-114: Agentes: no Claude Code 2.1.356 (execução real) `AGENTS.md` só carrega via `CLAUDE.md` com `@AGENTS.md`; o contrato passa a exigir esse ponteiro na raiz e em cada `apps/<nome>/` e o `check-apps.py` avisa quando falta. OpenCode e Codex seguem pela documentação oficial, sem execução real.

- MEL-116 (MCPDoc): `mcpdoc.py detect PROJETO` lista, por aplicação de `## Aplicações` (ou a raiz), as dependências diretas de `composer.json`, `package.json` e `pyproject.toml` com a restrição declarada e a versão do lockfile (`lock=`, `lock=ambígua(...)` quando os locks divergem); offline, sem escrita, recusa caminhos fora da raiz. Passa a ser o passo 1 do setup MCPDoc; limite de domínios do mcpdoc 0.0.10 documentado. Manifest sem dependências diretas e stack não suportada geram INFO com leitura manual; loop de links simbólicos gera WARN. Testado no CI (Python 3.10 sem TOML, 3.13) e em Docker (3.11, 3.12); em sessão real, `detect` exercitado em um projeto Python, só no Claude Code (I6).

- Correção (MEL-114): `sdd-setup` declara o ponteiro `@AGENTS.md` obrigatório no Claude Code (raiz e cada aplicação), alinhado a `references/apps.md`; outros agentes não exigem `CLAUDE.md`.

- Estabilização E4:
  - Journal (MEL-121, MEL-109): comandos simultâneos no mesmo journal são recusados sem gravar (exit 2). **Muda o uso:** `close ATENDIDO` de tarefa documentada exige `--task` e `--delivery-file`, ou `--no-delivery "motivo"`, e a entrega tem de ser da tarefa do journal. O init recusa critérios de tarefas diferentes ou com ID curto misturado; em projeto com tarefas documentadas, ID curto exige `--no-task "motivo"`. Dispensas aparecem em `check` e `report`. Journals anteriores continuam legíveis; os abertos seguem as regras novas em `review-start` e `close`.
  - Revisão (MEL-119, MEL-054 parcial): ordem da revisão e linha literal do veredito passam à SKILL.md do implement; **muda o uso:** `review-start` recusa a rodada se o status não for canônico ou se faltar evidência por CA no registro da tarefa.
  - Ponytail (MEL-112): `init --integrations complete|core-only` e evento `ponytail`, exigido antes da primeira escrita no modo completo. Com a opção, mudança administrativa só vale para `docs/**/*.md`. Init sem a opção continua aceito e aparece como limite em `check` e `report`. Substituído pelas correções pós-I6, abaixo.
  - Verificador estrutural (MEL-095): desvios de formato, arquivos ilegíveis e inconsistências já detectadas em uma execução, com localização. Cobertura, ondas e plano dependem do formato válido. Formato aceito inalterado.
  - Planejamento e ambiente (MEL-118, MEL-015, MEL-120): plano de esqueleto derivado do build, isolamento desde o Red e credenciais fora de argv e logs.
  - Arquitetura e setup (MEL-117, MEL-115): aprovação registrada no próprio documento e MCPDoc citado só quando configurado.

- Correções pós-I6 (I6-R1). As exigências novas valem para journals criados a partir daqui; os anteriores continuam legíveis e seguem as próprias regras, salvo o que o I6-R3 passou a exigir dos que ainda estão abertos.
  - Arquivo que a tarefa passa a ignorar (MEL-125): `ignored --path` tira do inventário o arquivo inalterado que entrou no `.gitignore`; conteúdo alterado, removido ou rastreado continua recusado.
  - Política e Strict (MEL-122): **muda o uso:** `init` exige `--integrations`, `--profile light|standard|strict`, `--observe-writes`, `--review-verdicts` e `--target-evidence`; lê a política do `AGENTS.md` e recusa valor abaixo dela ou linha ambígua. Um `AGENTS.md` existente pode precisar de ajuste para ter um valor só por linha, como `- Perfil padrão: strict.`. No Strict, `handoff` e `close ATENDIDO` com dispensa exigem `waiver-decision` com a resposta humana citada; o registro é declaração do agente, não prova de autoria.
  - Retomada (MEL-123): `active --root .` mostra o journal aberto do projeto e a próxima ação, e recusa quando há mais de um, ou algum em uso ou ilegível; `abandon` encerra journal travado sem aprovar a tarefa.
  - Guard opcional (MEL-124; revisa o "sem hooks" do MEL-112): `install.sh --with-guard` recusa, no Claude Code e no OpenCode, edição de código sem journal (e sem Ponytail no modo completo) e conclusão de tarefa sem close. Só por projeto, reversível com `--remove-guard`. Não cobre escrita por shell nem Codex; protege contra omissão, não é barreira de segurança.
  - Origem do parecer (MEL-054, ainda parcial): **muda o uso:** `review-result` exige `--standards-origin` e `--spec-origin`, e o parecer termina com `SDD-TARGET` e `SDD-REVIEW`. No Claude Code, `--*-transcript` recusa texto diferente do retorno do revisor. Guardar o parecer não comprova independência.
  - MCPDoc (MEL-115): o probe se identifica como `sdd-forge-mcpdoc/<versão>`; antes, uma fonte válida respondia 403. HTTPS e recusa de redirecionamento não mudam.
  - Skills (MEL-126): `sdd-implement` abre com um preflight curto, válido também no Light.

- Correções após o I6-R2 (I6-R3). Journals já fechados não mudam.
  - Parecer sem prova (MEL-054, ainda parcial): **muda o uso:** no Strict, parecer que não foi conferido com a transcrição do revisor bloqueia handoff e close até uma decisão humana registrada. No Claude Code, basta passar `--*-transcript`: o texto integral é arquivado a partir dela. A conferência cobre o texto, não a independência do revisor.
  - Journal antigo aberto (MEL-122): **muda o uso:** `close ATENDIDO` exige antes `regularize`, que declara perfil e integrações sem criar evidência retroativa.
  - Troca de journal (MEL-123): **muda o uso:** o journal novo mostra o que o anterior da mesma tarefa deixou (revisão bloqueada, comandos recusados, arquivos alterados ou removidos no intervalo) e o handoff exige reconhecer com `--ack-notices`.
  - Perfil (MEL-122): **muda o uso:** trocar de journal não reduz mais o perfil da mesma tarefa ou demanda, nem depois de aprovada. Reduzir exige `init --authorization "resposta citada"`, fica visível em check, report e close e não vai abaixo do `AGENTS.md`.
  - TDD: **muda o uso:** o Red só roda com toda escrita registrada. Esqueleto antes do Red é permitido com `change --structural`, se não fizer o teste passar. Teste excluído, ignorado ou alterado e aprovado sem novo Red aparece para os revisores.
  - Retomada (MEL-129): `init --demand` identifica trabalho sem tarefa, e `active --use` escolhe em qual journal trabalhar; o guard segue essa escolha e recusa sem ela.
  - Menos atrito (MEL-127): `manual` complementa CA com prova automática, `prepare` é aceito depois de mudança de ambiente, e o plano compara valores fixos com spec e LLD. `evidencias.md` foi dividida: casos raros ficam em `evidencias-casos.md`, lidos sob demanda.
  - `.env` (MEL-120, opcional, Claude Code): `install.sh --protect-env` acrescenta a regra nativa que recusa a leitura de `.env`; `--unprotect-env` remove. Não cobre scripts nem outros comandos de shell.

- Correções após o I6-R4 (I6-R5), exercitadas em parte no I6-R6. Journals já fechados não mudam.
  - Tipo do CA no recomeço (MEL-123): **muda o uso:** CA `new` sem Red e Green comprovados não recomeça como `regression`; CA que era `new`, mesmo comprovado, virar `environment` ou `manual` exige `init --kind-authorization "resposta citada"`, dispensa visível que no Strict pede decisão humana e não passa para o journal seguinte. O verificador anterior não lê journal novo que cite journals anteriores ou registre transcrição não conferida.
  - Mensagens (MEL-127): recusas de Red, de parecer e de prova de ambiente dizem o que foi encontrado e o próximo passo; `review-start` imprime as duas linhas finais do parecer.
  - Pareceres (MEL-054, ainda parcial): **muda o uso:** arquivo identificado com o ID de um subagente é comparado com a transcrição, mesmo sem `--*-transcript`, e recusado se diferir. Sem ID, a dispensa informa se havia transcrição não conferida.
  - Retomada (MEL-129): com outros trabalhos abertos e identificados, `active` lista as saídas em vez de recusar; mudança só documental, sem tarefa, segue sem journal.
  - Antes da revisão (MEL-119): **muda o uso:** `review-start` recusa número de comando na evidência e tipo de CA diferente do journal; avisa se não há suíte completa registrada.

- Correções após o NO-GO do I6-R6 (I6-R7), exercitadas em parte no I6-R8. Journals existentes não mudam.
  - Guard (MEL-130): **muda o uso:** vem ligado na primeira instalação de cada projeto, salvo `--without-guard` ou Light fixado; instalador, doctor e `init` dizem o estado dele. No Strict, `init` sem guard ativo exige `--guard-authorization "resposta citada"`, dispensa visível que pede decisão humana.
  - Identidade do trabalho (MEL-131): **muda o uso:** a descrição de `--demand` é só rótulo. Com journal abandonado pendente de relação duvidosa, `init` exige `--replaces` ou `--independent "resposta citada"`; `active` o mostra.

- Incremento mínimo após o I6-R8, só em textos e mensagens: nenhuma condição do verificador mudou; mudam as instruções ao agente.
  - Código existente: as skills e a recusa do Red não mandam mais desfazer trabalho já escrito; o agente mostra a situação e pergunta.
  - Projeto existente (A8): a recusa por status fora do formato ou por tarefa em dois documentos diz como sair.
  - Menos repetição (MEL-127): um `change` por fatia, suíte uma vez no `verify` depois da revisão, e sugestão opcional não abre nova rodada depois de PASS nos dois eixos.
  - Links simbólicos e submódulos: continuam recusados; agora a recusa diz o caminho, a causa e a saída.
  - README: limites conhecidos da v0.7.22.
  - Reteste dos três casos em que o agente desfez código no I6-R8: não se repetiu (três sessões, um só modelo). Uma demanda Standard chegou ao G4, com respostas humanas simuladas.

- Distribuição (I7): VERSION e marcadores 0.7.22; snapshot integral da tag v0.7.21 em `migration/v0.7.21`; ensaio de instalação nova e de atualização da v0.7.21, com configurações, arquivos do usuário e journals preservados. No ensaio, o download foi simulado; depois da publicação, a instalação e a atualização pela release real foram validadas no macOS (129 verificações, VALIDATION.md). O instalador, o atualizador e os snapshots anteriores não mudaram nesta etapa.

## v0.7.21 — publicada (Stable Release, tag `v0.7.21`, 2026-12-19)

### Confiabilidade operacional

- Doctor: inventário OpenCode de caminhos compatíveis e ancestrais, SHA-256 e divergências de cópias; diferencia destino preferencial de carregamento comprovado. install-check permanece restrito ao destino selecionado. Não resolve universalmente a precedência.
- Workflow: encaminhamento HLD/LLD quando necessário em G0/G1, com aprovações e dispensa justificada; invocação das skills de tarefas/plano e alternativa manual autorizada. Diagnóstico opcional de trace Claude/OpenCode distingue chamada, carregamento, falha e evidência insuficiente. Não comprova origem, execução integral ou autenticidade.
- Journal: novos registros com observação de escrita e vereditos vinculam alterações/regressões ao alvo de revisão; preservam históricos anteriores. Rodadas interrompidas arquivam retornos originais disponíveis, sem aprovar parcialmente. Novo registro de revisão ou correção exige encerrar a rodada aberta no modo causal; não intercepta edição direta.
- TDD: modo --red-evidence exige classificação funcional/bootstrap e marcador literal prévio encontrado no log do Red. Preserva fatias Red–Green e falhas anteriores, não interpreta a semântica da asserção.
- Retomada: report --resume deriva pendências, comandos, CA, âncora da última rodada (inclusive bloqueada/interrompida) e durações capturadas. Não substitui aprovação nem verifica redução de tokens ou custo.
- Distribuição: snapshot integral da tag v0.7.20, marcadores 0.7.21, preservação de bit executável no pacote extraído e bloqueio de backup symlink no dry-run. Ensaios offline com update/install reais e transporte/CLIs simulados.
- Estabilização: regressão de tamanho da skill implement identificada em CI; texto reduzido sem alterar o limite histórico. Validação integrada em andamento. Matriz de cenários reais e critérios de publicação em VALIDATION.md.

- Correções pós TEST-0721-06: diagnóstico focalizado da origem/revisão Matt por skill, sem confundir metadado de lock/recibo com origem real ou compatibilidade; conferência contextual inclusive Light. C9 continua reprovado no cenário reportado.

- Evidência por CA: modo --criterion-evidence distingue ambiente operacional de comportamento funcional; environment-check comprova comando real sem Red artificial, e Red tipado usa um CA por vez. Mantém journal legado, revisão e verificação final.

- Integridade do relato: read recupera e arquiva referência instalada no modo --reference-evidence, sem tratar hash como compreensão; report diferencia captura/declarado e expõe evidências finais. Handoff proporcional confronta limites, sugestões e decisões com fontes reais.

- Light proporcional: G0/IDs/tipos/provas previstas no plano curto existente antes do init; mudança manual de ambiente sem scaffold fictício; reutilização de preflights pertinentes, sem documentos ou consultas opcionais por rotina. Mantém revisão e verificação final, sem alegar economia medida.

- Alvo verificável: --target-evidence protege cadeia desde init, inclui bit executável e exclui apenas .DS_Store regular não executável não rastreado; bootstrap com cwd e manifesto selecionado vinculados ao alvo revisado. Sem exclusão indiscriminada de instruções ou prova automática de isolamento.

- Estabilização final: sequência conhecida de bootstrap em mesma cópia, repetição desde o primeiro passo após falha, regressão integrada dos modos candidatos e matriz real atualizada. Congelamento funcional; somente correções de regressões comprovadas antes da decisão de release.

- Pós R2 (incremento 16): corrige preparação inicial real após change ambiental manual em novos journals com CA de ambiente; mantém ordem histórica, trava de scaffold e provas finais. Report e retomada distinguem preparação associada de não registrada, sem provar completude. Auditoria R2 aprovada com ressalvas, C9 FAIL leve; CI e repetição R3 ainda pendentes.

- Pós R2 (incremento 17): diagnóstico de rejeições em report/retomada e aviso no check; --attempt-evidence vincula retentativas e exige motivo para mudar argv/marcador, reconhecimento do diagnóstico no handoff e conferência antes de close. Sem reclassificar journals anteriores ou provar equivalência/completude.

- Pós R2 (incremento 18): manifesto de bytes da skill de implementação com --tool-evidence, conferência atual independente de Git, referência vinculada ao init e snapshot no close. Histórico não exige instalação original; escopo focalizado, sem raiz de confiança externa.

- Pós R2 (incremento 19): rastreabilidade de requisitos/cenários relevantes, correção focalizada de cobertura por regressão e dois eixos, modelos neutros de revisão por eixo e conferência de afirmações materiais no handoff. Sem novo gate ou prova automática de independência, cobertura ou C9.

- Pós R2 (incremento 20): diagnóstico de trace JSONL reconhece mcp__opencode__skill/input.id com retorno correlacionado, além de Skill/input.skill, sem inferir runtime, origem ou contrato; rejeita correlação ambígua. Fixtures sintéticas, confirmação real pendente.

- Incremento 21: consolidação documental do CI funcional (381 testes por ambiente no SHA 7e755f3; run 49658622413) e protocolo TEST-0721-06-R3. Sem alteração de código, sem publicar e sem antecipar conclusão comportamental.

- Pós R3 (incremento 22): cobertura representativa de classes explícitas e exclusões justificadas; report separa exits não zero por disposição e expõe recibos com exit bruto, inclusive históricos; revisão e handoff distinguem fontes, motivos e métricas não consultadas. Sem novos gates/schema/dependências; autoauditoria R3 com ressalvas, C9 FAIL leve e validação real pendente.

- Pós R3 (incremento 23): inventário compacto, leitura integral sem duplicação, ajuda sob demanda, report por fase e sessão nova recomendada após setup substancial. Preserva todos os controles e evidências; testes estáticos, economia real ainda não comprovada.

- Pós TEST-0721-07 (incremento 24): instalação/dry-run bloqueiam resíduos Python na fonte do núcleo sem escrita, doctor sinaliza resíduos instalados, dry-run informa ações por módulo e versão reconhecida por conteúdo. Preserva backups e conflitos; repetição real em fonte limpa pendente.

- Validação do incremento 24: TEST-0721-07-R2 aprovado (11/11 critérios) no SHA 081f193, CI 49716580462 3/3. Confirma, em macOS com OpenCode por projeto e core-only, bloqueio e diagnóstico de resíduos, dry-run por módulo, migração v0.7.20 → v0.7.21, backups, idempotência e conflitos. Não cobre update.sh contra release, escopo global, Claude Code, Linux, integrações reais ou invocação das skills por um agente. Sem alteração de código; matriz restante e C9 pendentes.

- Integração EGM 0.2.0 (incremento 25): referência fixada no commit 95a088f4348798a1e0053d026d27d9b4b81ec613. **Mudança no Claude Code global:** o instalador não instala, habilita nem altera mais plugins ou marketplaces; mostra os dois comandos com o commit fixado e retorna 2 enquanto o EGM for solicitado (`--no-egm` ou `--core-only` dispensam). Antes, instalava a branch principal upstream e reativava um plugin desabilitado. README traz instalação, atualização e conferência pelo usuário. Doctor compara plugin e candidatos OpenCode com a referência, avisa Claude Code anterior a 2.1.271, trata NaN/Infinity e versão estrutural desconhecida do manifesto como não confirmados e não repete valores livres dele. Workflow/G2 tratam revisor `not run` e `accepted trade-offs` como pendência e definem como encerrar a primeira. EGM continua opcional; OpenCode continua experimental e só 1.18.29. Revisão completa com o 0.2.0 ainda não exercitada.

- Pós TEST-0721-01 (correção bloqueante do journal, revisada após auditoria NO-GO): `reclassify` muda um CA `new` para `regression` com autorização do usuário somente quando a última tentativa Red do CA nasceu verde com alvo estável e foi rejeitada, sem Red aceito, alteração, Green, ciclo reaberto ou Red pendente; depois só aceita `regression` tipada com alvo estável. `red-reject --receipt N` rejeita exatamente um recibo (Red nascido verde ou Red não comprovado superado), sem apagar pendência de tentativa posterior. `tool-update` registra, com autorização, a transição para o ferramental instalado sem alterar o manifesto do init; após handoff exige `reopen`, e revisão, verify e handoff anteriores precisam ser refeitos antes do close. Report não expõe autorização nem justificativa. Após a auditoria R2 (NO-GO), a pendência de cada tentativa Red passou a ser individual por recibo: rejeitar um recibo não elimina outro com a mesma referência, falha de infraestrutura (exit 126 ou superior) não é rejeitável, a ordem das rejeições não afeta a reclassificação, que exige `--target-evidence` e nova tentativa após test-write/change do CA, inclusive no check histórico; no replay, `unproven` e `receipt` são ignorados como antes. Após a auditoria R3 (NO-GO), `red-reject --receipt N` grava o evento interno `red-reject-receipt`, que exige recibo válido no append e no replay, sem fallback; `red-reject` legado mantém a semântica original, inclusive com `receipt` gravado por checker anterior; falha de infraestrutura só se resolve por Red válido da mesma chave: repetição descartada, inválida ou nascida verde não a elimina, e `red-reject` dessa chave é recusado enquanto ela estiver pendente (guarda de append). Após a auditoria R4 (NO-GO): na retomada de journal legado, cada novo registro e o check/report de journal aberto consideram toda tentativa Red pendente, inclusive a que um `red-reject` antigo deixou para trás, então os gates não avançam sem Red válido da mesma chave, nem após `tool-update`; o replay de linhas gravadas e os journals encerrados mantêm o resultado original (74 journals legados com saída idêntica). `red-reject` sem `--receipt` passa a ser recusado com falha de infraestrutura pendente nos mesmos CA, mesmo sem Red nascido verde. `born_green`, `unproven` e `receipt` são validados também em `read` e `review-start`. Após a auditoria R5 (NO-GO): o verify também respeita essa pendência; em journal retomado com falha de infraestrutura que o `red-reject` antigo deixou para trás, ele é recusado antes de executar o comando e na associação de recibo de `run`, sem gravar evidência; repetir verify ou bootstrap que falhou continua permitido, e o replay de linhas gravadas não muda. Teste com histórico gravado pelo checker v0.7.20 de `migration/`, sem depender do histórico Git (o executável Git continua necessário). Limites: após um `red-reject` legado, a repetição da chave não fica vinculada em `retry_history` nem aceita `--changed-reason`; `born_green` gravado à mão em `read`/`review-start` de journal antigo passa a invalidar o replay. Schema 3 e histórico append-only preservados; replay de journals sem as linhas novas inalterado. Recuperação dos CA05/09/10/11 validada em cópia da T003 até a revisão; a revisão da cópia segue bloqueada por cinco arquivos alterados no worktree sem registro, condição anterior à correção.

- Portabilidade da revisão: política Forge permite foreground ou background com revisores distintos, contexto neutro, alvo estável, dois retornos integrais e barreira de sincronização; origem da skill efetivamente carregada conferida antes do despacho. Inclui orientação para conflitos de precedência no OpenCode. Não altera upstream nem comprova isolamento semântico. Auditoria focalizada GO, CI 447 testes no commit 8aaa4f1.
- Fingerprint: novos journals usam inventário presente explícito, estabilizando remoções e renomeações através de stage/commit, sem reinterpretar fingerprints legados. Recusa caminhos com gitlink inclusive em estágios de conflito. A conferência do índice continua distinta do alvo de trabalho. Baseline funcional ba48b41 congelada, CI 50409438847 aprovado nos três ambientes, 487 testes reportados por ambiente.
- Encerramento: resultados e limitações Greenfield Claude Code, Greenfield OpenCode core-only e Brownfield parcial estão em VALIDATION.md. MEL-109/110 e propostas do próximo ciclo permanecem no backlog. Escopo supervisionado; não confundir a decisão de encerrar o ciclo funcional com publicação confirmada.

### Limites

C9 e execução autônoma continuam sem comprovação integral; OpenCode experimental. R21-02 requer prova Light real; atualização contra releases publicadas e recarga em agentes, compatibilidade de delegação além do escopo exercitado, métricas comparáveis e R21-07 (manutenção das Actions) ainda precisam de validação/decisão. TEST-0721-03 permanece parcial. Consulte VALIDATION.md para o escopo de cada veredito; a publicação depende do CI final da consolidação e da decisão do mantenedor.

## v0.7.20 — distribuição estável para Claude Code supervisionado

- Encerramento do ciclo: CI 265 testes por ambiente, macOS/Python 3.13 e Ubuntu/Python 3.10 e 3.13, confirmado no commit ce78e84 (run 49384096603). C9 permanece reprovado na última prova real por declaração inexata sobre o plano Light. Uso supervisionado: conferir CA/plano antes de escrita e evidências finais. OpenCode e preflight experimental; não é garantia de autonomia ou autenticação. Nenhum novo delta funcional após 839be01. Consulte Releases para confirmar a publicação.

- Entrada e delegação: descrição do workflow e bloco de setup tornam explícita a invocação antes de mudanças, inclusive pequenas; revisão obrigatória no escopo autorizado quando a interface e política permitem; rota explícita /sdd-workflow e conferência de review.rounds no resumo. Nenhuma alteração de permissões ou hooks, sem garantia de roteamento automático. CI 3/3 aprovado em 839be01; prova focalizada confirmou acionamento e delegação em projeto preparado, mas reprovou C9 por declaração inexata sobre apresentação de plano Light. Ver VALIDATION.md; não implica autonomia integral.

- Revisão: `init --review-verdicts` junto a `--observe-writes`; `review-result` deriva PASS/BLOCKED dos dois pareceres originais com veredito terminal, preserva rodadas bloqueantes e impede G4 sem nova revisão válida. Seis regressões novas. CI 3/3 confirmado no commit 8dc52c2, 262/262 locais e 12/12 journals históricos reportados. Validação focalizada real positiva do mecanismo com ressalvas de acionamento, delegação, omissão de histórico no relato final e autenticidade; ver VALIDATION.md. Não autentica origem nem impede bypass deliberado. Decisão de publicação registrada em VALIDATION.md.

- Estrutura: check-structure aceita --requirements sem --tasks, conferindo formato e IDs dos CA antes de G1 em artefatos novos; três casos de regressão. Política de aprovação agrupada reforçada no início do workflow, com artefatos prontos e ordem Strict preservada; tarefa única sem aprovação de decomposição separada. Nenhum gate adicional.

- Journal: `init --observe-writes` no fluxo normal de novas execuções; `test-write`/`change` exigem caminhos relativos com diferença real de conteúdo desde o checkpoint (teste deve existir). Replay confere cadeia e relatório distingue observação de declaração legada. Não intercepta ferramentas nem prova semântica. Preserva schema 3 e journals anteriores. Seis novos testes focalizados; regressão e uso em sessão real reportados em RC-0720-final.

- Integridade: `report.review.report_files_present` indica arquivos arquivados conferidos; `full_reports` fica null quando a integralidade não pode ser comprovada, false sem arquivos. Não declarar integralidade por hash. Reforço de conferência de delta real antes de test-write/change e dos retornos originais da revisão. Não é interceptação de escrita; proteção mecânica por caminho incorporada no fluxo observado descrito acima.

- Fechamento da revisão independente: corrigir recusa de symlink com barra final/`/.`, recusar backup redirecionado, conferir conflitos também em dry-run, comparar todo o inventário revisado ao índice no preflight de entrega e restaurar a autorização de implementação quando necessária em G3. Comparação exata (inclusive `.DS_Store`) e bloqueio conservador de `sdd-design` desconhecido documentados; sem nova funcionalidade.

- Revisão focalizada R20-06: recusar BASE ou diretório skills como symlink antes de qualquer instalação, inclusive em dry-run (código 2). Dois novos testes de regressão, com preservação do destino externo. Alinha a política conservadora do instalador à do atualizador; não cria nova funcionalidade.

- R20-02 (incremento de entrega): preflight opt-in `delivery` exige recibo declarado de commit, journal atual fechado e vinculado à tarefa, documentos cobertos pelo fingerprint, escopo e bytes/modo staged correspondentes. Não autentica aprovadores, não é sandbox e não executa Git de escrita.
- R20-05: confirmação de capacidades por finalidade, reaproveitamento na sessão, modo EGM proporcional com garantia de G2 mantida, fallback nativo Untangle somente leitura e preservação opcional dos pareceres Matt. Sem mudanças nas dependências upstream.
- R20-06: preflight de conflitos no conjunto próprio antes de instalar/migrar; retorno 2 sem escrever nem executar doctor diante de conflito detectado. Snapshot integral v0.7.19 e marcadores 0.7.20 na candidata. CI offline proposta para Linux (Python 3.10/3.13) e macOS (3.13). Não há rollback transacional nem validação real da nova release.

- R20-04 (incremento 2): tabela única de gates e decisões humanas; aprovação agrupada com tratamento explícito de respostas parciais e condições, invalidação seletiva e retomada sem repetir etapas válidas. Relatório do journal opcional na retomada, sem substituir check atual ou aprovação. Autorização Git continua separada.

- R20-04 (incremento 1): separar abrangência de risco no G0, identificar produto antes de decompor, condensar roteamento às skills donas, conferir conflitos de contratos entre funcionalidades antes do G1 e corrigir diagnóstico estrutural de ID divergente (MEL-035, 085–090, 093–094). Sem novo perfil, gate, skill ou documento obrigatório.

- R20-03 (incremento 3): comando `report` somente leitura, JSON com cobertura mecânica por CA, contagem de eventos Green e comandos, estado da revisão e G4 atual/histórico. Reutiliza replay e check, distingue consistência de fechamento, não registra aprovação nem altera schema 3.

- R20-03 (incremento 2): `review-pass` aceita dois arquivos de parecer integral, preserva cópias privadas por SHA-256 e verifica integridade no replay atual e histórico. Compatível com referências anteriores; não captura pareceres bloqueantes automaticamente nem autentica revisores.

- R20-02: protótipo opt-in de preflight vinculado à tarefa, spec/plano e escopo staged; não é sandbox, não autentica aprovação humana, não substitui G4 e não executa commit.
- R20-03 (incremento 1): interface tipada para init e declarações do journal, preservando JSON legado, schema 3, fingerprints e o mecanismo de replay existente.
- Roadmap atualizado com etapas R20-01 a R20-06. VERSION 0.7.20 identifica a candidata de desenvolvimento; nenhuma mudança nas integrações externas ou nas 11 skills como conjunto.

## v0.7.19 — Workflow automático e journal de execução (pre-release)

- Workflow automático, referências seletivas, templates proporcionais, review.md único, análise Brownfield com Untangle, setup Matt integrado, verificador estrutural e journal schema 3 (MEL-029 a 084); estado de validação de cada item no BACKLOG.md.
- MEL-097 a 099: record-delivery, check --historical e journals persistentes; exercitados no TEST-0719-02 com as ressalvas do backlog.
- MEL-100: ciclos Red–Green sucessivos por CA, sem mudar o schema. Novo Red exige Green ainda válido (sem change que cite o CA nem change sem ids material ou de ambiente) seguido de test-write, com referências distintas; red-reject descarta uma tentativa por vez; change material ou de ambiente sem ids é recusado com ciclo reaberto; change que cite CA com Red tipado sem comprovação, ou sem ids, é recusado. Journals com mais de um ciclo, ou com red-reject de Red nascido verde, exigem este verificador.
- Revisão independente da MEL-100: a primeira rodada não aprovou (Red retroativo após change, descarte de Red legítimo e change sem ids encerrável); correções aplicadas; a segunda rodada aprovou com ressalvas, sem bloqueadores.
- check-structure.py exige a seção de evidências em cada tarefa: documentos sem ela passam a sair com código 2.
- Skills: sem estado transitório do Git em tarefas; conferência exata dos caminhos autorizados antes do commit.
- Limitações: depois de red-reject é preciso novo test-write; distinção de referências é textual; Red que falha ao executar só se resolve repetindo a mesma referência; a metodologia não persiste pareceres; sem validação integrada de release (MEL-101, futura).
- OpenCode: disponível como integração **experimental**, sem validação do workflow completo. Instalação e setup aprovados; no TEST-0719-06 o pedido natural não acionou o workflow e, citando-o, gates e TDD não foram cumpridos; journal inconclusivo, retomada e entrega não validadas. Dispensado como requisito de publicação da v0.7.19.
- Validação real em Claude Code (TEST-0719-02 a 05), com ressalvas: execução do Untangle não validada (MEL-041); em instalação por install.sh com conflito o sdd-workflow permanece na versão antiga: resolva e execute o instalador novamente antes de usar.
- Após a publicação: atualização real v0.7.18 → v0.7.19 por update.sh aprovada em projeto Claude Code no macOS; com conflito, o update.sh bloqueia o conjunto sem alterar arquivos. Escopo global, OpenCode, Linux e WSL não exercitados.

### Etapas do desenvolvimento

Registro das etapas na ordem em que foram escritas. O estado de validação de cada item está no BACKLOG.md e no VALIDATION.md.

- Workflow: referências sob demanda para revisão, artefatos e análise estrutural; continuidade por evidências.
- Brownfield: análise obrigatória com Untangle Codebase preferencial quando compatível, fallback mínimo sem escrita.
- Revisão: política de automação suportada, registro único, temporários e verificação focalizada sem reduzir os gates.
- Migração: snapshot íntegro da v0.7.18.
- Segunda etapa: instruções de design/contratos, scaffolds/revisão de código e integrações do setup carregadas por necessidade. Contratos de regressão apontam para os novos donos; setup não recomenda mais pasta permanente de relatórios EGM.
- Terceira etapa: templates PRD/spec/plan/task mais compactos, revisão consolidada, Mermaid proporcional e verificação mecânica somente leitura do formato canônico. Não cria gates nem substitui evidência semântica.
- Validação preparatória: corrigida a delimitação de critérios Standard no template, detecção de tarefa duplicada em duas fontes e IDs locais de outra tarefa. A regressão de arquitetura permite somente os três templates visuais explicitamente alterados.
- TEST-0719-01A: suíte anterior 102/102 aprovada no commit d9d0f57; entrega funcional relatada, mas plano curto, delegação e revisão omitidos. Ponytail estava ativo por hook; influência causal não comprovada. MEL-040: compatibilidade opcional explícita, plano Light no chat permitido, delegação efetiva antes de bootstrap/código e conclusão condicionada a G4. Sem instalação automática ou novas skills/gates.
- MEL-041: instalador padrão inclui Untangle Codebase com SHA fixado, sem executar upstream; `--no-untangle` e `--core-only` preservam opt-out e modo offline. Doctor inventaria a skill e origem registrada; cópias divergentes preservadas, falhas parciais, fallback nativo intacto. Atualizador continua core-only.
- MEL-042: `sdd-setup` prepara a configuração Matt pelo adaptador nativo quando upstream é manual-only e as consumidoras estão disponíveis com contrato conhecido. Aprovação agrupada dos diffs, tracker canônico, domínio/triagem proporcionais, preservação de instruções e reexecução sem escrita quando equivalente. Oficial manual permanece exceção; não há alteração de upstream, nova skill ou autorização Git implícita.
- MEL-043–049: sequência TDD antes de comportamento, revisão do delta material, bootstrap limpo final, handoff G4 com verificador de evidências declaradas, inventário de scaffold e referências sob demanda. Instalação distingue avisos de preparação/origem namespaced de falhas reais, mantendo diagnóstico normal. Sem novos gates/skills/artefatos permanentes.
- MEL-056–063: fingerprint conservador do worktree Git no início/fim da revisão e verificação, regressão e preparação separadas, timestamps/rejeições privadas, contexto de revisão focalizado, conferência semântica do relato e setup agrupado com escrita segura. Não prova invocação/independência, arquivos ignorados ou cópia isolada.
- MEL-050–055: journal temporário incremental com captura de comandos e logs privados, handoff e decisão explícita G4 pelo workflow, revisão focalizada conforme skill e referências antes das etapas. Modo stdin legado apenas diagnóstico. Não intercepta ferramentas nem certifica autenticidade.
- MEL-064–073: journal schema 3 com comandos tipados, test-write, evidência compartilhada, validação incremental, tentativa falha preservada e repetição por finalidade; decisões pendentes registradas e encerramento manual distinto. Preflight proporcional, scaffold sem scripts incompatíveis, reinvocação real e contexto sem ancoragem. Sem novas skills/gates/dependências.
- TEST-0719-01F: Light aprovado com ressalvas pelo relatório de auditoria; 151 testes offline reportados OK, journal consistente, G4 automático e fingerprint do commit local igual ao alvo final. MEL-074–084: setup Bash/Zsh e diff integral, diagnóstico e preferência contextual Context7 com fallback, review-pass tipado (schema 3 mantido), ajuda CLI, EditorConfig e modo de revisão conforme contrato instalado.
- MEL-097–099 (TEST-0719-02): registro pós-close restrito a metadados canônicos com snapshot prévio, fingerprint completo e check atual; check histórico explícito para journals encerrados; armazenamento privado persistente. Schema 3 legível, sem reconstruir evidências anteriores ou alterar gates.

## v0.7.18 — Atualizador de versões e migração segura (candidata)

- MEL-023: update.sh e scripts/update.py consultam as releases via GitHub CLI autenticado; seleção de versão, dry-run, bloqueio de conflitos e downgrade, validação do pacote, instalação core-only e diagnóstico.
- MEL-024: descoberta automática e numérica de snapshots anteriores, preservação de alterações locais e symlinks; snapshot integral v0.7.17 (50 arquivos das 11 skills); fluxo legado v0.6 preservado.
- TEST-05 registrado; MEL-025–028 permanecem propostas. Nenhuma mudança funcional nas skills, perfis, gates ou dependências externas; apenas metadados e marcadores de release.
- UPD-03: 86/86 casos offline aprovados em duas execuções reportadas pelo autor antes da sincronização final (114,969 s e 117,137 s); 59 regressões e 27 casos de atualização/migração. UPD-04: candidata sincronizada validada no commit 57b69c4 (86/86 em 100,396 s; sync-version --check OK). TEST-UPD-01 real pendente.
- Sem rollback transacional; usar cópia isolada. Merge, tag e publicação ainda pendentes.

## v0.7.17 — Autonomia, autorização e reprodutibilidade

- Identidade pública SDD Forge (repositório `sdd-forge`); Modular SDD permanece o nome da metodologia e dos identificadores internos. Edição de apresentação da mesma versão, sem mudanças nas skills ou snapshots.

- MEL-009/011/017: versão carregada comprovada e AGENTS.md sem estado transitório.
- MEL-010/012/013/014/015: bootstrap limpo após correções, isolamento e descarte autorizado, --no-deps condicional, limites de portabilidade.
- MEL-016: entrada mínima e políticas recuperadas sem contornar aprovações materiais.
- MEL-018/019: efeitos de scaffolds e resultados reais de correções conferidos.
- MEL-020/022: fontes alternativas e idioma configurado.
- MEL-021: autorização Git inequívoca e escopo real.
- Snapshot v0.7.16, migração segura, backlog e roadmap atualizados. Arquitetura e domínio passam à proposta v0.7.18.

## v0.7.16 — Confiabilidade e backlog

- MEL-001: evidência vinculada à revisão final do alvo e confirmação independente/humana dos Major/Blocker resolvidos; G2 pendente sem prova.
- MEL-002/007: inventário focalizado, conflitos de instruções de scaffolds, limpeza autorizada de artefatos próprios e verificação antes de G4/commit.
- MEL-003/004: evidência contextual de capacidades e handoff por dependências reais do setup Matt.
- MEL-005: orientação explícita de encerramento Stage 7, preservando relatórios e registrando desvios.
- MEL-006: releitura literal do documento gravado antes de G1 e após correções.
- MEL-008: remoção de duplicação específica de orientação Matt; referência ao contrato proprietário; deduplicação ampla permanece em avaliação.
- BACKLOG.md, ROADMAP.md, snapshot v0.7.15 e testes de regressão. Nenhuma skill, gate ou perfil novo.

## v0.7.15 — Ambiente Docker e monorepo proporcional

- Docker/Compose obrigatórios em todos os perfis para a aplicação, sem runtimes no host e sem fallback nativo.
- Setup define estrutura conforme arquitetura: aplicação única na raiz, Full Stack independente em monorepo, serviços sem frontend fictício. Compose raiz direto ou `include` por módulo; Brownfield preserva equivalentes e migração autorizada.
- Doctor inventaria Docker/Compose e arquivos raiz, distinguindo pendência de execução de erro de instalação; daemon e configuração exigem validação contextual.
- Workflow, spec, plano e implementação verificam a política, bootstrap containerizado, dependências, testes e G4. Nenhum gate ou skill novo; HLD, LLD e roadmap preservados funcionalmente.
- Migração segura desde v0.7.14 com snapshots integrais, mantendo as migrações anteriores e cópias locais modificadas.

## v0.7.14 — Consolidação e estabilização

Base Codex v0.7.13; referência Claude v0.7.13, conforme DEBATE.md.

- C-08: doctor lê versão explícita em cabeçalhos legados quando não há marcador; mantém UNKNOWN sem declaração.
- C-13: autorização local por feature com registro canônico em tasks.md, escopo, data, evidência, revogação e checagem após G4.
- X-10: separa re-auditorias nativas de execuções por gate; mantém bloqueios e checagem final focalizada.
- X-12: valida referências literais a arquivos internos nas skills, com teste negativo.
- C-14: informa comando namespaced e opção local; compara diretórios completos, sem assumir precedência.
- X-11: diretiva EGM em linha própria quando confirmada. Terminologia Light/Standard/Strict consistente no workflow.
- Migração: snapshots integrais das duas variantes v0.7.13, sem metadados macOS do ZIP. Preserva v0.7.11/v0.7.12, arquivos modificados e symlinks.
- Mantém 11 skills, templates canônicos, gates e versões externas; HLD/LLD/roadmap só atualizam release.
- Testes: 18 originais e 10 novos; veja VALIDATION.md.


## v0.7.13 — Simplificação e integração

Base: distribuição v0.7.12, com snapshots intactos v0.7.11 (versão exercitada no projeto de validação) e v0.7.12. Alterações fundamentadas na proposta consolidada revisão 2 e nos VAL-001–VAL-023 fornecidos pelo autor. O pacote não é uma alteração direta ao projeto `sdd-test-claude`.

| Módulo | Alteração | Registros relacionados |
| --- | --- | --- |
| sdd-workflow | Seleção proporcional sem subperfis; handoff/retomada; verificação versus aprovação; agrupamento de decisões; integração EGM/Matt, limite de revisão, materialidade e defeitos de outra tarefa; política opcional de commits | 002, 006, 008, 011, 013–015, 018–023 |
| sdd-setup | Configuração durável, comandos/respostas para invocação manual, tracker Other, EGM artifact directory, opção de política Git local | 002, 005, 006, 023 |
| sdd-doctor | Inventário de manifestos/configuração Claude e caminhos candidatos por agente; versões, origem e metadados de invocação; avisos de estado transitório | 001–004 |
| sdd-prd | Reutilização de decisões de produto por ID, PRD equivalente na spec, aprovação agrupada | 008, 013, 023 |
| sdd-spec | Checklist de contratos proporcional, rastreabilidade por ID, patches conferidos, aprovação agrupada | 010, 012–014 |
| sdd-tasks | Condições externas, distinção novos/regressão, índice enxuto, primeiro plano condicional à decomposição | 016, 021–023 |
| sdd-plan-task | Plano proporcional, regressões verdes, refatoração conforme tdd, exceções de outro dono | 017, 018, 021–023 |
| sdd-implement | Filtro de arquivos do code-review, nova revisão por materialidade, evidência TDD fiel, política explícita de commit | 018–020, 022, 023 |
| sdd-hld, sdd-lld, sdd-roadmap | Apenas atualização dos marcadores de versão; referências e templates preservados byte a byte | 001 |
| Pacote | VERSION, DEPENDENCIES, sincronização de versão, migração das onze skills v0.7.11/v0.7.12, testes offline, README e relatório de validação | 001, 003, 004 |

### Invariantes

Sem novas skills, perfis, gates ou caminhos canônicos de produto. Strict continua exigindo G2, tarefas individuais e G3 explícito por tarefa; sem implementação antecipada. `task.md` e `plan.md` separados e `tasks.md` canônico. Nenhuma skill externa modificada. Relatórios EGM nativos preservados. Nenhum commit/push/merge da distribuição realizado.

### Validação

Ver VALIDATION.md. A versão não foi exercitada em sessões reais de Claude Code/OpenCode. Não confundir verificação estática e testes de instalação com validação comportamental das skills. Compatibilidade nativa de EGM em OpenCode V2 não presumida.
