# Validação — SDD Forge v0.7.19 (candidata)

## TEST-0719-02 — encerramento, aprovado com ressalvas

Greenfield Standard, Claude Code; commit final 9c5a1ef no projeto de validação. F001 a F003 entregues. Validação final V1 em instalação limpa, antes do commit final: CA-001 a CA-017 passaram, 43 testes/334 asserções, 1 teste de concorrência/22 asserções, 66/66 verificações de contrato. O journal V1 fica PENDENTE por desenho (sem revisão nem verify). Seis journals de tarefa com check --historical ATENDIDO, conferidos em cópias na auditoria.

Ressalvas: quatro defeitos da aplicação fora dos critérios, não corrigidos (UTF-8 inválido em name, byte NUL, mensagem 422 em inglês, page fora do intervalo); CA-013 contraditório na spec; execuções citadas fora do journal; commit com 18 arquivos para 17 autorizados; revisores em segundo plano; skills donas de HLD/LLD/roadmap não invocadas; segundo Red por CA recusado (MEL-100). Não cobre Strict, G2, Brownfield, OpenCode nem migração.

## Correção MEL-100 e achados 5, 6 e 9 — offline

Base 65d09c9, alterações não commitadas.

Primeira versão: 182 testes OK e seis journals idênticos. A revisão independente Standards e Spec (dois subagentes de contexto limpo, em segundo plano, mutação parcial) **não aprovou**: Red retroativo após change (A1), descarte que apagava o Red legítimo (S1), change sem ids encerrável por red-reject (S2), rename invisível na conferência de commit (S3), critério de título divergente do close (S4), testes negativos sem conferir o motivo (M1) e inconsistências documentais. Pareceres preservados fora do repositório.

Correção: testes antes, com falha pelo motivo esperado nos casos A1, S1, S2, S3 e S4; testes negativos passaram a conferir a mensagem; teste de ordens de eventos (até seis) com oráculo independente. Suíte completa: 194 testes, OK. Seis journals do TEST-0719-02 e o V1, em cópias, com a mesma saída da base no check --historical; originais inalterados. Orientações 6 e 9 verificadas apenas textualmente.

Segunda revisão independente, alvo d0322320 (diff sobre 65d09c9), Standards e Spec sem mutação: **aprovada com ressalvas, sem bloqueadores**, aceita pelo usuário. Suíte completa sobre o alvo: 194 testes, OK. Ressalvas não bloqueantes, sem correção na v0.7.19: diagnóstico do check-structure.py com ID divergente (MEL-035) e red-reject com Red que falhou ao executar pendente (MEL-100). Depois da revisão, só documentos mudaram. Os revisores não reexecutaram a suíte completa nem testaram sessão real de agente.

## Matriz antes da publicação

| Cenário | Situação |
| --- | --- |
| Light Greenfield (TEST-0719-01F) e Standard Greenfield (TEST-0719-02) | Cobertos com ressalvas, em verificador anterior |
| Retomada em Claude Code | Exercitada no TEST-0719-02 |
| Múltiplas fatias TDD em sessão nova (MEL-100) | Pendente, obrigatório |
| Brownfield com Untangle; Strict com G2 e EGM | Pendente, obrigatório (pode ser um único cenário) |
| Migração real v0.7.18 → v0.7.19 | Pendente, obrigatória (só offline) |
| OpenCode (setup, retomada) | Pendente; só sai com dispensa registrada pelo usuário |
| Paralelismo, PR, renderização Mermaid, tokens, seleção Context7 | Podem seguir como limitações declaradas |

---

## Histórico v0.7.18

## UPD-03 — evidência de 11/12/2026

Log fornecido pelo autor na branch feature/generalize-migrations antes da sincronização de VERSION. O SHA local e as versões de Python/Bash não constam do log. A branch remota de referência antes da preparação era 08b041b19922c93e68f51f24ced4d855e4a346e4; não é possível comprovar que o checkout local tinha exatamente esse SHA.

