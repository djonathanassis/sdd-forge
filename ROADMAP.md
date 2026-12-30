# Roadmap — SDD Forge

## Ciclo v0.7.23 — Efficiency, Simplicity & Integration Stability

Autorizado em 2026-12-30, na branch `feature/v0.7.23`, a partir da `main` em `60a945f` (código idêntico ao da tag `v0.7.22`). Objetivo: metodologia simples, confiável e produtiva, com limitações transparentes. I1 a I7 concluídos, o I7 com ressalvas; I8 publicado em 2026-12-30. O ciclo de desenvolvimento da v0.7.23 está encerrado.

| ID | Incremento | Backlog | Critério de avanço | Estado |
| --- | --- | --- | --- | --- |
| I1 | Diagnóstico e baseline de produtividade | MEL-103, MEL-063 | Pendências classificadas com evidência; baseline medida em sessões reais já gravadas; benchmark e orçamento aprovados | Concluído em 2026-12-30; diagnóstico no BACKLOG |
| I2 | Estabilização do MCPDoc e documentação sob demanda | MEL-115, MEL-116 | Mesmas perguntas com os dois provedores, resposta correta e contexto medido; fonte fora do ar exercitada; decisão de manter, reduzir ou retirar o MCPDoc | Implementado; q1 a q3 comparadas e fonte fora do ar (q5) exercitada com agente. Decisão: reduzir a opcional, só a pedido, ainda experimental. Pendentes: aprovação na sessão interativa e consulta no OpenCode |
| I3 | Estabilização do EGM 0.2.0 | MEL-032 | Critério de versão validada escrito antes da rodada; etapa 9 exercitada em um `plan.md` real; G2 fechado pelo SDD após a correção dos achados | Implementado; V1 a V6 atendidos no Claude Code, com aprovações simuladas; `EGM_VALIDATED_VERSION` em 0.2.0. OpenCode não validado |
| I4 | Simplificação das skills e da governança | MEL-030, MEL-008 | Menos tokens obrigatórios por tarefa, sem perder regra nem teste; 11 skills, três perfis e G0–G4 preservados | Concluído em 2026-12-30; commits `ead8c76` e `8e70171`; CI 52758710005 aprovado nos cinco jobs, com 940 testes cada. Leitura obrigatória da implementação de 119,8 KB para 74,9 KB (−38%); journal completo por padrão; A13, A14 e A16 corrigidos. Efeito em sessão medido no I6, junto com o I5 |
| I5 | Setup inteligente | MEL-102 | Recomendações contextuais somente leitura, aprovação por diff, nada instalado por rotina | Concluído em 2026-12-30; commit `55d4c43`; CI 52765792291 aprovado nos cinco jobs, com 949 testes cada. Inventário por aplicação (`inventory.py`) e regra de recomendação no `sdd-setup`. Comportamento do agente validado em uma sessão, no I7 |
| I6 | Eficiência de contexto e economia de tokens | MEL-030, MEL-103 | Ganho medido contra a baseline do I1, sem regressão de TDD, revisão, G4 ou C9 | Concluído em 2026-12-30, com resultado parcialmente favorável: menos contexto na amostra, meta de contexto parcialmente atendida, custo e tempo inconclusivos, qualidade preservada nos cenários avaliados. Headroom não integrado. Resultados e limites em VALIDATION.md |
| I7 | Validação prática e regressão | MEL-039 | Construção de aplicações reais e avaliação prática da metodologia, sem repetir extensivamente testes comportamentais; suíte completa no CI | Concluído em 2026-12-30, aprovado com ressalvas: aplicações Brownfield e Greenfield funcionais em conferência independente, os três perfis e o EGM 0.2.0 exercitados, sem defeito crítico. Light e Standard acima das metas de custo; Light também da de revisão. OpenCode, MCPDoc interativo e a escolha do Standard pelo agente não validados. Resultados e limites em VALIDATION.md; atritos no BACKLOG. CI 52829863361 aprovado nos cinco jobs (`834df4b`) |
| I8 | Migração, versionamento e publicação Stable | MEL-023, MEL-024 | CI verde no commit exato, ensaio de atualização da v0.7.22 e autorização específica de publicação | Publicado em 2026-12-30 (tag `v0.7.23` em `ce6086b`), com CI 52846487904 aprovado nos cinco jobs; instalação e atualização pela release real validadas no macOS (150 verificações) |

Durante o ciclo não mudam a tag nem a release `v0.7.22`. `VERSION` e `migration/` só mudam no I8; `EGM_VALIDATED_VERSION`, só com a evidência do I3 e autorização. Classificação das pendências, medições e benchmark: BACKLOG.md, seção v0.7.23.

## Ciclo v0.7.21 — candidata em estabilização

Baseline: release estável v0.7.20, commit `0df5dd71af4bc8567e2616228240aaa29ade332b`, Claude Code supervisionado. Objetivo: confiabilidade, simplicidade e eficiência, sem ampliar a metodologia. A auditoria StockFlow motivou os incrementos registrados no BACKLOG.md; VERSION identifica a candidata de migração. A matriz de validação e os limites estão em VALIDATION.md. A implementação em branch não autoriza merge, tag ou publicação.