| Suíte | Aprovados |
| --- | ---: |
| Distribution | 18 |
| Consolidation | 10 |
| Environment | 8 |
| Reliability | 11 |
| Autonomy | 12 |
| Update | 16 |
| Migration Discovery | 8 |
| Migration Integration | 3 |
| Total | 86 |

Duas execuções completas: 86 casos em 114,969 s (OK) e 86 casos em 117,137 s (OK). Execuções focalizadas: descoberta 8/8 (0,275 s), atualizador 16/16 (4,199 s), integração 3/3 (4,326 s). O prompt reporta OrbStack. A mensagem CONFLITO de sdd-spec é intencional no teste de preservação de conteúdo modificado, que terminou OK.

Integração: instalador Bash real em diretório temporário, candidato sintetizado v0.7.18, snapshot v0.7.17, CLIs simulados, doctor desativado nos três casos. Verifica migração por projeto nos dois agentes, backups, idempotência, preservação de skill externa e bloqueio por alteração local. Não comprova download da release privada, Docker/agent reais ou recarga de sessão.

## UPD-04 — preparação da candidata

VERSION, metadados do doctor, README e marcadores das 11 skills sincronizados para v0.7.18. Snapshot v0.7.17: árvore Git 76701f2565771b127f1489489e9165a64e58040e (50 arquivos). Conteúdo metodológico preservado. Os 86 resultados anteriores não são atribuídos ao commit sincronizado. A reexecução final reportada está registrada abaixo.

```bash
python3 scripts/sync-version.py --check
bash -n install.sh
bash -n update.sh
bash -n scripts/migrations.sh
python3 -m unittest discover -s tests -v
```

### Resultado final — aprovado offline

- Commit testado: `57b69c416ae624fabe1b85294101bb99bc55a743`.
- Branch: `feature/generalize-migrations`; `git status --short` sem saída antes da suíte.
- VERSION: `0.7.18`; `python3 scripts/sync-version.py --check`: consistente.
- Comando: `python3 -m unittest discover -s tests -v`.
- Resultado: `Ran 86 tests in 100.396s` — `OK`. Zero falhas reportadas. O conflito de sdd-spec é esperado no teste de preservação.
- Evidência: log fornecido pelo autor, não reexecução independente. Três execuções completas de 86 casos aprovadas; não representam 258 casos distintos.

A atualização documental posterior não altera código, snapshots, testes ou skills. O SHA testado é o acima. A pre-release foi publicada e o resultado de TEST-UPD-01 está na seção seguinte. Não extrapolar testes offline para agentes reais.

## TEST-UPD-01 — atualização real aprovada no escopo de projeto Claude Code

Evidências reportadas pelo autor, não execução independente. Release v0.7.18 publicada como pre-release, tag apontando para `d0f5766be77fa89ff6df64fccfece135fa4e57f1`. Ambiente macOS/OrbStack 29.8.2; Git 2.48.1, Claude Code 2.1.345 na migração e 2.1.346 na repetição, Compose 5.5.0, plugins Matt 1.3.1 e EGM 0.1.1 inventariados. Instalação por projeto isolado com --core-only.

| Critério | Evidência reportada | Resultado |
| --- | --- | --- |
| Seleção e download reais | v0.7.17 detectada; pre-release v0.7.18 selecionada; SHA da release resolvido | Aprovado |
| Dry-run | Duas reproduções controladas a partir da cópia da baseline v0.7.17, 11 MIGRÁVEL, código 0 em ambas; 3,5 s e 3,4 s no prompt | Aprovado |
| Preservação no dry-run | diff -qr da árvore .claude e diff do CLAUDE.md contra a baseline: 0 após as duas simulações | Aprovado |
| Migração real | 11 MIGRÁVEL, 11 módulos arquivados, instalação concluída com código 0 | Aprovado |
| Integridade da instalação | Comparação recursiva das 11 skills contra checkout da tag v0.7.18: 11 OK | Aprovado |
| Integridade dos backups | 11 diretórios de backup comparados recursivamente contra a distribuição v0.7.17: 11 OK | Aprovado |
| Preservação | Skill externa de teste e CLAUDE.md comparados com baseline: diff retorna 0 | Aprovado |
| Doctor durante atualização | 0 erros, 0 avisos, código 0, com Matt/EGM opcionais no core-only | Aprovado |
| Idempotência | Segunda execução documentada: 11 IGUAL, 11 Já instalado, código 0; diff -qr da árvore .claude contra after-first: 0; 6,7 s no prompt | Aprovado |
| Sessão real | Doctor v0.7.18 carregado da instalação local; 11 skills listadas na sessão, sem colisões identificadas | Aprovado representativamente |