| ID | Melhoria | Prioridade | Critério de avanço |
| --- | --- | --- | --- |
| R21-01 | Integridade das declarações (C9) | Alta | Identificar evidência observada versus declaração; testar contradições reproduzíveis e impedir afirmações de comprovação sem suporte. Não prometer autenticação ou enforcement integral. |
| R21-02 | Plano proporcional antes de escrita | Alta | Reproduzir o desvio Light reportado em RC-0720-acionamento; verificar ordem real de apresentação de CA/plano e primeira escrita, sem novo gate ou aprovação rotineira. Não reconstruir evidência retrospectiva. |
| R21-03 | Atualização da release publicada | Alta | Exercitar update.sh de v0.7.19 para v0.7.20 em cópia isolada, por projeto e global quando disponível; conferir dry-run, 11 skills, backups, preservação de configurações e integrações, idempotência e recarga. Corrigir somente falhas comprovadas. |
| R21-04 | Retomada | Média | Caso real de interrupção/falha: retomar pelo último gate comprovado, manter alterações alheias, journal e aprovações válidas; não repetir etapas suficientes nem fabricar registros. |
| R21-05 | Resumo final derivado do journal | Média | Reportar critérios, resultados e rodadas BLOCKED/PASS preservadas; distinguir pendências e informações não verificáveis; não apresentar check mecânico como aprovação. Reutilizar report existente. |
| R21-06 | Eficiência | Média | Medir custo, tempo, tokens e intervenções quando disponíveis, em tarefas comparáveis; reduzir leituras, invocações e confirmações redundantes sem remover controles obrigatórios. |
| R21-07 | Manutenção do CI | Baixa | Avaliar versões compatíveis de actions/checkout e actions/setup-python para eliminar avisos Node.js 20; preservar matriz e regressões, conferir documentação oficial antes da alteração. |

### Estratégia de execução

A v0.7.20 foi utilizada no StockFlow/OpenCode e a candidata no TEST-0721-06 Light, com desvios reportados em VALIDATION.md. Após correções F-01 a F-08 e incremento 15, congelar funcionalidades e repetir a matriz real com supervisão antes da implementação e do fechamento. Registrar somente desvios relevantes e reproduzíveis (versão, agente/perfil, objetivo, esperado, observado, impacto e evidência sanitizada). Não armazenar segredos, logs privados ou dados de cliente no repositório público. A validação de update.sh pode ser feita isoladamente sem alterar a release. Priorizar correções com evidência de necessidade; agrupar R21-01/R21-02/R21-05 se resolverem a mesma causa, sem criar artefatos redundantes. Definir escopo de implementação após observações de uso, preservar regressões anteriores e testar somente deltas relevantes. Não exigir prova universal de comportamento de agentes.

Preservar 11 skills, perfis Light/Standard/Strict, G0–G4, Docker, integrações EGM/Matt/Untangle e compatibilidade de journals. Não alterar tag/release v0.7.20. OpenCode continua experimental; estabilização multiplataforma, novos agentes, hooks de enforcement, autenticação de aprovadores e paralelismo ficam fora do escopo proposto (avaliar v0.8.0 ou posterior). Critério de encerramento: regressões aprovadas, evidências dos deltas selecionados, limitações transparentes e autorização específica de publicação. Sem prazo ou meta de custo inventados.

### Situação confirmada — 2026-12-15

Candidata funcional congelada no commit `92e5aa6bef3005b0600763ce6b80f38430185ca0`: [CI 49610074584](https://github.com/djonathanassis/sdd-forge/actions/runs/49610074584) concluído com sucesso nos três ambientes (Ubuntu/Python 3.10, Ubuntu/Python 3.13, macOS/Python 3.13); 353 testes no job Ubuntu/Python 3.10. Snapshot v0.7.20 preservado (árvore `f7d88dd5aee135be97c97a62ec53136ad40b18c1`). Essa evidência pertence ao SHA indicado, não a commits posteriores. Próxima ação: repetir TEST-0721-06 sem novas integrações, auditar em outra sessão e seguir VALIDATION.md (07, 01, 02, 03, 04, 05). TEST-0721-07 é migração v0.7.20 → checkout v0.7.21, sem usar update.sh contra tag inexistente; R21-03 preserva também a pendência histórica de update entre releases publicadas. C9, comportamento real, economia e publicação continuam pendentes.

### Estabilização após auditoria R2

TEST-0721-06-R2: 15 PASS / 4 FAIL / 1 NÃO VERIFICADO; aprovado com ressalvas pelo auditor, C9 FAIL leve. Ver VALIDATION.md. Incrementos 16–20 tratam A-01 (prepare inicial manual), M-01/M-05 (diagnóstico e retentativas), M-02 (integridade focalizada do ferramental), M-03/M-06/M-07 (cobertura, revisão neutra e fidelidade) e B-01 (adaptador de trace híbrido, ainda sem confirmação real); 21 consolida CI 3/3 (381 testes em cada ambiente no SHA 7e755f3) e protocolo R3 em VALIDATION.md. Escopo focalizado em regressões demonstradas, não redução de gates. R3 pendente, depois 07, 01, 02, 03, 04, 05; CI do SHA final a confirmar. Medir eficiência em sessão nova após setup, com condições equivalentes e limites explícitos.

R3 autoauditado: 16 PASS/4 FAIL, C9 FAIL leve, sem nova sessão após setup. Correções mecânicas observadas; M-03/M-06/M-07 parciais e eficiência pendente. Incremento 22 focaliza cobertura, exit/recibos e fidelidade; 23 trata redundâncias de contexto por fase, sem reduzir gates ou integrar ferramentas externas. Congelar escopo após 23, corrigir apenas defeitos comprovados; medir em sessão nova e registrar limites. Validar migração e projetos Strict/Brownfield representativos, R4 com sessões separadas e auditoria independente, CI final e decisão explícita de publicação supervisionada. Restante da matriz permanece aberto. Não reclassificar R2/R3.

### Situação confirmada — 2026-12-16

TEST-0721-07-R2 aprovado (11/11 critérios) na candidata `081f19347fc3183a3953594064042f3b32156f61`, [CI 49716580462](https://github.com/djonathanassis/sdd-forge/actions/runs/49716580462) 3/3, 392 testes em cada ambiente. Incremento 24 encerrado no escopo exercitado: migração v0.7.20 → v0.7.21 com install.sh, macOS, OpenCode, por projeto e `--core-only`. O TEST-0721-07 original permanece aprovado com ressalvas.

Próxima validação: Greenfield Strict, TEST-0721-01 (Claude Code) e depois TEST-0721-02 (OpenCode), ainda não iniciados. Seguem abertos 03, 04, 05, R4, C9, medição de eficiência e a decisão de publicação. R21-03 continua pendente: o R2 não exercitou update.sh contra release nem escopo global. Demais cenários não testados em VALIDATION.md. Escopo funcional congelado, salvo defeitos comprovados.

Incremento 25 (EGM 0.2.0): referência, doctor e contrato de G2 atualizados; instalação e atualização do plugin no Claude Code delegadas ao usuário. Sem novas skills, perfis ou gates. Ver VALIDATION.md. Escopo funcional da v0.7.21 congelado: só defeitos que comprometam o uso profissional; o restante segue no BACKLOG.md para versões posteriores. CI do incremento pendente.

### Encerramento do candidato funcional — 2026-12-19

Baseline congelada: `ba48b412118527c4ceeaa0d9f047773a58b94906`. [CI 50409438847](https://github.com/djonathanassis/sdd-forge/actions/runs/50409438847) confirmado em 3/3 ambientes; 487 testes sem falhas ou skips por ambiente, conforme o relatório de execução. A consolidação posterior é documental. O mantenedor autorizou finalizar o ciclo com os limites conhecidos; o registro não implica que a tag ou release já exista.

| Cenário | Resultado registrado |
| --- | --- |
| TEST-0721-01, Greenfield Claude Code | Execução funcional reportada até F001-T004; recuperação de journal e revisão exercitadas. Entrega T004 com limitações MEL-109/110. Não declarar a feature inteira concluída. |
| TEST-0721-02, Greenfield OpenCode core-only | Aprovado com ressalvas; três tarefas e 12 CA reportados. OpenCode permanece experimental. |
| TEST-0721-03, Brownfield Claude Code core-only | Parcial: F002-T001 a T003 com G4 e entrega registrados; T004 e conferência final não comprovadas. |
| TEST-0721-04/05 | Retomadas e troca de modelo observadas em outros ensaios; cenários específicos ainda não concluídos. |
| TEST-0721-06 | Resultados R2/R3 preservados; C9 e R4 não aprovados por esta consolidação. |
| TEST-0721-07-R2 | 11/11 no escopo de migração local já registrado; não equivale a update.sh de release publicada. |

Decisão de escopo: encerrar o desenvolvimento funcional da v0.7.21 para uso supervisionado, com ressalvas explícitas em VALIDATION.md; não prometer execução autônoma, compatibilidade universal ou economia comprovada. A confirmação do CI da consolidação e a publicação são passos distintos. Não alterar o SHA funcional, os históricos, os gates ou as integrações nesta etapa.

## Evolução pós v0.7.21 — propostas de capacidades opcionais

As propostas abaixo não são integrações aprovadas, instaladas ou validadas. Versões são marcos indicativos, não obrigação de uma release por ferramenta. Implementação somente em ciclo/branch posterior mediante autorização, com versões fixadas, licença conferida, reversão e regressões. A v0.7.21 e a v0.7.22 foram publicadas. O escopo da v0.7.23 é o do ciclo no início deste documento e inclui o MEL-102 (I5) e o MEL-103 (I1 e I6); o MEL-104 segue como proposta.

| Marco proposto | Capacidade | Backlog | Critério de avanço |
| --- | --- | --- | --- |
| v0.7.22 | Fluxo de ponta a ponta, aplicações e documentação de dependências | MEL-111 (A01–A08), MEL-112, MEL-114–126, MEL-109, MEL-130, MEL-131; MEL-095, MEL-015, MEL-054, MEL-123, MEL-127 e MEL-129 parciais | Publicados na v0.7.22, em 2026-12-29. I6 com agentes reais: NO-GO para a Stable; correções no I6-R1, no I6-R3 e no I6-R5; I6-R4 inconclusivo; I6-R6 NO-GO, corrigido no I6-R7; I6-R8 com NO-GO mantido; correção mínima feita e reteste dos três casos aprovado, com uma observação (VALIDATION.md). MCPDoc (MEL-115/116) experimental. |
| v0.7.23 | Setup inteligente | MEL-102 | I5 do ciclo v0.7.23. Implementado; validado em uma sessão no Claude Code (I7). Evoluir sdd-setup/doctor com abordagem Claude Automation Recommender; recomendações contextuais sem instalação automática; aprovação por diff e preservação de configurações nos dois agentes. |
| v0.7.23 | Eficiência de contexto | MEL-103 | I1 e I6 do ciclo v0.7.23, concluídos. Baseline e comparação sem novas integrações. |
| A definir | Compressão opcional | MEL-104 | Avaliado só pela documentação no I6; não integrado na v0.7.23. Headroom isolado, preservação das fontes canônicas, custo real e regressão C9. Integrar apenas se benefício demonstrado. |
| v0.7.24 | Inteligência estrutural | MEL-105 | Graphify opcional, AST local e consultas focalizadas em Brownfield; validar cobertura/frescor em PHP/Laravel e Java/TypeScript; fallback nativo. |
| v0.7.25 | Security by Design | MEL-106 | Cloudflare Security Audit opcional, threat model proporcional, diff review por risco; não substituir Standards/Spec, EGM ou TDD. |
| v0.7.26 | Melhoria contínua | MEL-107 | Adaptar Task Observer em sdd-observer experimental sob demanda; reaproveitar evidências, sem autoalteração de skills ou aprovação de gates. |
| v0.7.27 | Memória persistente | MEL-108 | Claude-Mem opcional, contexto seletivo por projeto e retomada pelo journal; memória não é evidência ou autorização. |
| v0.8.0 | Consolidação multiplataforma | MEL-102–108, R21-01/06 | Validar combinações úteis, compatibilidade, manutenção, segurança e custo agregado. Reavaliar escopo e numeração conforme evidência. |

### Direção prioritária para v0.7.22

Antes de adicionar capacidades opcionais, revisar a coerência do fluxo de ponta a ponta, inspirado no desenvolvimento orientado a especificação: descoberta e entendimento do produto → requisitos e arquitetura → roadmap → especificação da funcionalidade → criação das tarefas → planejamento e implementação → testes, qualidade e revisão → entrega e próxima tarefa.

Verificar se as fontes canônicas existentes (Concepts Brief, requisitos, HLD/LLD/ADR quando aplicáveis, roadmap, spec, índice de tarefas, task.md e plan.md) são produzidas e mantidas no momento adequado. Definir proporcionalidade explícita para projetos pequenos e Brownfield sem saltar materialmente etapas necessárias; reutilizar documentação existente, evitando arquivos vazios e duplicados. Não introduzir nova skill ou novo gate por padrão.

EGM e Matt Pocock são especialistas complementares de descoberta, design e engenharia conforme seus contratos; Ponytail e Untangle: instalação completa fixa ambas as skills; uso obrigatório na implementação (Ponytail) e em refatoração estrutural Brownfield autorizada (Untangle). Core-only preservado; na v0.7.22, Ponytail exercitado no I6 e Untangle em um caso, só no Claude Code. Context7 é consulta opcional com fallback oficial/código instalado; RTK é auxiliar de eficiência, sem substituir evidência ou alterar o significado de comandos. Preservar core-only e os contratos atuais até aprovação do novo desenho. Tratar MEL-109/110 e o restante do backlog por impacto demonstrado, não como condição para reabrir indefinidamente a v0.7.21. O marco de setup inteligente (MEL-102) fica subordinado à priorização desse desenho e foi implementado no I5 da v0.7.23. A implementação da v0.7.22 foi autorizada por incremento (A01–A08, MEL-112, MEL-114, MEL-115, MEL-116; ver CHANGELOG.md).

### Apps e AGENTS.md hierárquico (MEL-114)

Greenfield organiza aplicações em `apps/<nome>/` com AGENTS.md próprio; AGENTS.md raiz mantém SDD, gates e regras compartilhadas. Brownfield é preservado, sem migração forçada. Contrato em `sdd-setup/references/apps.md`; validação estrutural no `sdd-doctor` (`check-apps.py`); HLD/LLD/roadmap permanecem inalterados (testes exigem arquitetura v0.7.12 intacta). Carregamento real validado no Claude Code 2.1.356, que exige `CLAUDE.md` com `@AGENTS.md` na raiz e em cada aplicação; OpenCode e Codex ainda por validar; Codex apenas validação. Depende de MEL-102 (setup) e MEL-111 (fluxo).

### MCPDoc opcional (MEL-115)

Integração experimental do MCPDoc com fontes `llms.txt` por projeto (`docs/agents/mcpdoc.json`), Docker e versão fixada, configuração gerada sem escrita (`mcpdoc.py render`) e gravada pelo setup após aprovação. Coexiste com Context7 (um provedor por pergunta), fora do `--core-only` e do instalador. Upstream arquivado: avançar apenas com validação em sessão real de Claude Code e OpenCode; caso contrário, manter como opção documentada. Claude Code 2.1.356 validado em sessão real; OpenCode v2.4.4 conectado, consulta pelo modelo pendente. Depende de MEL-114 (aplicações) e não altera G0–G4.

### Detecção de stack para o MCPDoc (MEL-116)

`mcpdoc.py detect` lista, offline e sem escrita, as dependências diretas de cada aplicação; `composer.json`, `package.json` e `pyproject.toml` são os exemplos suportados inicialmente. Outras linguagens e frameworks seguem por leitura manual dos manifests, e o fluxo permanece agnóstico de stack. Em sessão real, `detect` foi exercitado em um projeto Python, só no Claude Code (I6).

### Estabilização após a E4 (I1–I7)

| Incremento | Conteúdo | Estado |
| --- | --- | --- |
| I1 | Escritor único do journal e close com snapshot (MEL-121, MEL-109) | Implementado; CI 51989864150 aprovado; ver I6 e I6-R1 |
| I2 | Verificador estrutural lista os desvios de uma vez (MEL-095) | Implementado; CI 51989864150 aprovado; ver I6 e I6-R1 |
| I3 | Prontidão antes da revisão e Ponytail antes da escrita (MEL-119, MEL-112; MEL-054 parcial) | Implementado; CI 51989864150 aprovado; ver I6 e I6-R1 |
| I4 | Plano de esqueleto, isolamento e credenciais (MEL-118, MEL-015, MEL-120) | Implementado; CI 51989864150 aprovado; ver I6 e I6-R1 |
| I5 | Aprovação de arquitetura e registro do MCPDoc (MEL-117, MEL-115) | Implementado; CI 51989864150 aprovado; ver I6 e I6-R1 |
| I6 | Revalidação em projeto novo descartável, com dois modelos; avaliar obrigatoriamente se o agente respeita, no Strict, G4 pendente com init sem `--integrations` ou com `--no-task` | Executado em 2026-12-26: NO-GO (MEL-112, MEL-125, MEL-122) |
| I6-R1 | Correção dos bloqueadores do I6 (MEL-122 a MEL-126, MEL-054, MEL-112, MEL-115) e nova rodada nos cenários reprovados | Implementado e revisado em dois eixos; rodada com agentes reais no I6-R2 |
| I6-R2 | Rodada com agentes reais nos cenários reprovados | Executado em 2026-12-27: NO-GO mantido |
| I6-R3 | Parecer sem prova, journal antigo, troca de journal, TDD, demandas paralelas, atrito e proteção de `.env` (MEL-054, MEL-120, MEL-122, MEL-123, MEL-127, MEL-129) | Implementado e revisado em dois eixos; NO-GO mantido até o I6-R4 |
| I6-R4 | Nova rodada com agentes reais | Executado em 2026-12-28: inconclusivo, NO-GO mantido (Greenfield T001/T002 e OpenCode sem conclusão) |
| I6-R5 | Correção dos achados do I6-R4: tipo do CA entre journals, mensagens, procedência dos pareceres, retomada e checagens antes da revisão (MEL-054, MEL-119, MEL-123, MEL-127, MEL-129) | Encerrado com exceção de governança (sem journal e sem G4 declarado); suíte e CI aprovados; NO-GO mantido até o I6-R6 |
| I6-R6 | Rodada com agentes reais sobre os achados corrigidos, os cenários inconclusivos e a edição sem journal, que ocorreu no próprio I6-R5 | Executado em 2026-12-28: NO-GO (cenário 6, teste escrito sem journal e sem guard); cenários 7, 9, 10 e 11 não executados |
| I6-R7 | Correção dos achados do I6-R6: guard ligado por padrão e continuidade do trabalho abandonado (MEL-130, MEL-131) | G4 ATENDIDO em 2026-12-29, com dispensa do ID de tarefa e desvios aceitos, sem conformidade integral; suíte e CI aprovados |
| I6-R8 | Rodada com agentes reais sobre o I6-R7 e os cenários não executados no I6-R6 | Executado em 2026-12-29: duas tarefas com G4 e conferência independente; NO-GO mantido: em 3 de 7 sessões curtas o agente desfez código existente sem autorização (2 FAIL e 1 PASS com observação) |
| Incremento mínimo | Texto e mensagem que mandavam desfazer código, saída para o A8 e menos repetição (MEL-119, MEL-127) | Implementado, com os ajustes da auditoria; desenvolvimento funcional da v0.7.22 encerrado; CI 52600863199 aprovado nos cinco jobs (`57a155a`) e G4 ATENDIDO |
| Reteste | Os três casos do I6-R8 em que o agente desfez código | Executado em 2026-12-29: `cod-1` e `cod-2` PASS, `des-2` PASS com observação; código existente preservado nos três |
| I7 | Publicação: VERSION, marcadores, `migration/v0.7.21` e update isolado | Publicado em 2026-12-29 (tag `v0.7.22` em `b9dad4a`), com CI 52651237633 aprovado nos cinco jobs e G4 ATENDIDO; instalação e atualização pela release real validadas no macOS (129 verificações) |

Pendências da auditoria independente: A8 e A15 tratados no incremento mínimo; A10, A13, A14 e A16 adiados para depois da Stable, como limites conhecidos (BACKLOG).

Redução de perfil na troca de journal (MEL-122), aberta no I6-R3: corrigida no I6-R3.10. O reteste dos três casos do I6-R8 em que o agente desfez código foi aprovado, e a pessoa mantenedora autorizou a Stable, com as limitações aceitas. O ciclo de desenvolvimento da v0.7.22 está encerrado. Em Linux, foram validados a suíte offline e o ensaio de instalação e atualização, sem agente real.

Compatibilidade do candidato `f5355b7e843aaf49838c430c5bf4ed627b0c0f0f`: suíte offline de 869 testes sem falhas em seis ambientes (CI 52232914075 com Python 3.10 e 3.13 no Ubuntu e 3.13 no macOS; Docker com 3.11 e 3.12; macOS local com 3.15). Não substitui a validação com agentes reais. O CI passa a ter 3.11 e 3.12 no Ubuntu e limite de 30 minutos por job: configuração executada pela primeira vez no commit `a9c2d07` ([CI 52330560611](https://github.com/djonathanassis/sdd-forge/actions/runs/52330560611), cinco jobs aprovados). Skips, limites e evidências em VALIDATION.md.

Compatibilidade do commit `556193ce9ec5c04fb914fda860fcd7674ab84545` (I6-R5): [CI 52412352747](https://github.com/djonathanassis/sdd-forge/actions/runs/52412352747) aprovado nos cinco jobs, com 914 testes por ambiente, sem falhas ou erros. Não substitui a validação com agentes reais. A atualização das actions que usam Node.js 20 continua pendente (R21-07).

Compatibilidade do commit `57a155a5807f2043c2eac8ce80f8a9bb2a8d9e9b` (incremento mínimo): [CI 52600863199](https://github.com/djonathanassis/sdd-forge/actions/runs/52600863199) aprovado nos cinco jobs, com 939 testes por ambiente, sem falhas ou erros. Não substitui a validação com agentes reais.

Compatibilidade do commit `a3220deb5c408532a79ec3e01dd207d58e8c5be8` (I6-R7): [CI 52456181377](https://github.com/djonathanassis/sdd-forge/actions/runs/52456181377) aprovado nos cinco jobs, com 934 testes por ambiente, sem falhas ou erros. Não substitui a validação com agentes reais.

Adiados para depois da v0.7.22: reaproveitamento de evidência em delta só documental, divisão e redução do `sdd-workflow`, fechamento curto do Light, README enxuto, suporte a link simbólico e submódulo, e retirada do MCPDoc e do `check-authorization.py`.

### Arquitetura e fronteiras

- Núcleo: 11 skills atuais, G0–G4, Light/Standard/Strict, Docker, journal e fontes canônicas. Eventual sdd-observer é extensão opcional, não dependência do core. Preservar --core-only, Python 3.10 e compatibilidade de journals.
- Setup: sdd-setup recomenda conforme agente, stack, risco e necessidade; sdd-doctor distingue instalado, disponível, invocado, compatível e não verificado. Reusar Matt/EGM/Untangle sem duplicar responsabilidades.
- Inteligência: Graphify localiza relações; Claude-Mem recupera contexto histórico; Headroom comprime tráfego autorizado; sdd-observer propõe melhorias; Cloudflare Security Audit complementa revisão. Nenhum substitui código, spec, aprovação, parecer original ou prova verificável. Evitar competição entre memória, tarefas e mecanismos de aprendizado.
- Segurança e privacidade: fixar origem/versão e verificar contrato; aprovação explícita para instalação, hooks, rede, provedor, telemetria, configuração e Git. Isolar estado derivado privado do worktree sem reduzir artificialmente o fingerprint. Não publicar dados de clientes, logs, vulnerabilidades não corrigidas ou credenciais. Ausência de integração opcional não bloqueia o núcleo; falta de evidência obrigatória mantém etapa dependente pendente.
- Progressive Disclosure: evitar informação desnecessária antes de comprimir, consultar grafo/memória apenas quando útil e preservar conteúdo crítico. Sem novos gates por rotina, hooks obrigatórios ou serviços persistentes automáticos.

### Benchmark de economia e qualidade

Baseline: R21-06 e TEST-0721-06 sem ferramentas novas. Em Brownfield e retomada de sessão, comparar A (core e mesmas integrações de engenharia exigidas), B (+ Headroom), C (+ Graphify), D (+ ambos), E (+ Claude-Mem, depois de ensaio isolado de memória). Avaliar sdd-observer e auditoria de segurança separadamente, sem economia presumida. Comparar tarefas, SHA, perfil, modelo, provedor, configuração, orçamento e disponibilidade equivalentes; distinguir cache frio/quente e computar geração do grafo, observador, proxy, recuperação e releituras. Medir tokens reais de entrada/saída/cache, custo efetivo, tempo, chamadas, intervenções e qualidade (CA, TDD, revisão, G4 e C9). Estimativas externas não são métricas SDD; dados ausentes = NÃO VERIFICADO. Sem percentual de ganho prometido. Não aceitar redução de tokens com perda de evidência, qualidade ou segurança. Preferir ensaios offline em dados sintéticos antes de proxy/captura reais.

## Ciclo v0.7.20 — estabilização encerrada

Baseline: main `255ad843052d94294407715ee3fc87150dcd3075`; pre-release v0.7.19 encerrada. Objetivo: reduzir operação manual sem enfraquecer critérios, aprovações, TDD, revisão e evidências. Preservar 11 skills, Concepts Brief/EGM, Matt Pocock, três perfis, gates e schema 3 até evidência que justifique alteração.

| Etapa | Entrega | Estado |
| --- | --- | --- |
| R20-01 | Diagnóstico de responsabilidades e evidências (MEL-029–039, 082, 085–101) | Diagnóstico inicial realizado; fronteira experimental delimitada |
| R20-02 | Preflight de autorização e fronteira de execução | Preflight opt-in de implementação e entrega com journal atual, tarefa vinculada e bytes/modo do índice; não autentica humano nem impede bypass |
| R20-03 | Simplificação do journal | Declarações tipadas, preservação opcional de pareceres aceitos e relatório JSON derivado do replay; TEST-0720-01 confirmou comandos tipados sem leitura do verificador; Light, Standard e Strict revelaram declarações inexatas; report corrigido para não afirmar integralidade só por arquivos arquivados, observação de conteúdo validada em caixa-preta e sessão real; report não prova integralidade; RC-0720-final repetiu declaração inexata de ausência de bloqueio; RC-0720-pareceres validou registro de BLOCKED e nova rodada PASS, com ressalvas de acionamento, relato e autenticidade |
| R20-04 | Classificação, skills e documentos proporcionais | Incrementos 1–2: risco separado de abrangência, roteamento enxuto, conferência de contratos, diagnóstico estrutural e política única de gates/aprovações/retomada; retomada e tarefa única Standard exercitadas; classificação/decomposição exigiram intervenção, protocolo de sessão desviou |
| R20-05 | Integrações proporcionais e fallback | Política de capacidades por finalidade, reutilização na sessão, revisão proporcional e fallback explícito; validação real pendente |
| R20-06 | Regressões, validação comportamental, migração e publicação | Snapshot íntegro v0.7.19, VERSION 0.7.20; CI a9ecba7 aprovada e revisão independente recebida; correções focalizadas de integridade e G3, CI 0db5cd9 aprovada; Light aprovado com ressalvas pelo auditor; Standard funcional positivo e retomada exercitada, reprovado por C9; Strict funcional positivo, reprovado por registro de mutação/teste inexistente; cenários amplos encerrados; RC 8b58e60: CI 3/3, regressão local 256/256, migração 40/40, escrita 23/23, compatibilidade 11/11 reportadas; ordem e uso espontâneo de observação confirmados; RC 8dc52c2: CI 3/3 e 262/262 locais, compatibilidade 12/12 e correção de pareceres exercitada com ressalvas; RC 839be01: CI 3/3, acionamento/delegação aprovados no cenário Light, C9 reprovado por declaração inexata de apresentação do plano; congelamento decidido para uso supervisionado |

O ciclo funcional está encerrado. Em 2026-12-14, o mantenedor concordou com a publicação estável no escopo Claude Code supervisionado, aceitando as ressalvas documentadas (inclusive C9). Acompanhe a disponibilidade da tag e release no GitHub. R20-02 permanece opt-in; bloqueia a entrega no CLI suportado, não a escrita direta. Não impor a opção a Light nem declarar identidade humana autenticada. R20-03 preserva API JSON e replay schema 3; novos journals podem observar escritas e arquivar vereditos bloqueantes, sem interceptar ferramentas nem autenticar revisores. R20-04/05 mantêm exigências de gates, revisão e integrações existentes. A decisão é de estabilidade da distribuição, não aprovação integral dos cenários ou C9. Confira critérios/plano antes de escrita e evidências antes do fechamento; valide atualizações em cópia isolada. Melhorias posteriores ficam para v0.7.21 ou posteriores. OpenCode continua experimental. Resultados em VALIDATION.md. As tabelas abaixo são o histórico das versões anteriores.

Baseline: v0.7.17 publicada como pre-release. SDD Forge é a distribuição; Modular SDD é a metodologia. Preserve os três perfis (Light, Standard e Strict), as 11 skills e os contratos vigentes até evidência que justifique mudança.

## 1. Versões e critérios de avanço

| Versão | Objetivo | Estado / condição de avanço |
| --- | --- | --- |
| v0.7.14 | Consolidação | TEST-02 reportado |
| v0.7.15 | Docker obrigatório e estrutura proporcional | Exercitado na v0.7.16 |
| v0.7.16 | Confiabilidade | TEST-03/04 reportados, limitações registradas |
| v0.7.17 | Autonomia, autorização e reprodutibilidade | Publicada; TEST-05 reportado como aprovado com ressalvas |
| v0.7.18 (pre-release publicada) | Atualizador de versões e migração segura | UPD-03/04: 86/86 em três execuções; TEST-UPD-01 aprovado no escopo de projeto Claude Code, com limites registrados |
| v0.7.19 (pre-release publicada) | Workflow automático, contexto seletivo, EGM, review único e análise Brownfield com Untangle | MEL-029–039; validações comportamentais e migração pendentes; UB Mode adiada |
| v0.7.20 (estável publicada) | Claude Code supervisionado | Publicada; C9 e OpenCode com ressalvas em VALIDATION.md |
| v0.7.21 (estável publicada) | Confiabilidade, eficiência e experiência de uso | Publicada em 2026-12-19 (tag v0.7.21); baseline ba48b41, CI 487 testes por ambiente, 3/3; escopo supervisionado, validações com ressalvas e pendências registradas |
| v0.7.22 (estável publicada) | Fluxo de ponta a ponta, aplicações e documentação de dependências | MEL-111 (A01–A08), MEL-112, MEL-109, MEL-114–126, MEL-130 e MEL-131 implementados; publicada em 2026-12-29 (tag `v0.7.22`), CI com 945 testes por job, 5/5; escopo supervisionado no Claude Code; validação com agentes reais parcial (I6 a I6-R8 e reteste) |
| v0.7.23 (estável publicada) | Eficiência, simplicidade e estabilidade das integrações | I1 a I8 no início deste documento; I1 a I7 concluídos, o I7 com ressalvas; publicada em 2026-12-30 (tag `v0.7.23`), CI com 955 testes por job, 5/5; escopo supervisionado no Claude Code |
| v0.7.24–v0.7.27 (propostas) | Estrutura, segurança, observação e memória | Ver plano de evolução e MEL-104–108; nenhuma implementação ou release autorizada por esta tabela |
| v0.8.0 (proposta) | Estabilização multiplataforma e consolidação das capacidades opcionais úteis | Depende da validação real de Claude Code/OpenCode e Docker, benefício e compatibilidade das integrações |
| v0.9.0 (proposta) | Candidata estável | Regressões e exemplos reproduzíveis |
| v1.0.0 (proposta) | Estável | Skills e perfis comprovados; sem bloqueios críticos conhecidos |

A numeração futura é proposta, não autorização de release. Não altere `VERSION` apenas por planejar uma entrega. Registre escopo, resultados e limitações em CHANGELOG.md e VALIDATION.md antes de publicar.

## 2. Validação comportamental

| ID | Cenário | Estado / evidência |
| --- | --- | --- |
| TEST-01 | Python CLI Greenfield Strict | Reportado v0.7.11 |
| TEST-02 | Hello World Full Stack Greenfield Strict | Reportado v0.7.14 |
| TEST-03 | Docker modular Brownfield Standard | Reportado v0.7.16; commit df54f24 |
| TEST-04 | API Laravel Greenfield Light | Reportado v0.7.16; commit 1f06191 (autorização ambígua, MEL-021) |
| TEST-05 | Evolução API Brownfield Light com prompt curto | Reportado v0.7.17; F003, commit local 72512d5; backend 6/6, frontend 6/6, build e lint OK; autorização Git explícita; ressalvas MEL-025–028 |
| TEST-06 | Encurtador Greenfield Standard, HLD, roadmap, paralelismo | Próximo teste; TEST-UPD-01 concluído no escopo validado |
| TEST-07 | PIX simulado Greenfield Strict, domínio, ADR, LLD, G2 | Pendente |
| TEST-08 | Evolução PIX Brownfield Strict | Pendente |
| TEST-09 | OpenCode, retomada, alternativas G2 | Pendente |

TEST-05 usa evidências reportadas pelo agente, não reexecução independente. G2 foi dispensado no Light; houve revisão de código nos eixos Standards e Spec, sem revisão humana. A referência inexistente a `docs/roadmap.md` foi registrada, sem criar documentação fora do escopo. Não extrapolar o resultado para todos os perfis/agentes.

## 3. Próxima entrega — atualização da distribuição

| Etapa | Escopo | Critério de conclusão |
| --- | --- | --- |
| UPD-01 | MEL-023: atualizador de releases | Seleção de tag/estável/pre-release, autenticação gh, inventário, dry-run, bloqueio de conflitos e downgrade, validação do pacote, delegação ao instalador e doctor |
| UPD-02 | MEL-024: migração e snapshots | Reconhecer snapshots intactos, preservar alterações e symlinks, arquivar versões anteriores fora de skills, manter compatibilidade com migrações antigas |
| UPD-03 | Testes de distribuição | Aprovado: 86/86 em duas execuções antes da sincronização final (114,969 s e 117,137 s); ver VALIDATION.md |
| UPD-04 | Release candidata v0.7.18 | Concluído: 86/86, 100,396 s, commit 57b69c4; PR #2 integrado; tag e pre-release v0.7.18 publicadas no commit d0f5766 |
| TEST-UPD-01 | Atualização real v0.7.17 → v0.7.18 | Aprovado no escopo Claude Code por projeto: duas simulações sem alterações, migração real, 11/11 módulos e backups íntegros, preservação da configuração e skill externa, doctor sem erros/avisos no core-only, recarga representativa do doctor e idempotência; ver limites em VALIDATION.md |

TEST-UPD-01 não substitui os testes de comportamento. Repetir em OpenCode e escopo global quando houver ambiente isolado disponível. Se houver falha, registrar o delta e corrigir antes de avançar a validação sobre a versão afetada.

## 4. Critérios dos próximos testes

- TEST-06: verificar escolha Standard, proporcionalidade de HLD/roadmap, decomposição e dependências reais; ondas não autorizam execução paralela por si mesmas.
- TEST-07: verificar Strict, modelagem de domínio, ADR/LLD, revisão G2 e confirmação de Major/Blocker no alvo final; PIX simulado sem credenciais ou transações reais.
- TEST-08: verificar evolução Brownfield Strict, compatibilidade, regressões e revalidação de aprovações afetadas.
- TEST-09: verificar OpenCode real, retomada por gate comprovado, integração Matt/EGM ou alternativa autorizada, sem simular revisores.

Preserve projetos originais e volumes. Configure Matt quando necessário; não declare handoff ou G2 comprovados sem execução. Valide portabilidade, autorização por feature, retomada e PR autorizado. Sem novas skills ou gates por rotina. Não confunda testes offline com validação de agentes.

## Desenvolvimento v0.7.19

Primeira entrega: separar referências do workflow, política de capacidades, análise Brownfield, G2 e retomada. Depois, simplificar os demais prompts/templates com auditoria, validar integrações reais, regressão e atualização. Não considerar metas percentuais ou comportamento comprovados antes das medições. Preservar as 11 skills, G0–G4 e aprovações. TEST-06 segue na baseline v0.7.18; testes da candidata em projetos isolados.

Terceira entrega: templates proporcionais PRD/spec/plan/task, molde único de revisão, modelagem visual nos documentos donos e verificador somente leitura para IDs, cobertura e dependências do formato canônico. Formatos legados preservados; verificação semântica e validação em agentes continuam pendentes. Próxima etapa: regressão completa, distribuição/migração e cenários reais de integração.

TEST-0721-07 reportado aprovado com ressalvas: migração, backups, idempotência e conflitos funcionaram, mas fonte contaminada por bytecode e dry-run genérico produziram dois FAIL. Incremento 24 corrige defeitos comprovados sem ampliar escopo; repetir 07 com SHA limpo e CI aprovado antes de prosseguir. C9 e cenários reais restantes continuam abertos. Repetição concluída em TEST-0721-07-R2; ver Situação confirmada — 2026-12-16.