Limites: a evidência do dry-run é uma reprodução controlada posterior, não o log original. A consulta de release foi comprovada pelo atualizador; não foi apresentado log separado do comando --check. O carregamento efetivo do conteúdo das outras dez skills permanece NÃO VERIFICADO e será conferido durante uso comportamental autorizado (TEST-06 a TEST-09), sem invocá-las apenas para provar versão. O Doctor completo da sessão reportou 0 erros e 3 avisos/código 2, relacionados a configuração Matt, revisão EGM ainda não exercitada e ausência de commit base conforme relato; não demonstram falha da migração. O diagnóstico core-only da atualização e repetição retornou 0 erros/0 avisos. A presença dos plugins não prova execução/isolamento nem integridade byte a byte dos plugins globais. Escopo global e OpenCode reais, atualização com conflitos reais, gates e comportamento dos agentes continuam fora da aprovação; conflitos foram cobertos offline. Sem rollback transacional.

Decisão: TEST-UPD-01 aprovado no escopo acima, sem necessidade de alterar a versão, código, skills ou tag publicada. Próximo: TEST-06 — Encurtador Greenfield Standard. Preserve os projetos de teste e evidências; não extrapole a aprovação para ambientes não exercitados.

---

## Histórico v0.7.17

Base: ZIP v0.7.16 preservado; mudanças motivadas pelos relatos TEST-03 (VAL-027 a VAL-035) e TEST-04 (VAL-001 a VAL-015, numeração local). O TEST-03 reportou commit df54f24 e validação Docker real no OrbStack; TEST-04 reportou commit 1f06191, bootstrap em cópia limpa, conflito de scaffolds evitado, Context7 indisponível, instruções transitórias e autorização ambígua por `continue`. Esses relatos não são uma execução independente nesta distribuição.

## Edição de identidade SDD Forge

Mesma versão 0.7.17; skills e snapshots de migração comparados byte a byte com o ZIP original, sem diferenças. Atualizados títulos públicos, README, banner do instalador e sincronização do título; adicionado `.gitignore`. Reexecutados 14 casos offline (5 Distribution e 9 AutonomyPolicy), todos aprovados, além da sintaxe Bash e sincronização de versão. Os 59 casos abaixo são o histórico da distribuição original, não uma nova execução integral. Nenhum agente real, Docker ou repositório remoto foi executado nesta edição. Licença de distribuição ainda não definida.

## Resultados offline

59/59 casos passaram: Distribution 18, Consolidation 10, Environment 8, Reliability 11 e Autonomy 12. As suítes foram executadas separadamente; Distribution foi interrompida por timeout após 16 casos OK e os dois finais passaram em execução separada. Autonomy inicialmente falhou por uma expectativa textual imprecisa (`não gravar` versus `nem gravar`), corrigida antes da repetição integral de 12 casos OK. Consulte TEST-RESULTS.txt. Os novos casos incluem 9 contratos textuais e 3 casos de migração real de arquivos em ambiente simulado, não testes comportamentais de modelos.

## Escopo e limites

MEL-009 a MEL-022: regras incorporadas, MEL-012 parcial (portabilidade depende de execução real). MEL-001/005 e handoff manual Matt ainda pendentes de prova real; MEL-008 parcialmente tratado anteriormente. A autorização Git é política instrucional, não um bloqueio técnico. Docker real, macOS/Linux/Docker Desktop, HLD/LLD/roadmap, OpenCode e revisão independente não foram executados nesta atualização. Nenhum projeto original, plugin externo, dependência ou integração foi alterado. Não se afirma que um agente obedecerá às regras até teste de sessão real. O plano de validação segue TEST-05 com prompt curto; arquitetura/domínio foram deslocados para proposta v0.7.18, condicionada a evidências de TEST-06/07.

## Reproduzir

```bash
python3 scripts/sync-version.py --check
python3 -m unittest discover -s tests -v
```

---

## Histórico v0.7.16

# Validação da distribuição v0.7.16

Base: ZIP v0.7.15 extraído em diretório de trabalho separado. Snapshot integral das 11 skills v0.7.15 conferido byte a byte. Nenhum projeto do usuário, pacote original ou integração externa foi alterado. Escopo: MEL-001 a MEL-007 e redução pontual da duplicação MEL-008; BACKLOG.md e ROADMAP.md na raiz da distribuição.

## Resultados desta versão

- 47/47 casos passaram em quatro suítes offline executadas separadamente em paralelo: Distribution 18, Consolidation 10, Environment 8, Reliability 11. Consulte TEST-RESULTS.txt.
- Reliability: oito verificações textuais dos contratos de confiabilidade/backlog e três testes de migração (Claude Code, OpenCode, preservação de cópia modificada). Estes testes textuais não comprovam execução real das regras por modelos.
- Sincronização de versão, referências internas, sintaxe Bash e preservação funcional das seis skills não afetadas (HLD, LLD, roadmap, PRD, tasks e plan-task), além de DEPENDENCIES idêntico: OK.
- Nenhuma skill, gate ou perfil novo. Docker obrigatório e monorepo proporcional preservados.

## Limitações

Não houve execução real de Claude Code, OpenCode, EGM, Matt Pocock ou Docker nem revisão independente por outro agente. Testes de agentes e Docker usam simuladores; o reforço do G2 e demais regras é instrucional, não um bloqueio técnico do runtime. O Doctor contextual examina capacidades; o script estático não certifica suporte da interface. MEL-008 foi tratado pontualmente, não por auditoria completa. G2 corrigido, setup interrompido, scaffolds e saídas temporárias exigem teste real; Docker, Brownfield, paralelismo, HLD/LLD/roadmap e perfis não exercitados também permanecem pendentes. Não extrapole o relato Hello World para todos os projetos.

## Reproduzir

```bash
python3 scripts/sync-version.py --check
python3 -m unittest discover -s tests -v
```

---

## Histórico da validação v0.7.15 (registro anterior)

# Validação da distribuição v0.7.15

Base: ZIP v0.7.14 preservado. Escopo: ambiente Docker obrigatório, estrutura proporcional, Compose modular, migração e diagnóstico. Nenhum projeto do usuário nem skill externa foi alterado.

## Resultados locais

- 36 casos aprovados: 28 regressões da v0.7.14 e 8 novos. A execução paralela inicial atingiu o limite de tempo após 15 casos da suíte Distribution terem concluído com OK; os 3 restantes foram executados separadamente e passaram. Consolidation (10) e Environment (8) terminaram integralmente com OK. Não se afirma uma única execução completa sem timeout. Consulte TEST-RESULTS.txt.
- Novos casos: política presente nas etapas, estrutura proporcional, Docker indisponível antes/depois da configuração, Compose moderno e inventário somente leitura, Compose v1/nomes concorrentes, migração v0.7.14 nos dois agentes simulados (com idempotência e backups íntegros), preservação de alterações locais.
- Verificações: sincronização de release, referências internas, sintaxe Bash e preservação funcional de HLD/LLD/roadmap. Snapshot v0.7.14 comparado byte a byte com o ZIP de origem.

## Limitações

Linux, CLIs de agentes e Docker simulados, sem daemon Docker neste ambiente. Os testes não comprovam que o agente seguirá as instruções em sessão real, nem build, rede, volumes, hot reload ou resolução real de `include`. A política é instrucional; não é um sandbox que impede comandos nativos. O Doctor apenas inventaria CLI/Compose e nomes de arquivos, não executa containers nem consulta daemon remoto. Contexto autorizado, daemon e configuração devem ser verificados durante o trabalho. A validação real Brownfield Docker e OpenCode continua pendente. Não houve revisão independente por outro agente. Sem mudanças nos projetos originais.

## Reproduzir

```bash
python3 scripts/sync-version.py --check
python3 -m unittest discover -s tests -v
```

---

## Histórico da validação v0.7.14 (registro anterior)

# Validação da distribuição v0.7.14

## Origem e escopo

Base: ZIP v0.7.13 com `DEPENDENCIES`, `scripts/sync-version.py`, `VALIDATION.md` e 18 testes (variante Codex). Referência: ZIP recém-enviado v0.7.13 com `scripts/verify.sh` (variante Claude). As duas distribuições foram inspecionadas diretamente em cópias temporárias; não foram modificadas. O pacote v0.7.12 original também foi comparado com seu snapshot, sem diferenças de conteúdo. Nenhum projeto do usuário, plugin instalado, commit ou push foi alterado.

## Resultados locais

- 28 casos automatizados passaram: os 18 testes originais (um texto esperado atualizado para refletir comparação do diretório completo) e os 10 novos. A execução conjunta atingiu o timeout do ambiente após 20 casos concluídos com OK; os 8 restantes foram executados separadamente e passaram. Não se afirma uma única execução completa sem timeout.
- Novos casos: referências internas e detecção de referência ausente; consistência textual da autorização de commits e dos limites EGM; cabeçalhos legados v0.7.11 e v0.7.13 Claude; comandos namespaced e distinção de diretórios com conteúdo diferente; migração das duas variantes v0.7.13 com confirmação dos backups e idempotência; preservação de cópia local modificada.
- Casos originais: instalação em projeto Claude/OpenCode e global Claude, dry-run, idempotência, migrações v0.7.11/v0.7.12, preservação de cópia alterada/symlink, inventário de paths/plugins/versões, escopo de plugins e override do projeto, manifesto corrompido, estado transitório e artefatos futuros ausentes.
- `sync-version.py --check`, sintaxe Bash e comparação de HLD/LLD/roadmap com v0.7.12 (exceto versão): OK. Os dois novos snapshots são cópias dos 11 módulos de cada variante, excluindo metadados de empacotamento macOS.

## Limitações

Testes executados em Linux, em diretórios temporários, com CLIs Claude/OpenCode simuladas. Não houve instalação externa pela rede nem execução real de agentes, TDD, EGM, gates ou revisão LLM independente. As regras de autorização de commits e revisão EGM foram verificadas textualmente, não como comportamento de agentes. O inventário de plugins é baseado em configuração/manifesto e não comprova carregamento, precedência ou isolamento real. Cabeçalho de módulo legado não prova a versão do pacote inteiro; módulos sem marcador ou cabeçalho de versão continuam UNKNOWN. O detector de referências cobre caminhos literais `references/`, `templates/`, `scripts/` com extensões md/sh/py, não caminhos dinâmicos. O teste v0.7.13 Claude foi executado com Claude simulado, e o v0.7.13 Codex com OpenCode simulado; não foi exercitada toda a matriz de migração. A migração preserva por segurança cópias com diferenças locais, inclusive arquivos adicionais.

EGM 0.1.1: suporte a `Step: 7` foi reportado na validação anterior; confirme na versão instalada e preserve relatórios nativos. OpenCode V2 não validado. A política Git por feature exige autorização explícita registrada, não decorre da instalação ou setup. Ganho de produtividade e redução de pausas continuam pendentes de teste real. Brownfield, risco alto, paralelismo, HLD, LLD e roadmap ainda precisam de validação funcional.

## Reproduzir

```bash
python3 scripts/sync-version.py --check
python3 -m unittest discover -s tests -v
```

Use um novo projeto para validar o mesmo CLI Strict da v0.7.11, depois Brownfield Standard e OpenCode. Compare volume documental, aprovações, chamadas manuais, defeitos e critérios verificados; preserve o projeto original como evidência.

## v0.7.19 — TEST-0719-01, regressão do setup Matt (MEL-042)

Pendente de execução em Claude Code e OpenCode. Use novo projeto isolado, Ponytail ativo no cenário Claude e Matt instalado na revisão fixada (instalação padrão com `--no-egm --no-untangle` para isolar Matt, ou `--core-only` somente se a origem Matt já disponível na sessão for confirmada). Confirme release/origem carregados. Não reutilize projeto do teste anterior.

- Execute somente sdd-setup. Para upstream manual-only e contrato conhecido, espere proposta nativa com tracker SDD, domínio proporcional e triagem apenas se disponível; aprovação agrupada dos diffs, sem exigir slash Matt adicional. Confira os arquivos e ponteiro canônico. Não autorize Git por inferência.
- Repita setup sem mudanças: nenhum arquivo regravado ou bloco duplicado. Em fixture separada, preserve configuração existente válida; conflito ou revisão incompatível deve gerar decisão/pendência, não sobrescrita. Se Matt ausente ou dispensado, não crie configuração fictícia.
- Reinicie se necessário e envie o pedido original de GET /api/hello sem nomear perfil ou workflow. Confirme acionamento automático, plano curto, delegação sdd-implement, seams confirmados, TDD, revisão com baseline autorizado ou alternativa autorizada, Docker, evidências e G4. Não confunda arquivos de configuração com execução real das consumidoras.
- Registre intervenções humanas, invocações, referências, tempo/tokens quando disponíveis e limitações. Compare com TEST-0719-01A; a instalação Matt é uma variável adicional quando não estava disponível no teste anterior. Testes estáticos não comprovam comportamento.

## TEST-0719-01B — evidência e correções MEL-043–049

Commit 5f5c607: usuário executou 111 testes offline, OK (137,093 s). Instalação real Claude por projeto: 11 módulos, Matt e Untangle instalados; EGM global permaneceu configurado apesar de --no-egm. Setup Matt nativo executado com baseline local autorizado. Auditoria: workflow/implement/code-review locais invocados, dois eixos, Ponytail hook full; TDD omitido, revisão do delta e bootstrap limpo final omitidos, G4 não comprovado. Influência causal de Ponytail não demonstrada. Preservar o projeto, sem reconstruir Red.

Repetir em novo projeto TEST-0719-01C com mesmas integrações, setup e prompt natural. Confirmar plano/CA antes de escrita, seams, invocação TDD, Red/Green, referências sob demanda, revisão de todo delta ativo, revisão focalizada após correção material, bootstrap limpo final, handoff e verificador de execução. Confirmar saída 0 de instalação íntegra com avisos de preparação, saída 2 para conflito/instalação parcial, doctor normal inalterado. Registrar resultados reais, inclusive limitações. O verificador testa consistência de eventos declarados, não intercepta ferramentas nem prova que o agente os executou. Não publicar antes de validação real dos cenários restantes.

## TEST-0719-01C — evidência e correções MEL-050–055

Commit ebbc48c: 119 testes offline OK (164,038 s), reportados pelo usuário. Setup real com baseline 4b1712b, 0 erros/6 avisos; TDD local invocado, seams confirmados, Red exit 1 e Green exit 0; quatro subagentes em duas rodadas, bootstrap isolado relatado, verificação final exit 0. Auditoria: 404 não capturado, bootstrap composto sem exits individuais, segunda revisão por prompts livres, referência verificacao lida tarde, JSON retrospectivo aceito, sem handoff/decisão G4. Ponytail ativo via hook, influência causal não comprovada. G4 pendente; não reconstruir histórico.

TEST-0719-01D: repetir em projeto novo com mesmas integrações e prompt natural. Verificar journal criado antes do scaffold, registros incrementais, logs e exits reais por passo, referências antes das etapas, dois pareceres e reinvocação no delta, handoff e close pelo workflow. Testar interrupção, falha, adulteração acidental de log, rejeição de exit declarado, reabertura e fechamento. Journal não é inviolável nem intercepta ferramentas; verificar adesão real do agente. Context7 permanece pendente; não alterar durante comparação. Sem publicação antes da matriz real.

## TEST-0719-01D — evidência e correções MEL-056–063

No commit b1d232e, 128 testes offline passaram (150,871 s). Sessão Light 01D: workflow/implement/TDD/review invocados; journal antes do scaffold, 63 entradas e 20 logs; Red/Green reais, bootstrap isolado, close ATENDIDO e commit local autorizado 28ead52. Auditoria identificou correções finais sem nova revisão, Green usado para regressão, segunda revisão sem reinvocar skill, preparação fora do wrapper e relato contraditório de /up. G4 metodológico não aprovado. Quatro subagentes reportaram 185.801 tokens; sessão principal não mensurada. Setup precisou intervenção e corrigiu geração incorreta antes do commit.

TEST-0719-01E: repetir cenário com mesmas integrações e prompt natural. Confirmar review-start anterior à invocação, fingerprint de arquivos rastreados/não ignorados, regressão separada, rejeição de delta após revisão/handoff, comandos finais com alvo estável, preparação capturada, rejeições preservadas, relato coerente e conferência workflow. Comparar tokens por eixo e duração reportada, sem sacrificar cobertura. Setup deve propor diff integral, G0–G4, ignore e baseline agrupados, sem intervenção corretiva. Testar limites (arquivos ignorados, symlinks/submódulos, sem Git, cópia isolada); alternativa manual autorizada quando necessário. Não reconstruir journals antigos. Validação real e publicação pendentes.

No commit 993e97c, usuário reportou 141 testes offline OK (180,141 s). TEST-0719-01E: setup sem intervenção corretiva, baseline 11f3ee0; workflow/implement/tdd/code-review invocados, Ponytail hook full, Context7 sem cota. Auditoria relatou 77 entradas, 26 logs, quatro rejeições, dois descartes, 6m28s entre init e rejeição final, quatro revisores (176.355 tokens, principal desconhecido). Red 404 e Green reais; registro de escrita de teste como change antes de Red e CA3 sem Red rejeitaram handoff; fingerprint final consistente, segunda revisão sem reinvocar skill, bootstrap isolado exit 0, scripts setup/dev incompatíveis e README contraditório com /up. Alternativa manual autorizada apenas no chat, journal aberto sem close, sem commit. G4 metodológico não aprovado. Não reconstruir evidências.

TEST-0719-01F: repetir cenário em projeto novo, prompt natural, Ponytail e integrações mantidos; registrar mudança de Context7 se autenticado. Validar schema 3, test-write, Red/Green compartilhado somente com cobertura real, rejeição imediata sem contaminar histórico, preparação tipada por comando, falhas preservadas e retry, preflight, reinvocação code-review e contexto independente, bootstrap/verify no alvo, handoff/close automático. Testar alternativa manual separadamente, não usá-la para aprovar 01F. Comparar tokens e intervenções observados. Regressões novas ainda não executadas; não publicar antes da matriz real.

## TEST-0719-01F — Light aprovado com ressalvas

Commit 47ed5c1: usuário reportou 151 testes offline OK (201,104 s). Setup baseline 695ee3b, 7 arquivos, doctor 0 erros/6 avisos; conferência de destinos incompleta por expansão escalar Zsh, corrigida antes do Git, não comprovada antes da escrita. Proposta integral exigiu intervenção. Sessão Greenfield Light: workflow/implement/tdd e code-review duas vezes; Ponytail full por hook, Context7 uma falha de cota e fallback ao código instalado. Versão em disco 0.7.19, release efetivamente carregada não comprovada pela auditoria.

Relatório de auditoria somente leitura fornecido pelo usuário: schema 3, 88 linhas, 24 comandos (Red exit 1 esperado, demais 0), duas rejeições (formato de reports e CA2 manual ausente antes de verify), um erro de CLI verify --ca fora do journal. Red/Green compartilhados CA1/CA3, asserção Content-Type acrescentada após Green com regressão, preflight não detectou indentação Compose. Dois eixos em duas rodadas; modo background divergiu do foreground upstream. Bootstrap limpo com build --no-cache, 2 testes/5 asserções, HTTP real 200 application/json e corpo equivalente. Rotas implícitas /up e storage GET/PUT mantidas. Handoff, check consistente e close ATENDIDO sem exceção manual; fingerprint final aa21ef87d99cae4f8b5eddda68d0c2ec42d94a18f13c1ed0dd50dc9a19ae4902 coincide com commit local autorizado 9e820a7, sem push. Journal 8m29s; 183.451 tokens de quatro revisores, 91,3s somados; sessão principal desconhecida. Relato não substitui inspeção direta de logs originais; limpeza de temporários/imagens não confirmada. G4 não exige reinvocação do workflow nem outro agente só para fechar; independência exigida dos revisores. Não fabricar Red para cobertura acrescentada ao comportamento existente.

MEL-074–084: ajustes de setup, política contextual Context7, review-pass tipado e ajuda CLI, preflight e contrato de revisores. Testes offline adicionados, ainda não executados nesta revisão. Não alteram credenciais, configuração MCP pessoal, skills upstream, schema 3 ou gates. Testes estáticos não comprovam seleção real de MCP. Verificação focalizada: em sessão nova, identificar MCPs expostos, preferir autenticado identificável, consultar documentação pertinente uma vez; em caso de falha, não repetir instância e registrar fonte alternativa. Não exigir nova execução completa do Light; validar correções também no próximo cenário.

## TEST-0719-02 — Greenfield Standard (próximo)

Após regressão offline e verificação focalizada Context7, criar projeto isolado, instalar a candidata, executar setup com decisões agrupadas, diff integral e baseline autorizado. Reiniciar se necessário. Enviar pedido natural de produto com múltiplas features e contratos compartilhados, sem nomear perfil, skills ou artefatos. Verificar classificação por risco, Discovery e brief, HLD/LLD proporcionais, roadmap ordenado por dependências, PRD/spec/tasks por feature conforme necessidade, G1/G3 e revisão G2 quando aplicável, autorização e execução incremental, Docker, TDD, revisão de código e G4. Não exigir documentos vazios nem criar arquitetura sem requisito. Medir tempo, intervenções, contexto e tokens observáveis. Preservar evidências e projetos anteriores; não publicar release antes da matriz restante.

### TEST-0719-02 — interrupção controlada após F001

Commit 30b9941: autor reportou 156 testes offline OK (211,992 s). Greenfield Standard: setup baseline 81d4699; agente inicialmente agrupou produto em uma feature, depois reavaliou por decisão do usuário e produziu brief, roadmap, HLD, LLD e três specs. F001 concluída funcionalmente (T002: 18 testes/71 asserções, Pint, HTTP 404/405, duas rodadas de revisão; background em desacordo com contrato upstream). Após close da T002, atualizações de tasks.md e roadmap.md invalidaram check atual (exit 1); comparação em memória relatou que restaurar ambos reproduz alvo revisado 6cdaa592fdf4. Contradição confirmada entre SKILL.md e verificador. Evidências preservadas em diretório fora do projeto conforme relato (permissões não demonstradas), incluindo journals/logs T001/T002, dez pareceres, baseline T001, patch T002 e spec original. Commit local autorizado 0e73a9c em feature/F001-categorias, sem push/merge; F002 planejada, G3 pendente, sem código. Não afirmar G4 atual válido pelo commit.

MEL-097–099: snapshot de registros canônicos no close, record-delivery com delta restrito e check atual, check --historical somente de close ATENDIDO com logs íntegros, armazenamento privado persistente. Sem excluir arquivos do fingerprint ou reconstruir journals antigos. Testes novos ainda não executados nesta revisão. Antes de retomar: executar regressões offline, atualizar skills no projeto sem sobrescrever alterações locais, recarregar sessão, conferir journals históricos originais/preservados e delta real até baseline 0e73a9c, registrar limitações e verificar regressões atuais. Não criar snapshot retroativo. F002 exige aprovação do plano atual. Exercitar close/record-delivery/check com duas tarefas sucessivas, alteração material rejeitada, histórico após nova tarefa e retomada após limite de uso. Não publicar antes da matriz real.
