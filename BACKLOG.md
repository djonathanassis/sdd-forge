# Backlog — SDD Forge

IDs MEL propostos após as validações TEST-02 a TEST-05 e manutenção da distribuição. Implementado significa regra incorporada, não comportamento confirmado em sessão real. VAL refere-se ao projeto de validação, não a IDs globais.

| ID | Prioridade | Origem | Melhoria e critério de validação | Estado |
| --- | --- | --- | --- | --- |
| MEL-001 | Alta | Relato G2: confirmação final não demonstrada | G2 pendente até revisão independente/humana confirmar Major/Blocker resolvidos na revisão final; reaprovar mudanças materiais | Implementado; validação real pendente |
| MEL-002 | Alta | VAL-021 | Detectar instruções geradas, conflitos antes de seguir, alteração/remoção autorizada | Exercitado TEST-04: preservação de instruções |
| MEL-003 | Alta | VAL-002 | Consultar documentação instalada; distinguir confirmado, não suportado, não verificado | Parcial: diretiva EGM confirmada TEST-03 |
| MEL-004 | Média | Setup Matt interrompido | Retomar dependências necessárias sem bloquear etapas independentes | Parcial: handoff manual pendente |
| MEL-005 | Média | Stage 8 por escolha manual | Orientar resolução/pausa conforme achados, preservar relatórios e distinguir desvio manual | Implementado; validação real pendente |
| MEL-006 | Média | VAL-011, escapes Unicode recorrentes | Reler documento gravado e conferir literais após escrita/correção | Exercitado TEST-03 |
| MEL-007 | Média | VAL-024 | Isolar e tratar saídas temporárias sem perder trabalho alheio ou evidência | Exercitado TEST-03/04 |
| MEL-008 | Baixa | Duplicação de instruções | Remover repetição específica Matt, referenciar fonte dona; revisar outras duplicações quando demonstradas | Caminho de implementação revisado no I4 da v0.7.23; repetições pequenas nas outras skills adiadas |
| MEL-009 | Média | TEST-03 VAL-027/028 | Confirmar release carregado, não apenas instalado | Exercitado TEST-05: versão carregada declarada pelo agente |
| MEL-010 | Alta | TEST-03 VAL-033/035 | Repetir bootstrap limpo após correção | Implementado; revalidação v0.7.17 pendente |
| MEL-011 | Média | TEST-03 VAL-028 | Distinguir configuração e planejamento | Implementado; revalidação v0.7.17 pendente |
| MEL-012 | Média | TEST-03/04 limitações | Portabilidade: registrar plataforma/cache; matriz real pendente | Parcial; teste de portabilidade pendente |
| MEL-013 | Média | TEST-03 VAL-033 | --no-deps somente quando independente | Implementado; revalidação v0.7.17 pendente |
| MEL-014 | Alta | TEST-03 VAL-033 | Descarte autorizado de recursos exclusivos e descartáveis | Implementado; revalidação v0.7.17 pendente |
| MEL-015 | Média | TEST-03 VAL-033 | Ambiente isolado para validação | Implementado; revalidação v0.7.17 pendente. I4 em `feature/v0.7.22`: isolamento desde o primeiro Red, inclusive tags de imagem, e inventário antes do handoff; I6 executado, sem conferência específica deste item em sessão real. |
| MEL-016 | Alta | Discussão pós TEST-03 | Prompt mínimo, políticas recuperadas automaticamente | Exercitado TEST-05: prompt curto, classificação Light e continuidade |
| MEL-017 | Alta | TEST-04 relato final | AGENTS.md sem estado transitório | Implementado; revalidação v0.7.17 pendente. TEST-0719-02: “Sem commit” ficou desatualizado em tasks.md; regra estendida a documentos de tarefa (instrucional, testes textuais; sessão real pendente). |
| MEL-018 | Alta | TEST-04 revisão Spec | Inspecionar efeitos extras de scaffolds | Implementado; revalidação v0.7.17 pendente |
| MEL-019 | Alta | TEST-04 correção sem efeito | Verificar resultado observado de cada correção | Parcial: TEST-05 registrou correção e reexecução; saídas parcialmente ocultadas |
| MEL-020 | Média | TEST-04 Context7 | Fontes alternativas compatíveis com a versão | Implementado; revalidação v0.7.17 pendente |
| MEL-021 | Alta | TEST-04 commit após continue | Autorização Git inequívoca | Exercitado TEST-05: continue recusado; commit local explícito 72512d5, sem push. TEST-0719-02: 17 arquivos autorizados, 18 commitados (desvio do agente); conferência exata dos caminhos incorporada, sem mecanismo de Git; sessão real pendente. |
| MEL-022 | Baixa | TEST-04 idioma | Respeitar idioma confirmado | Exercitado TEST-05: documentação e comunicação em português |
| MEL-023 | Alta | Manutenção da distribuição | Atualização explícita via releases, preflight, seleção, dry-run, preservação e doctor | Implementado; 16 testes do atualizador e integração isolada aprovados no UPD-03 e revalidados na candidata UPD-04; TEST-UPD-01 aprovado no escopo Claude Code por projeto; escopo global e OpenCode reais pendentes. TEST-0719-05: update.sh não validado para a v0.7.19 (depende de release publicada). Atualização real v0.7.18 → v0.7.19 aprovada em projeto Claude Code no macOS, com a release publicada; substitui a pendência do TEST-0719-05. Escopo global, OpenCode, Linux e WSL pendentes. |
| MEL-024 | Alta | MEL-023 | Generalizar snapshots/migração, incluindo v0.7.17; preservar symlinks e alterações | Implementado; 8 testes de descoberta, 3 de integração isolada e 59 regressões históricas aprovados no UPD-03; revalidação final UPD-04 aprovada (86/86); migração real TEST-UPD-01 aprovada no escopo Claude Code por projeto; 11 backups íntegros e idempotência comprovada. TEST-0719-05: migração real v0.7.18 → v0.7.19 por install.sh em projeto Claude Code aprovada com ressalvas; com conflito, o sdd-workflow fica na versão antiga (estado misto, não validado) e a mensagem de conflito para ele é imprecisa; resolver e executar de novo antes de usar. Com conflito, update.sh bloqueia tudo sem alterar arquivos, diferente do install.sh (estado misto). TEST-0721-07-R2: migração da v0.7.20 para a candidata v0.7.21 aprovada no OpenCode por projeto, core-only; escopo global não testado. I7: ensaio v0.7.21 → v0.7.22 com pacotes reais e download simulado, Claude Code e OpenCode, projeto e global. Depois da publicação, a atualização pela release real foi aprovada no mesmo escopo, no macOS, com os comandos dos agentes simulados (VALIDATION.md). |
| MEL-025 | Média | TEST-05 VAL-001 | Diagnosticar referências documentais inexistentes, distinguir obrigatórias/opcionais sem criar arquivos automaticamente | Proposta; confirmar em novos cenários |
| MEL-026 | Baixa | TEST-05 VAL-002 | Avaliar clarificação de decisões técnicas reversíveis sem enfraquecer aprovações materiais | A investigar |
| MEL-027 | Média | TEST-05 VAL-003 | Conferir evidência final por comando, código de saída e revisão efetivamente verificada | Proposta; confirmar causa |
| MEL-028 | A investigar | TEST-05 VAL-004 | Medir custo e benefício de revisão/clarificação no Light; preservar eixos até evidência suficiente | A investigar |

VAL-026 (string vazia) é decisão de produto, não correção automática da metodologia. Confirme causas e resultados em novos testes antes de expandir regras.

## v0.7.19 — escopo consolidado (publicada como pre-release)

UB Mode e ferramentas associadas fora do escopo. IDs novos agrupam melhorias relacionadas, sem substituir MEL-001–028.

| ID | Prioridade | Origem | Melhoria e critério de validação | Estado |
| --- | --- | --- | --- | --- |
| MEL-029 | Alta | Workflow | Encadear módulos e G0–G4 automaticamente respeitando autorizações; preparar próxima tarefa e retomar por evidências. | Em desenvolvimento; validação pendente. TEST-0719-06 (OpenCode, claude-sonnet-5): pedido natural não acionou o workflow com AGENTS.md carregado; citando-o, gates não foram cumpridos. Uma execução de cada. |
| MEL-030 | Alta | Contexto | Auditar 11 skills, reduzir prompts por referências seletivas, eliminar duplicação e medir tokens/contexto/interações. | Em desenvolvimento; validação pendente. TEST-0719-03 (Light mínimo, para comparação futura): 113 s, 34 turnos, US$ 0,93 informado pela CLI; métricas completas em VALIDATION.md. TEST-0719-04 (Strict mínimo): 634 s ativos, US$ 3,20 e 11 intervenções no cenário; métricas e subsídios de autonomia, proporcionalidade e complexidade operacional em VALIDATION.md. TEST-0719-06, subsídio: acionamento e gates só por texto, proporcionalidade percebida pelo modelo, comandos compostos frágeis sob permissões e relato final que não declara etapas puladas. |
| MEL-031 | Alta | Integrações | External Skills First: capacidade obrigatória, ferramenta preferencial, fallback seguro, detecção contextual e precedência SDD. | Em desenvolvimento; validação pendente |
| MEL-032 | Alta | EGM | Automatizar protocolo compatível, isolamento, consolidação, revisão focalizada, limites e retomada; confirmar Major/Blocker no alvo final. | Em desenvolvimento; validação pendente. TEST-0719-04: EGM feature_spec (5 a 8) exercitado em Claude Code com comando manual, Majors corrigidos e conferidos; a sessão recomendou revisão humana por proporcionalidade. |
| MEL-033 | Alta | Revisão | Um review.md permanente por feature; temporários exclusivos, evidência consolidada, preservar legado e retomada. | Em desenvolvimento; validação pendente. TEST-0719-04: review.md único mantido nas rodadas; não registrou o último hash da spec. |
| MEL-034 | Alta | Brownfield | Análise estrutural obrigatória antes de G1; preferir untangle-codebase compatível e diagnóstico sem escrita, fallback nativo, refatoração só autorizada. | Em desenvolvimento; validação pendente. TEST-0719-04: parcial. Análise nativa registrada só após intervenção; Untangle citada como não executada, sem verificar origem, versão ou restrição. |
| MEL-035 | Alta | Documentos | Templates proporcionais, fonte canônica, reduzir spec/plan/tasks, verificar cobertura, referências e consistência. | Templates e verificador estrutural implementados; validação pendente. TEST-0719-02: seção de evidências ausente falhou só no close; check-structure.py agora a exige (testes offline; sessão real pendente). Não bloqueante, sem correção na v0.7.19: com ID divergente em task.md, o verificador acusa seção de evidências ausente (exit 2) em vez de ID divergente (exit 1); o documento continua rejeitado. TEST-0719-04: seção de evidências verificada; agente desviou do cabeçalho do template (check-structure código 2) e usou status fora do formato. |
| MEL-036 | Média | Visual | Mermaid proporcional nos documentos existentes; IDs, consistência e sintaxe. | Diretrizes e pontos de inserção implementados; renderização real pendente |
| MEL-037 | Alta | Execução | Dependências, critérios integrais, contratos compartilhados, TDD, revisão, G4 e retomada sem repetir trabalho válido. | Em desenvolvimento; validação pendente |
| MEL-038 | Alta | Confiabilidade | Pré-requisitos, Docker, fontes oficiais, falhas de scripts, privacidade, isolamento, idempotência; conciliar MEL-002–028. | Em desenvolvimento; validação pendente |
| MEL-039 | Alta | Validação | Comparar baseline, testar três perfis, Greenfield/Brownfield, integrações e retomada nos agentes, migração v0.7.18, sem publicar antes de evidências. | Em desenvolvimento; validação pendente. TEST-0719-05: migração da v0.7.18 coberta no escopo de projeto Claude Code; só o sdd-doctor foi carregado na sessão. TEST-0719-06: OpenCode não validado e dispensado pelo usuário como requisito da v0.7.19; integração experimental. |
| MEL-040 | Alta | TEST-0719-01A | Compatibilidade Ponytail: simplificar a solução, preservar controles; plano Light explícito, invocação efetiva de sdd-implement antes de implementar, revisão aplicável e G4 comprovado. Repetir cenário isolado com Ponytail ativo. | Política incorporada; validação real pendente |
| MEL-041 | Alta | Integração Untangle | Instalação padrão automática da skill upstream fixada, global/projeto nos dois agentes; exclusão explícita, preservação de conflitos, diagnóstico e testes offline. | Implementado; execução real pendente. TEST-0719-04: só instalação no SHA fixado e menção; execução não validada, item permanece pendente. |
| MEL-042 | Alta | TEST-0719-01 com Ponytail | Setup Matt integrado: reutilizar configuração, delegar oficial quando invocável ou configurar contrato local pelo adaptador nativo SDD aprovado; sem slash adicional no fluxo normal, sem modificar upstream, preservar arquivos e validar consumidores. | Procedimento e regressões estáticas implementados; validação real pendente. TEST-0719-04: sdd-setup em Claude Code propôs, aguardou aprovação e gravou; instruções carregadas. OpenCode pendente. TEST-0719-06: setup no OpenCode aprovado (proposta, aprovação, gravação); workflow posterior não validado. |
| MEL-043 | Crítica | TEST-0719-01B | TDD antes de comportamento novo; Red real por critério e seams confirmados. | Implementado; validação real pendente. TEST-0719-03, não bloqueante e pré-existente: erro fatal do PHP sai com 255 e o journal só aceita Red entre 1 e 125; o agente adaptou o teste (@include), o que gerou achado de revisão e uma segunda rodada. |
| MEL-044 | Crítica | TEST-0719-01B | Revisão independente do delta material após correções; tracker e escopo real. | Implementado; validação real pendente |
| MEL-045 | Alta | TEST-0719-01B | Bootstrap limpo final isolado após mudanças de ambiente. | Implementado; validação real pendente |
| MEL-046 | Crítica | TEST-0719-01B | Handoff e verificador mecânico de ordem/cobertura declarada antes de G4. | Implementado; testes e sessão real pendentes |
| MEL-047 | Alta | TEST-0719-01B | Inventário de efeitos ativos do scaffold, sem ampliar critérios. | Implementado; validação real pendente |
| MEL-048 | Média | TEST-0719-01B | Referências de implementação somente na etapa pertinente. | Implementado; medir contexto real |
| MEL-049 | Média | TEST-0719-01B | Avisos de preparação/origem namespaced não interrompem instalação íntegra; preservar falhas e diagnóstico normal. | Implementado; validação pendente |

| MEL-050 | Crítica | TEST-0719-01C | Journal incremental privado, comandos capturados e histórico sem reconstrução. | Implementado; validação pendente. TEST-0719-02: recorrência de execuções citadas fora do journal (controle de concorrência, F003-T001). |
| MEL-051 | Crítica | TEST-0719-01C | Handoff explícito com journal e retorno ao workflow na mesma sessão. | Implementado; validação real pendente |
| MEL-052 | Crítica | TEST-0719-01C | Decisão G4 ATENDIDO/PENDENTE/BLOQUEADO; fechamento separado do check. | Implementado; validação real pendente |
| MEL-053 | Alta | TEST-0719-01C | Captura de argv, cwd, exit e log; passos separados e falhas não mascaradas. | Implementado; validação pendente. TEST-0719-02: ambiente de testes não registrado além do argv; complemento candidato: lista restrita (versões, imagem, hash de overrides), sem segredos. |
| MEL-054 | Alta | TEST-0719-01C | Pareceres Standards/Spec e reinvocação code-review no delta material. | Implementado em parte; exercitado nas rodadas do I6. TEST-0719-02: journal guarda só referências; complemento candidato: persistir o texto dos pareceres junto ao journal. TEST-0719-04: journal guardou resumos dos pareceres; transcrições preservadas fora do repositório. TEST-0720-01: resumos aceitos como arquivos de parecer e full_reports true; originais só na transcrição. Integralidade não validada; resolver semântica/proveniência antes da release. TEST-0720-02: declaração incorreta sobre bloqueio de fechamento na T001, corrigida por adendo; T001/T003 sem pareceres integrais no journal. C9 reprova a rodada; recorrência a corrigir antes da release. I3 em `feature/v0.7.22`: ordem da revisão (read → `review-start` → disparo) e linha literal do veredito na SKILL.md carregada; I6-R1: origem e identidade por eixo, alvo no parecer e comparação opcional com a transcrição do Claude Code. I6-R3: no Claude Code, o texto integral é arquivado a partir da transcrição; no Strict, parecer sem essa prova (`unproven-review`) bloqueia handoff e close até decisão humana. Segue parcial: independência do revisor não comprovada; outros agentes sem transcrição confirmada. I6-R5: arquivo com ID de subagente é comparado com a transcrição; continua parcial (autoria e independência não comprovadas). |
| MEL-055 | Alta | TEST-0719-01C | Referências antes da etapa correspondente, journal antes do scaffold. | Implementado; validação real pendente |
| MEL-056 | Crítica | TEST-0719-01D | Fingerprint do worktree no início/fim da revisão, comandos finais e fechamento; detectar delta não declarado. | Implementado; validação pendente |
| MEL-057 | Alta | TEST-0719-01D | Evento regression separado de Green inicial; preparação capturada em prepare. | Implementado; validação pendente |
| MEL-058 | Alta | TEST-0719-01D | Review-start antes de cada invocação; reinvocação real e alvo estável após correções. | Implementado; validação pendente |
| MEL-059 | Alta | TEST-0719-01D | Captura de preparação, horários e trilha privada de rejeições. | Implementado; validação pendente |
| MEL-060 | Alta | TEST-0719-01D | Contexto focalizado por perfil nos dois eixos, consulta adicional sob demanda. | Implementado; validação pendente |
| MEL-061 | Alta | TEST-0719-01D | Conferência semântica do relatório com rotas, testes, revisão e limitações reais. | Implementado; validação pendente |
| MEL-062 | Média | TEST-0719-01D | Setup agrupado, baseline mínimo, G0–G4 e gravação segura por conteúdo aprovado. | Implementado; validação pendente |
| MEL-063 | Média | TEST-0719-01D | Horários e métricas observadas, sem estimar tokens ausentes. | Implementado; validação pendente |
| MEL-064 | Crítica | TEST-0719-01E | test-write distinto de mudança de comportamento. | Implementado; validação pendente |
| MEL-065 | Crítica | TEST-0719-01E | Red/Green com múltiplos CA comprovados por uma execução. | Implementado; validação pendente |
| MEL-066 | Crítica | TEST-0719-01E | Validação de prefixo antes de aceitar evento/comando tipado. | Implementado; validação pendente |
| MEL-067 | Alta | TEST-0719-01E | Subcomandos tipados com associação automática, falhas preservadas e retry por finalidade. | Implementado; validação pendente |
| MEL-068 | Alta | TEST-0719-01E | argv literal e exemplos Bash/Zsh sem expansão de comando por variável. | Implementado; validação pendente |
| MEL-069 | Alta | TEST-0719-01E | Não importar scripts executáveis incompatíveis do scaffold. | Implementado; validação pendente |
| MEL-070 | Alta | TEST-0719-01E | Preflight determinístico proporcional antes da revisão. | Implementado; validação pendente |
| MEL-071 | Alta | TEST-0719-01E | Reinvocação real e contrato instalado de code-review em cada rodada. | Implementado; validação pendente |
| MEL-072 | Alta | TEST-0719-01E | Decisões pendentes persistidas e close-manual explícito, separado de check consistente. | Implementado; validação pendente |
| MEL-073 | Alta | TEST-0719-01E | Contexto sem ancoragem em conclusões do implementador. | Implementado; validação pendente |
| MEL-074 | Alta | TEST-0719-01F setup | Iteração explícita de caminhos Bash/Zsh, globs citados e conferência da contagem. | Política implementada; validação real pendente |
| MEL-075 | Alta | TEST-0719-01F setup | Diff integral de todos os arquivos e conferência de destinos antes da primeira escrita. | Política implementada; validação real pendente |
| MEL-076 | Média | TEST-0719-01F setup | Distinguir ausência esperada de erro real/UNKNOWN. | Política implementada; validação real pendente |
| MEL-077 | Alta | TEST-0719-01F Context7 | Doctor contextual distingue instâncias, origem, conexão e consulta comprovada. | Política implementada; validação real pendente |
| MEL-078 | Alta | TEST-0719-01F Context7 | Setup registra preferência durável pelo MCP autenticado identificável, sem credenciais ou alteração de MCP. | Política implementada; validação real pendente |
| MEL-079 | Alta | TEST-0719-01F Context7 | Workflow evita repetir instância falha e usa alternativa segura, sem presumir autenticação. | Política implementada; validação real pendente |
| MEL-080 | Alta | TEST-0719-01F Context7 | Regressões estáticas do contrato; seleção e fallback em sessão real. | Testes adicionados; execução offline e real pendentes |
| MEL-081 | Média | TEST-0719-01F | review-pass tipado, mesmo schema e validação de alvo/pareceres. | Implementado; testes pendentes |
| MEL-082 | Média | TEST-0719-01F | Ajuda explícita de verify/CA e exemplo correto; não confundir up/stop com prova. | Implementado; testes pendentes. TEST-0719-03, não bloqueante: o agente precisou ler o código de check-execution.py para montar os eventos. TEST-0719-04: recorrência; a sessão leu o verificador e simulou o journal para planejar os Reds. TEST-0720-01: comandos tipados utilizados sem JSON manual nem leitura do código; validado no escopo Light, demais perfis pendentes. |
| MEL-083 | Média | TEST-0719-01F | Preflight verifica overrides EditorConfig, sem confundir Compose config com lint. | Política implementada; validação real pendente |
| MEL-084 | Alta | TEST-0719-01F | Respeitar foreground/background do contrato real; alternativa autorizada se indisponível. | Política implementada; validação real pendente. TEST-0719-02: não surtiu efeito; 14 chamadas de agente sem definir primeiro plano (recorrência do 01F). |

| MEL-085 | Alta | TEST-0719-02 G0 | Separar classificação de risco da abrangência. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-086 | Alta | TEST-0719-02 G0 | Identificar produto antes de definir features. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-087 | Alta | TEST-0719-02 G0 | Avaliar decomposição antes de dispensar módulos. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-088 | Alta | TEST-0719-02 G0 | HLD/LLD por decisões compartilhadas, sem duplicação. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-089 | Alta | TEST-0719-02 G0 | Roadmap por capacidades e dependências. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-090 | Média | TEST-0719-02 G0 | Justificar módulos dispensados no registro G0. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-091 | Média | TEST-0719-02 planejamento | Agrupar aprovações materiais relacionadas. | Política implementada na candidata v0.7.20; validação comportamental pendente |
| MEL-092 | Alta | TEST-0719-02 HLD | Avaliar exposição de rede sem autenticação. | Candidata |
| MEL-093 | Alta | TEST-0719-02 planejamento | Confirmar invocação efetiva das skills donas. | Política implementada na candidata v0.7.20; validação comportamental pendente. TEST-0719-02: sdd-hld, sdd-lld e sdd-roadmap lidas pelo shell e nunca invocadas; divergência direta/skill na atualização de status. TEST-0719-04: sem a instrução no AGENTS.md o workflow não foi acionado (uma observação, não confirmada); primeira resposta sem sdd-spec. TEST-0719-06: skills não invocadas no pedido natural no OpenCode, apesar da instrução carregada. |
| MEL-094 | Alta | TEST-0719-02 specs | Rastreabilidade de critérios compartilhados entre features. | Política implementada na candidata v0.7.20; validação comportamental pendente. TEST-0719-02: CA-013 contraditório com CA-002/005 só detectado na validação final; complemento candidato: conferência cruzada de CA antes do G1. |
| MEL-095 | Alta | TEST-0719-02 specs | Verificador estrutural e referências entre specs. | Parcial (I2) em `feature/v0.7.22`: o verificador lista em uma execução os desvios de formato, arquivos ilegíveis e inconsistências já detectadas, com localização; cobertura, ondas e plano só são conferidos com o formato válido. Formato aceito inalterado; documento com os dois tipos de problema sai com 2 em vez de 1. Referências entre specs seguem candidatas. |
| MEL-096 | Alta | TEST-0719-02 specs | Preservar specs aprovadas durante redistribuição. | Candidata |
| MEL-097 | Crítica | TEST-0719-02 F001-T002 | Snapshot no close e registro de entrega restrito a status/CA/evidências canônicos; fingerprint completo preservado, rejeitar delta material. | Exercitado no TEST-0719-02: quatro record-delivery em tarefas sucessivas. Rejeição de delta material comprovada só offline. TEST-0719-04: record-delivery exercitado em Strict com task.md individual. |
| MEL-098 | Alta | TEST-0719-02 F001-T002 | Check histórico separado de check atual; exigir close e logs íntegros, não usar histórico como prova de alvo novo. | Exercitado no TEST-0719-02: check --historical ATENDIDO em seis journals. Recusa de log adulterado não exercitada em sessão real. |
| MEL-099 | Alta | TEST-0719-02 F001 | Journal e logs privados persistentes fora do worktree, referências duráveis, sem reconstruir registros antigos. | Parcial no TEST-0719-02: journals persistidos fora do worktree. A cópia privada da F001 não levou os 10 pareceres nem a spec original; a metodologia não grava pareceres. |
| MEL-100 | Alta | TEST-0719-02 achados 1 e 2 | Múltiplos ciclos Red–Green por CA (fatias), com referências distintas, red-reject para Red que nasce verde e ciclo incompleto bloqueando o handoff; schema 3. | Implementado; 1ª revisão independente não aprovou; 2ª aprovou com ressalvas, sem bloqueadores; validada em sessão real no TEST-0719-03 (dois ciclos Red–Green), o que resolve o bloqueio desta melhoria; caminhos negativos cobertos só offline. A publicação ainda depende da matriz em VALIDATION.md. red-reject descarta um Red aceito por vez. Não bloqueantes, sem implementação na v0.7.19 (avaliar depois): novo test-write após red-reject; referências comparadas como texto, por Red e Green; Red que falha ao executar só se resolve pela mesma referência; estado redundante e muitos conjuntos em check(); cobertura de mutação parcial; com Red que falhou ao executar pendente em ciclo reaberto, red-reject descarta o Red aceito (recuperável por regression, test-write e a mesma referência). |
| MEL-101 | Média | TEST-0719-02 achados 3 e 10 | Validação integrada de features e releases, incluindo quando repetir a instalação limpa. | Candidata para versão futura; não implementada. |

| MEL-102 | Alta | Claude Code Setup; R21-06 | Setup inteligente: adaptar abordagem read-only de claude-automation-recommender na sdd-setup/doctor; recomendar MCPs, hooks, skills, subagents e plugins somente pertinentes, verificar origem/compatibilidade e separar recomendação/configuração/invocação. Testar aprovação por diff, preservação, idempotência e recarga nos dois agentes. Sem ampliar permissões Git, executar testes fora do Docker, instalar por rotina ou alterar settings pessoais. | Implementada no I5 da v0.7.23 (seção própria); comportamento do agente visto em uma sessão no I7, só no Claude Code; recarga nos dois agentes não validada |
| MEL-103 | Alta | R21-06, MEL-030/063, F-07 | Benchmark: baseline v0.7.21, A/B por ferramenta e combinação em cenários equivalentes, cache frio/quente e custo de preparação/recuperação. Medir tokens de entrada/saída/cache, custo total, tempo, comandos, chamadas e intervenções quando disponíveis. CA, TDD, revisão, G4 e C9 não podem regredir. Não converter estimativas em economia real. | Baseline no I1 e comparação no I6 da v0.7.23 (seções próprias), sem ferramentas novas. Comparação por ferramenta não executada |
| MEL-104 | Alta | Headroom; MEL-103 | Compressão opcional: headroom-ai isolado, modo conservador/cache, primeiro payload sintético não crítico. Conferir roteamento/provedor, termos, modelo, restauração de configuração, cache e exclusões. Preservar integralmente instruções/skills, aprovações, CA, regras, journal, Red/Green, pareceres e achados de segurança; testar conteúdo raro, negativo, erros e recuperação do original. Se proteção insuficiente, não rotear fluxo crítico; fallback direto. Desligar beacon, memória, learn/apply, output shaping e serviços persistentes inicialmente; proteger cache/logs/credenciais. Validar economia sem regressão C9. | Proposta; avaliada só pela documentação no I6 da v0.7.23 e não integrada nesta versão (seção do I6) |
| MEL-105 | Alta | Graphify; análise Brownfield/MEL-041 | graphifyy isolado, AST local e consultas restritas em G0/G1/G3; conferir relações extraídas/inferidas na fonte, frescor/escopo em Laravel e Spring Boot/React. Grafo não é verdade arquitetural; fallback nativo e Untangle por finalidade. Sem geração global no Light, hooks de bloqueio, watch, rede ou semântica externa por padrão. Grafo como cache derivado privado, sem ocultar mudanças de código do fingerprint. | Proposta v0.7.24; não implementada |
| MEL-106 | Alta | Cloudflare Security Audit; MEL-092 | Threat model validado por responsáveis quando aplicável, invariantes G0–G3 e diff review em G4 para alterações sensíveis. Evidência vinculada ao alvo, política SDD de bloqueio/aceitação de risco; sem substituir Standards/Spec, EGM ou TDD. Baseline de achados conhecidos não implica risco aceito. Auditoria abrangente/sandbox apenas com autorização de escopo, custo, agentes e rede; ambiente descartável, fonte read-only, relatórios privados, sem teste em produção. Validar achados, limites e ausência de bypass; preservar replay legado se contrato evoluir. | Proposta v0.7.25; não implementada |
| MEL-107 | Média | Task Observer; F-01–08 | sdd-observer experimental: retrospectiva por evento relevante, journal/trace/feedback autorizado como dados; distinguir falha metodológica, desvio do agente e ambiente; deduplicar MEL, propor causa, menor correção e regressão com fonte. Não gravar regras duráveis, skills ou gates automaticamente; separar observação de decisão humana. Sem checkpoint a cada três tarefas, hook permanente ou burocracia Light. Medir overhead e proteger dados. | Proposta v0.7.26; não implementada |
| MEL-108 | Média | Claude-Mem; R21-04/06 | Memória opcional: consultar por projeto somente quando faltar contexto após fontes canônicas e report --resume, validar revisão/HEAD e aprovações originais. Memória é pista, não prova. Testar troca de agente, memória conflitante/antiga, ausência do worker e rollback. Captura consentida, provedor, retenção, isolamento e versão; desligar inicialmente cloud sync, telemetria, imagens, work_state concorrente, auto-clear, file-read gate e injeção semântica automática. Evitar duplicidade com Headroom memory/learn e sdd-observer; computar custo do observador. | Proposta v0.7.27; não implementada |

## Propostas pós v0.7.21 — referências e condições (2026-12-15)

MEL-102–108 são propostas, não achados de auditoria ou correções implementadas. Reutilizam itens anteriores sem reabrir histórico. Revisões consultadas para avaliação, não pins de instalação:

| Backlog relacionado | Upstream | Revisão consultada e licença indicada |
| --- | --- | --- |
| Setup (MEL-102) | [Claude Code Setup](https://github.com/anthropics/claude-plugins-official/tree/13c93bde72a6e3b1d001eab1bec73f9177f4fe1c/plugins/claude-code-setup) | Plugin 1.0.1; 13c93bde; conferir LICENSE/atribuição antes de adaptar |
| Eficiência (MEL-104) | [Headroom](https://github.com/headroomlabs-ai/headroom/tree/7969f3b16b657f5a7538a089eeca218f8643fc9e) | 0.46.0 no checkout; Apache-2.0 |
| Estrutura (MEL-105) | [Graphify](https://github.com/Graphify-Labs/graphify/tree/27692ddcecec0e183315329e8f418a7c1ff62244) | 0.9.130 no checkout; Apache-2.0 |
| Segurança (MEL-106) | [Security Audit Skill](https://github.com/cloudflare/security-audit-skill/tree/8304034de403082b389a20eeef0e19ad4bc2078c) | 8304034d; MIT |
| Observação (MEL-107) | [Task Observer](https://github.com/rebelytics/one-skill-to-rule-them-all/tree/a93f141768b7d1b69a7e6b6442d2fdfa9817fd75) | Skill 3.15.3; CC-BY-4.0 declarada; atribuir autores e indicar adaptações |
| Memória (MEL-108) | [Claude-Mem](https://github.com/thedotmack/claude-mem/tree/edf801ed0432496f15a3ca3853094ab459b7d240) | 17.10.0 no checkout; Apache-2.0 do core público, não das áreas comerciais reservadas |

Limites: inspeção de documentação e contratos selecionados, não auditoria completa de scripts, segurança, dependências, termos de provedores ou compatibilidade real. Benchmarks externos do Headroom (21–57% de tokens de entrada nos quatro cenários publicados) e Graphify não demonstram economia SDD. Headroom inspeciona tráfego em texto claro, pode armazenar originais sem criptografia e emitir beacon por padrão; Claude-Mem usa provedor de inferência configurado, armazenamento local não garante processamento offline; Graphify usa AST local e pode usar modelo externo na etapa semântica; Cloudflare pode demandar muitos agentes. Conferir contratos/versões e autorizar antes de habilitar. Preservar Python 3.10/core-only. Primeira entrega futura: recomendação/gestão de integrações sem impor as seis ferramentas. Roadmap não autoriza implementação.

## Evidência de uso real — StockFlow / OpenCode (v0.7.20)

Auditoria supervisionada: G0–G3 sustentados; G4 ficou pendente corretamente. Não duplicar IDs. A referência é a auditoria sanitizada, não os logs privados da sessão.

| Achado | Itens existentes | Critério adicional do ciclo v0.7.21 |
| --- | --- | --- |
| AUD-01/02/03 | MEL-031, MEL-049 | Distinguir destino do instalador de raízes compatíveis; inventariar candidatos ancestrais, hashes e divergências; confirmar a origem na sessão. Diagnóstico normal não deve falhar apenas pela ausência de .opencode; install-check preserva destino obrigatório. |
| AUD-04 | MEL-088/090/094 | Decidir necessidade de HLD/LLD no G0; encaminhar módulos donos antes de concluir G1 sem solicitação separada; preservar aprovações e dispensa justificada. |
| AUD-05 | MEL-093 | Distinguir leitura de invocação observada antes do artefato; fallback autorizado quando indisponível; testar comportamento real. |
| AUD-06 | MEL-056/058, MEL-097/098, R21-01 | Exigir cadeia observável entre alvos de revisão, delta e regressões vinculadas ao alvo novo; preservar journals históricos. |
| AUD-07/08 | MEL-084, R21-04/05 | Respeitar contrato de revisão, aguardar e agregar eixos; falha de provedor mantém gate pendente, sem parecer fabricado. |
| AUD-09 | MEL-043/100, R21-01 | Evidência Red proporcional à falha observada; não atribuir falha de bootstrap a asserção funcional não alcançada. |
| AUD-10 | MEL-030, R21-06 | Medir cenários comparáveis antes de declarar ganho de eficiência. |

Primeiro incremento: diagnóstico de caminhos compatíveis e correção do roteamento HLD/LLD e tarefas/plano; testes offline adicionados, execução e validação real pendentes. Inventário estático não é resolvedor universal de precedência nem enforcement de invocação. Demais achados continuam pendentes de implementação/validação no escopo vigente.

Segundo incremento (AUD-06 / MEL-056/058 / R21-01): novos journals com observação de escrita e vereditos ativam cadeia causal, checkpoint de conteúdo na primeira revisão, delta registrado e evidência de CA vinculada ao novo alvo. Replays de journals anteriores preservam seu modo. Testes de bloqueio e retomada adicionados; validação CI e real pendentes. O mecanismo verifica consistência de hashes, não semântica, nem autenticação de revisores.

Terceiro incremento (AUD-07/08 / MEL-084 / R21-04/05): registro privado tipado de rodada interrompida por cota, falha, cancelamento, retorno inválido ou modo indisponível; relatório derivado separa interrupções de pareceres finais. Nova rodada exige os dois eixos; sem reciclar PASS parcial. Política mantém contrato real foreground/background, sem adaptação unilateral. Testes offline adicionados; CI e validação comportamental pendentes. Não autentica origem do retorno nem prova o modo de delegação, que depende da interface real do agente.

Quarto incremento (AUD-05 / MEL-093 / R21-01): diagnóstico opcional de chamadas Skill em JSONL Claude e export JSON OpenCode por intervalo explícito, com pareamento de retorno, hash do trace e distinção entre carregamento, falha e chamada observada. Sem leitura de bancos, hooks ou publicação de logs. Testes de formatos sintéticos adicionados; execução CI e validação com traces reais pendentes. Não comprova contrato, origem ou autorização e não impede escrita direta.

Quinto incremento (AUD-09 / MEL-043/100 / R21-01): modo Red focalizado para novos journals, com classificação funcional/bootstrap definida pelos CA, marcador literal pré-declarado e conferido no recibo/log e fingerprint, replay sem retroatividade e resumo TDD sanitizado. Testes de rejeição, retentativa e histórico adicionados; CI e validação real pendentes. Não interpreta semanticamente a falha, não autentica declarações e não substitui revisão dos testes/logs.

Sexto incremento (AUD-10 / MEL-030 / R21-04/05/06): visão compacta report --resume reutiliza replay/check, indica pendências, recibos e revisão aberta, confere alvo ancorado, soma somente durações observadas. Orientação de retomada seletiva e comparação de métricas sem novos gates ou arquivos de checkpoint. Testes offline adicionados; CI e medição real comparável pendentes. Não comprova ganho de tokens, custo ou tempo de sessão.

Sétimo incremento (R21-03): snapshot v0.7.20 diretamente da árvore publicada skills f7d88dd5aee135be97c97a62ec53136ad40b18c1 (tag commit 0df5dd71af4bc8567e2616228240aaa29ade332b), marcadores da candidata v0.7.21 sincronizados para ensaio. Updater preserva bit executável dos arquivos extraídos e recusa backup symlink já no dry-run. Testes integrados usam update.sh e install.sh reais, tarball local e GH/CLIs simulados nos quatro escopos; preservação de configurações, integrações, backups, conflitos e idempotência. CI pendente; não é atualização contra release publicada nem prova de recarga real. Nenhuma release/tag criada.

Oitavo incremento (estabilização): CI do quinto incremento falhou nos três ambientes por regressão do limite de tamanho da skill sdd-implement (299/300 sem falha por job). Texto principal condensado preservando o limite e a referência detalhada de Red focalizado; teste não relaxado. Matriz comportamental e critérios de publicação registrados em VALIDATION.md. Não executados agentes reais neste ambiente; novo CI pendente.

Nono incremento (revisão técnica focalizada): prevenir substituição silenciosa de revisão causal aberta e exigir registro de interrupção antes de registrar correções; manter âncora de retomada após BLOCKED/interrupção. Quatro regressões adicionadas; histórico anterior preservado. CHANGELOG.md consolida candidata e pendências sem declarar release pronta. CI final e provas reais pendentes.

### Correções pós TEST-0721-06 (Light)
Auditoria reportada: F-01 origem/revisão Matt (MEL-031/R21-01); F-02/F-03 evidência de ambiente e Red por CA (MEL-043/100); F-04/F-06 declarações e handoff (R21-01/05); F-05/F-07 plano e proporcionalidade (R21-02/06, MEL-030); F-08 fingerprint/cópia limpa (MEL-056/058, R21-01). Não abrir novos gates nem aprovar C9 por teste offline.
Décimo incremento: F-01 — check-matt-origin.py focalizado, metadados de recibo/lock por escopo, hash do contrato e comparação com DEPENDENCIES; ausência, divergência e conflito explícitos. Política de conferência do contrato antes de consumo inclusive Light/direto, reuso sem diagnóstico global obrigatório. Oito regressões; CI e validação real pendentes. Não autentica origem nem altera pin, configurações ou skills externas.

Décimo primeiro incremento: F-02/F-03 — novos journals com --criterion-evidence: CA environment comprovado por environment-check tipado antes da revisão, sem TDD artificial; mudanças relevantes invalidam evidência; Red isolado por CA, compatibilidade de journals anteriores. Sete regressões offline. Correção das três referências cruzadas do incremento 10 detectadas no CI; teste preservado. Não há prova semântica do marcador/execução. CI e repetição real pendentes.

Décimo segundo incremento: F-04/F-06 — read tipado recupera a referência instalada, imprime e arquiva bytes/hash privados em novo modo --reference-evidence; replay confere, event genérico não declara hash. Report distingue referência declarada de recuperada e lista recibos de bootstrap/verify. Handoff fiel em quatro campos no registro existente, sem novo gate/documento obrigatório. Cinco regressões offline. C9 permanece pendente de validação real; captura não demonstra compreensão. CI pendente.

Décimo terceiro incremento: F-05/F-07 — Light com G0 e IDs/tipos de CA estáveis, prova prevista e plano curto antes do init/escrita; rota change para ambiente escrito manualmente, sem scaffold fictício; evitar README/artefatos, consultas e preflights redundantes; preservar verificação final, bootstrap limpo aplicável, revisão, TDD funcional e gates. Cinco regressões offline (quatro estáticas e uma de fluxo do journal). CI incremento 11 aprovado; CI atual e benchmark real pendentes.

Décimo quarto incremento: F-08 — --target-evidence mantém instruções/skills no inventário, exceção estreita .DS_Store não rastreado regular não executável; deltas incluem bit executável, scaffold com paths, primeira revisão confere baseline/deltas desde init. Bootstrap executa no cwd de cópia isolada, manifesto selecionado comparado ao alvo revisado antes/depois, recibos vinculados no report. Nove regressões offline. Não prova seleção completa, isolamento, autoria ou alterações transitórias. Journals anteriores preservados. CI incremento 12 aprovado; CI atual e real pendentes.

Décimo quinto incremento: congelamento funcional e revisão integrada. Corrige associação de passos de bootstrap de cópias diferentes e repetição parcial após falha no novo modo de alvo; três regressões (duas de cópia, uma com todos os modos e retomada). Preserva journals candidatos anteriores sem metadado interno, journals legados e controles existentes. CI 11–13 aprovado; CI 14 parcial e SHA final pendente no momento do registro. Matriz real, C9 e economia ainda não demonstrados. Não publicar; somente correções de regressões comprovadas.


### Confirmação posterior do CI (2026-12-15)

A candidata funcional `92e5aa6bef3005b0600763ce6b80f38430185ca0` concluiu [CI 49610074584](https://github.com/djonathanassis/sdd-forge/actions/runs/49610074584) com 3/3 jobs aprovados (Ubuntu 3.10/3.13, macOS 3.13); 353 testes confirmados no Ubuntu 3.10. VERSION e snapshot v0.7.20 preservados. Esta atualização documental não altera a candidata funcional, não reclassifica resultados históricos nem aprova C9. Continuar TEST-0721-06 e matriz de VALIDATION.md antes de publicar; MEL-102–108 aguardam ciclos futuros e autorização própria.

### Auditoria TEST-0721-06-R2 e correções de estabilização

Ver VALIDATION.md. A-01 (alta) confirma lacuna de preparação após change ambiental manual; M-01–07 e B-01–07 são achados reportados, não itens automaticamente concluídos. Relacionar A-01 a MEL-050/053 e R21-01/02; M-01/M-05 a MEL-059/100; M-02 a MEL-056/097; M-03/M-06/M-07 a MEL-054/060/061 e R21-01; M-04 a MEL-030/063 e MEL-103; B-01 a MEL-093. Demais limites preservados no relato de validação. Sem novos IDs duplicados, sem ampliar o core.

Incremento 16: corrige A-01 em novos journals de ambiente (--criterion-evidence, metadado interno environment_prepare); captura prepare real após change ambiental manual, separa ordem de sucesso, preserva trava de scaffold e replay anterior. Report/--resume listam recibos associados e não inferem completude. Quatro regressões CLI e ampliação do teste integrado com lockfile. CI e R3 pendentes; nenhum registro R2 alterado. Próximos incrementos propostos: 17 rejeições/retentativas M-01/M-05; 18 integridade do ferramental M-02; 19 revisão/cobertura/fidelidade M-03/M-06/M-07; 20 trace B-01; 21 regressão e R3. Não antecipar integrações ou alterar VERSION.

Incremento 17 (M-01/M-05, R21-01/04): report, --resume e check expõem diagnóstico auxiliar de rejeições; novos journals --attempt-evidence vinculam retentativa à última tentativa descartada da mesma finalidade e exigem motivo prévio para alteração de argv/marcador. Handoff reconhece snapshot do diagnóstico e close exige conferência atual; histórico mantém decisões registradas e distingue diagnóstico posterior. Sem prova de completude/autenticidade ou equivalência semântica. Seis regressões novas e fluxo integrado atualizado. CI e R3 pendentes; M-02 e demais achados continuam abertos.

Incremento 18 (M-02, R21-01): --tool-evidence fixa manifesto SHA-256 dos sete arquivos distribuídos de sdd-implement, independentemente de Git. Operações atuais conferem igualdade, referências recuperadas vinculam-se ao init, close registra hash do manifesto. Report/--resume sinalizam divergência/indisponibilidade, histórico preserva replay sem exigir instalação original. Escopo focalizado, não proteção integral de skills ignoradas ou autenticação do ferramental. Sete regressões novas e teste integrado ampliado. CI incremento 17 (49652086224) passou 3/3, 363 testes no Ubuntu 3.10; CI incremento 16 teve dois jobs aprovados e macOS cancelado. CI atual e R3 pendentes.

Incremento 19 (M-03/M-06/M-07, R21-01/06): mapeamento requisito → CA → cenário/prova no plano existente, combinações relevantes e exclusões justificadas; correção aditiva de teste exige regressão e dois eixos no novo alvo, sem Red artificial ou dispensa de revisão. Modelos neutros por eixo em revisao.md, idioma/escopo, tracker quando pertinente, logs selecionados sem conclusões prévias; minimização não é isolamento. Conferência material de cobertura, cache, causa de rejeição, retentativas, sugestões e ações no handoff existente, sem novo gate. Quatro regressões estáticas e uma CLI de cobertura aditiva após PASS. CI 18 (49654871678) 3/3 aprovado, 370 testes Ubuntu 3.10. CI 19 e R3 pendentes; não prova semântica ou redução de tokens. M-04/B-02 e demais limites continuam abertos.

Incremento 20 (B-01, MEL-093/R21-01): adaptador do envelope JSONL assistant/user reconhece a chamada exata mcp__opencode__skill com input.id e retorno correlacionado, além de Skill/input.skill. Seleção pelo formato (--agent claude-code para JSONL, --agent opencode para export messages); não prova identidade do runtime. IDs duplicados, retorno fora de intervalo, anterior, erro/ausência de texto ou sessão explicitamente divergente não produzem sucesso. Seis regressões sintéticas e documentação; nenhum trace bruto ou dado privado publicado. CI 19 (49657240453) ainda não concluído na preparação deste incremento; nenhum job com falha observado. CI 20 e confirmação real R3 pendentes. B-02 e limites de origem, compreensão e independência permanecem.

Incremento 21: consolidação documental. CI 19 (49657240453) 3/3 aprovado, 375 testes no Ubuntu 3.10; CI 20 (49658622413) 3/3 aprovado, 381 testes em cada ambiente no SHA 7e755f3a17b4cde98824349789d62d0893351d60. VERSION/11 marcadores, árvore migration/v0.7.20 e pins conferidos. Protocolo R3 em VALIDATION.md, sessão nova após setup, mesmo pedido natural, auditoria separada e métricas comparáveis. Sem alteração de código, novos gates ou integrações. R3/C9 e matriz restante não executados; nenhum MEL/R21 encerrado apenas pelo CI. Novo commit documental exige seu próprio CI final antes da publicação.

Incremento 22: R3 autoauditado, 16 PASS/4 FAIL, C9 FAIL leve; ver VALIDATION.md. N-02/M-03: cruzamentos representativos de classes explicitamente nomeadas, exclusões justificadas, custo não dispensa cobertura. N-03/N-07/N-08: report com partição dos exits por recibo e tabela de exit bruto/tipo/CA/disposição, --resume compacto; não altera última evidência válida nem replay. N-01/M-07: métricas não consultadas versus indisponíveis, fontes e motivos explícitos. Quatro regressões novas, CI pendente; M-04/N-06 (redundâncias) seguem para 23, sem integrações novas. C9 e R4 pendentes; não encerrar MEL/R21 por alteração de contrato.

Incremento 23 (M-04/N-05/N-06): economia instrucional por fase: status compacto/consulta de ignore focalizada sem perder inventário necessário; leitura integral e não duplicada; ajuda sob demanda; report por fase e resume para retomada com fontes atuais; recomendação de sessão nova após setup substancial. Preserva recibos, logs privados, checks, bootstrap, revisão e verificação final. Quatro testes estáticos novos; CI 22 (49711043113) aprovado 3/3. CI 23 e medição real pendentes. Sem novos gates, dependências ou ferramentas externas. Congelar escopo; 07, Strict, Brownfield, R4 e demais cenários conforme VALIDATION.md. Não encerrar MEL-103/R21-06 por mudança de texto.

Incremento 24 (TEST-0721-07, defeitos comprovados): bloquear resíduos Python na fonte das skills próprias antes de dry-run/instalação, doctor alerta resíduos instalados, testes de importação não geram bytecode; dry-run exibe ações por módulo e snapshot reconhecido. Não apagar extras nem relaxar diff. 07 aprovado com ressalvas, duas falhas observadas, repetir em cópia limpa; CI 23 aprovado 3/3, 389 testes Ubuntu 3.10, novo CI pendente. Sem alteração da metodologia ou publicação.

Encerramento do incremento 24 (TEST-0721-07-R2, 11/11 critérios PASS): CI 24 (49716580462) aprovado 3/3, 392 testes em cada ambiente no SHA 081f19347fc3183a3953594064042f3b32156f61. Resolvidos no escopo exercitado (macOS, OpenCode por projeto, core-only): aceitação de resíduos Python na fonte, doctor sem sinalização de resíduos instalados e dry-run genérico. Destino já contaminado continua conflito preservado (exit 2), com reconciliação manual, por desenho. Permanecem pendentes: update.sh contra release e escopo global (MEL-023, R21-03), Claude Code, integrações reais, invocação das skills em sessão com modelo, Linux, concorrência e interrupção. Próximo: Greenfield Strict (TEST-0721-01, depois 02), não iniciado. C9, R4, matriz restante e publicação continuam abertos; nenhum MEL/R21 encerrado por este resultado.

Incremento 25 (EGM 0.2.0, MEL-032): instalação e atualização no Claude Code delegadas ao usuário, com commit fixado; doctor compara com a referência, G2 trata `not run` e `accepted trade-offs` como pendência. Regressões offline em tests/test_egm_0721.py. Revisão do autor: M-1, M-2, M-3, L-1, L-3, L-4 e L-5 corrigidos. L-2 (baixa) aberto: o doctor deve sinalizar plugin EGM registrado sem pasta de skills e candidato OpenCode sem installation.json, hoje omitidos. Pendentes: CI, `feature_spec` completo em Claude Code com o 0.2.0 (só então atualizar EGM_VALIDATED_VERSION) e despacho real no OpenCode 1.18.29. V2 aguarda a upstream.

Auditoria independente do incremento 25 (OpenCode, NO-GO): B1–B6, S-06, S-08, A-02 e A-03 tratados; ver VALIDATION.md. Não bloqueantes, abertos e sem implementação neste incremento:
- S-03 / P-06 / P-07: Doctor mistura inventários Claude Code e OpenCode.
- S-04: Doctor apresenta commit UNKNOWN como divergente; separar "não registrado" de "diferente".
- S-05 (inclui L-2): diagnóstico incompleto de instalações parciais (plugin sem pasta de skills, candidato OpenCode sem installation.json) e de recibos inválidos.
- S-07: comparação de versões do Doctor com limites numéricos e zeros iniciais.
- A-04: códigos de saída inconsistentes no adaptador experimental OpenCode e SHA incorreto no dry-run, que mostra a referência em vez do `--egm-ref` informado.
- Doctor compara só o commit registrado, sem conferir conteúdo, aceita chaves JSON duplicadas e não consulta `claude plugin list --json`.
- Doctor não inspeciona configurações gerenciadas por organização.

Segunda auditoria (OpenCode, NO-GO) e autorrevisão posterior: a instalação automática foi removida em vez de ampliada; A2-01 a A2-07, A2-09 e A3-02 deixam de se aplicar ao instalador, e A2-08/A3-01 foram corrigidos. Melhorias não bloqueantes, para versão posterior:
- Instalador retorna 2 no Claude Code mesmo com o EGM já instalado, salvo `--no-egm`; avaliar ler o estado pelo CLI oficial, sem alterar nada.
- Doctor poderia usar `claude plugin list --json` como fonte do estado efetivo, no lugar dos arquivos internos.

Auditoria final do incremento 25 (GO). Não bloqueantes, para versão posterior:
- README cita dois mínimos do Claude Code (2.1.324 para o commit fixado, 2.1.271 para isolamento) sem distingui-los; manter 2.1.324 como requisito de instalação.
- Doctor só avisa abaixo de 2.1.271; versões 2.1.271 a 2.1.323 não recebem aviso de que os comandos fixados não funcionam.

Auditoria R2 da correção pós TEST-0721-01 (NO-GO; A1–A4/M1–M3 corrigidos). Não bloqueante, para versão posterior:
- Após tool-update, `report --resume` omite FINAL_VERIFICATION_PENDING, embora o gate continue bloqueado.

## v0.7.22 — itens registrados (publicada em 2026-12-29; a coluna Estado diz o que foi implementado e o que segue parcial ou pendente)

| ID | Prioridade | Origem | Melhoria e critério de validação | Estado |
| --- | --- | --- | --- | --- |
| MEL-109 | Alta | TEST-0721-01, F001-T004 (P2) | Prevenir fechamento de tarefas com documentos canônicos sem snapshot de entrega: `close ATENDIDO` deve exigir `--task` e `--delivery-file` quando os critérios mapeiam a uma tarefa `F\d+-T\d+` com task.md canônico, ou exigir justificativa explícita; preservar fechamentos legítimos sem documentação. Critério: sem snapshot, `record-delivery` e `reopen` não podem ficar bloqueados sem caminho de recuperação. | Implementado (I1) em `feature/v0.7.22`: CA com ID completo e task.md/tasks.md localizado exigem snapshot ou `--no-delivery "motivo"`; a entrega tem de ser da tarefa e do documento do journal; `--no-delivery` e `--no-task` aparecem em check e report. O init recusa IDs mistos e, com tarefas documentadas, ID curto sem `--no-task`. Leitura de journals antigos sem mudança; journals abertos seguem as regras novas; exercitado no I6-R8: fechamento com snapshot e registro de entrega nas duas tarefas. |
| MEL-110 | Média | TEST-0721-01, F001-T004 | Limitação conhecida da entrega T004 (projeto de teste, não corrigida): commit local 73938c4 com task.md em "Em andamento" e critérios não marcados; G4 ATENDIDO sem snapshot de entrega, por isso o status administrativo não pôde ser registrado no journal original; `check` no HEAD acusava TARGET_CHANGED pela remoção de web/src/useAccountList.ts, antes da correção de fingerprint desta versão. Revalidar com o verificador corrigido antes de tratar a entrega como completa. | Registrada; decisão do usuário: opção (a), sem reabrir o journal. |

Colisão de ID pendente: o planejamento v0.7.22 aprovado em 2026-12-16 (Ponytail/Untangle, ainda não registrado no ROADMAP) usa MEL-109 para a integração Ponytail. O MEL-109 acima é outro item. Renumerar um dos dois ao registrar aquele planejamento; nada foi alterado nele agora. Resolvida: a integração Ponytail/Untangle foi registrada como MEL-112; MEL-109 é só o snapshot de entrega.

### Encerramento funcional v0.7.21 — 2026-12-19

A baseline `ba48b41` permanece congelada; CI 50409438847 com 3/3 ambientes aprovados. As evidências reportadas de TEST-0721-01/02/03 e a matriz remanescente estão consolidadas em VALIDATION.md. A correção P1 de fingerprint vale para novos journals com inventário presente explícito; não corrige retroativamente a entrega T004 de MEL-110. MEL-109 segue aberto. Não reclassificar achados históricos, C9, R4 ou cenários não exercitados.

| ID | Prioridade | Origem | Melhoria e critério de validação | Estado |
| --- | --- | --- | --- | --- |
| MEL-111 | Alta | Direção v0.7.22 do mantenedor; TEST-0721-02/03 | Revisar o encadeamento das oito fases e suas fontes canônicas, incluindo Concepts Brief, requisitos, arquitetura e roadmap. Exercitar produto com múltiplas features e evolução Brownfield; justificar dispensas separadamente, preservar documentos existentes e status sem roadmap quando aplicável. | A01: CI 3/3 no commit 5bc24a0; CI anterior de A02/A03 com falha de roteamento HLD/LLD, corrigida no A04 (91dc3c8, CI 50559792144, 529/529 nos três ambientes). A05: 09b6ada, CI 50575509331, 544 testes em cada ambiente, 3/3. MEL-112 e A06: 6d6d312 e 45586bc, CI 50582102454, 3/3. A07: bcbd7ba, CI 50603100790, 3/3. A08: delta contratual implementado, validação offline em VALIDATION.md, CI cumulativo 51868564713 em `d5f7703`, 670 testes, 3/3. Oito etapas definidas; validação com agentes reais parcial: arquitetura, roadmap, spec e tarefas no I6 e no I6-R2, e duas tarefas até o G4 no I6-R8. Produto com várias funcionalidades e evolução Brownfield pelas oito etapas não exercitados. |
| MEL-112 | Alta | Decisão do mantenedor em 2026-12-20 | Na instalação completa, Ponytail obrigatório na implementação (skill oficial por SHA fixado, sem hooks) e Untangle obrigatório em refatoração estrutural Brownfield autorizada (manual-only); diagnóstico G0 nativo quando necessário, core-only preservado. | Publicado em 6d6d312; CI cumulativo 50582102454, 3/3 no 45586bc. Validação em agentes parcial, no I6; benefício não medido. I3 em `feature/v0.7.22`: `init --integrations complete` recusa a primeira escrita de implementação sem o evento `ponytail` (declaração, não prova) e só aceita mudança administrativa em `docs/**/*.md`, conferida pelos caminhos observados. I6: Haiku omitiu a skill em 4 de 7 implementações. O "sem hooks" foi revisto: hook próprio e opcional por projeto (MEL-124); a skill oficial segue sem hooks. |
| MEL-113 | Média | TEST-0721-02, desvio D1 | Avaliar conferência entre snapshot de entrega e conteúdo/caminhos realmente staged/commitados, incluindo omissões administrativas; preferir reutilizar controles existentes, sem tornar preflight experimental obrigatório sem validação. | A08 inclui conferência procedural de caminhos/conteúdo e pós-commit; automatização adicional segue proposta, sem alterar checker ou tornar preflight obrigatório. |
| MEL-114 | Alta | Direção v0.7.22 do mantenedor; referência devfullcycle/imersao-ia1; MEL-102/111 | Estrutura `apps/` em Greenfield e AGENTS.md hierárquico por aplicação, genérico por stack e agente; Brownfield preservado sem migração forçada. Contrato em `sdd-setup/references/apps.md`; validação estrutural em `sdd-doctor/scripts/check-apps.py`; ponteiros nas skills spec, tasks e plan-task (hld, lld e implement inalterados por testes de arquitetura/tamanho). Validar carregamento real em Claude Code, OpenCode e Codex (Codex só validação). Critério: `tests/test_apps_0722.py` e suíte atual sem regressão. | Mergeado em feature/v0.7.22 (PR #7); Claude Code real exigiu `CLAUDE.md` com `@AGENTS.md` por app (contrato e doctor corrigidos, `20ff6fd`); `sdd-setup/SKILL.md` declara o ponteiro obrigatório no Claude Code; CI 51868564713 em `d5f7703` OK (Ubuntu 3.10/3.13, macOS 3.13) e `test_apps_0722` OK em Docker 3.11/3.12; OpenCode e Codex não validados |
| MEL-115 | Média | Direção v0.7.22 do mantenedor; referência devfullcycle/imersao-ia1 (adk-docs); MEL-114 | MCPDoc opcional e experimental: fontes `llms.txt` oficiais por aplicação em `docs/agents/mcpdoc.json`, servidor Docker com `mcpdoc==0.0.10` fixado, `mcpdoc.py check/render` sem escrita, política de um provedor por pergunta com Context7. Critério: `tests/test_mcpdoc_0722.py`, suíte sem regressão, smoke stdio real e validação em sessão de Claude Code e OpenCode. Upstream arquivado. | Mergeado em feature/v0.7.22 (PR #8); smoke stdio OK; Claude Code real OK; OpenCode conectado, consulta pelo modelo não executada; I6-R1: probe com identificação própria, fonte real conferida. Continua experimental. I2 da v0.7.23: opcional, só a pedido; imagem e pacotes fixados; privilégios reduzidos; aviso de entrada antiga. |
| MEL-116 | Média | Direção v0.7.22 do mantenedor; diagnóstico MCPDoc pós-MEL-114; MEL-115 | Detecção de stack para o MCPDoc: `mcpdoc.py detect PROJETO` lista, por aplicação, dependências diretas de `composer.json`, `package.json` e `pyproject.toml` com versão declarada e resolvida (`composer.lock`, `package-lock.json`, `uv.lock`, `poetry.lock`); offline, sem escrita, sem leitura fora da raiz; passo 1 do setup MCPDoc. Sem catálogo de URLs nem dependência externa. Critério: `tests/test_mcpdoc_0722.py` e suíte sem regressão. | Implementado em feature/v0.7.22 (`d5f7703`); suíte 670/670 aprovada; CI 51868564713 OK (Python 3.10 com os 4 testes TOML pulados, sem `tomllib`; 3.13) e `test_mcpdoc_0722` OK em Docker 3.11/3.12, com loops de links reais; em sessão real, `detect` exercitado em um projeto Python, só no Claude Code (I6). |
| MEL-117 | Média | E4 (HLD/LLD/ADR) | Aprovação de arquitetura registrada no próprio documento (seção `Aprovação`: hash revisado, quem aprovou, data, resposta, achados e limites), sem novo gate ou arquivo. | Implementado (I5) em `feature/v0.7.22`; I6 executado, sem conferência específica deste item em sessão real. |
| MEL-118 | Alta | E4 T001/T002 | Plano de esqueleto derivado dos comandos: entradas do build, configurações, ignores, arquivos de teste e matriz formatação/lint/tipos/testes/build por aplicação ou N/A justificado, sem citar stack. | Implementado (I4) em `feature/v0.7.22`; I6 executado, sem conferência específica deste item em sessão real. |
| MEL-119 | Alta | E4 T001 rodada 5 e T002 rodada 1 | `review-start` recusa status não canônico, seção ausente ou CA sem evidência citada pelo ID quando a tarefa tem documento, antes de gastar revisores. Não avalia o mérito da evidência. | Implementado (I3) em `feature/v0.7.22`; exercitado em sessões reais no I6-R4 e no I6-R6: recusou revisão sem evidência registrada. I6-R5: `review-start` recusa número de comando na evidência e tipo de CA divergente. Após o I6-R8: a recusa por status ou tarefa repetida diz como sair (A8). |
| MEL-120 | Alta | E4 T002 | Credenciais descartáveis, `.env` ignorado antes de existir, nenhum segredo em argv e conferência do log antes de entregá-lo a revisor. Orientação, não varredura automática. | Implementado (I4) em `feature/v0.7.22`. I6-R2: um agente leu o `.env` inteiro. I6-R3: `install.sh --protect-env`, opcional, só Claude Code. I6-R4: 3 de 3 sessões válidas sem vazamento. |
| MEL-121 | Alta | sdd-test-0722-01 | Um comando por vez no journal: trava exclusiva da biblioteca padrão; o segundo escritor recebe exit 2 sem gravar nada. | Implementado (I1) em `feature/v0.7.22`; I6 executado, sem conferência específica deste item em sessão real. |
| MEL-122 | Alta | I6, D2 | `init` confere modo e perfil com o `AGENTS.md`; no Strict, dispensa exige decisão humana registrada antes de handoff e close. | Implementado (I6-R1); I6-R3: journal anterior sem perfil e integrações exige `regularize` antes de `close ATENDIDO`. I6-R3.10: trocar de journal não reduz mais o perfil da mesma tarefa ou demanda sem decisão registrada; demanda com outro texto, ou tarefa reaberta como demanda, só é ligada com `--replaces`; journal sem permissão de leitura ou de outro diretório de trabalho não é ligado (limites completos no VALIDATION). Autoria da resposta não é comprovável. |
| MEL-123 | Média | I6, D3 | `active` localiza o journal aberto do projeto e a próxima ação, e recusa ambiguidade; `abandon` encerra journal travado sem aprovar. Continuidade: o journal novo da mesma tarefa mostra o que o anterior deixou, e teste excluído, ignorado ou alterado sem novo Red aparece para os revisores, também entre journals. | Implementado (I6-R1; continuidade e integridade do TDD no I6-R3); validação com agentes reais parcial (I6-R4, I6-R6 e I6-R8). I6-R5: CA `new` pendente não vira `regression` no recomeço. Restos: journal aprovado gravado por versão de desenvolvimento anterior ao I6-R5 pode esconder CA que omitiu; o aviso "Red já comprovado" aparece mesmo com código posterior registrado em journal `regression`; `active` trata `--no-task` como trabalho identificado. |
| MEL-124 | Alta | I6, D1 e D2 | Guard opcional por projeto no Claude Code e no OpenCode: sem código sem journal e Ponytail, sem conclusão sem close. | Implementado (I6-R1); shell e Codex não cobertos. I6-R7: deixa de ser opcional na primeira instalação (MEL-130). |
| MEL-125 | Alta | I6, D6 | Arquivo do inventário que passa a ser ignorado, inalterado, sai com registro próprio (`ignored`); alterado, removido ou rastreado continua recusado. | Implementado (I6-R1). |
| MEL-126 | Média | I6, D1 | Preflight curto no início da `sdd-implement`, em todos os perfis; workflow diz que Light não dispensa a skill. | Implementado (I6-R1). |
| MEL-127 | Baixa | I6-R1 | Melhorias do journal: `--ca` repetido guarda só o último valor; `init` e `active` podem citar journal abandonado da mesma tarefa; variações de redação da política não reconhecidas; mudança registrada antes da primeira revisão ou desfeita muda a próxima ação sugerida; `change` antes de `test-write` impede o Red tipado da correção. Atritos do I6-R2: `manual` recusado em CA automatizado, `prepare` recusado depois da primeira prova, plano e LLD divergentes, `evidencias.md` grande demais. | Parcial (I6-R3): os quatro atritos do I6-R2 e a citação, no `init`, do journal abandonado da mesma tarefa. Os demais itens seguem pendentes. I6-R5: recusas dizem a causa e o próximo passo. Restos da revisão do I6-R5: `review-start` recusa `regression` em tarefa já aprovada e reaberta se `task.md` ainda diz `novo` (saída: atualizar a palavra); número de comando é detectado só em parte e pode acusar "comandos 3 testes"; tipo com inicial maiúscula só é lido em Novo/New. Após o I6-R8: código existente nunca é desfeito para obter Red, um `change` por fatia, sintaxe do esqueleto na tabela, depois da revisão, suíte só no verify, e sugestão opcional sem nova rodada. Pendente: `--independent` sugerido para o mesmo trabalho (R8-A4). Reteste: código existente preservado em três sessões; em uma (`des-2`), o agente alterou o teste sem carregar `tdd` nem registrar `test-write`, e o verificador só acusaria isso no registro seguinte. |
| MEL-128 | Baixa | I6-R1 | Limites do guard: conclusão escrita de forma incomum, patch enviado por heredoc e projeto fora do worktree. | Registrado, não implementado. |
| MEL-129 | Média | I6-R1, revisão do R1.5 | Retomada: `active` sem ID de tarefa devolve o único journal aberto, mesmo de outra demanda; entre handoff e close, repetir `ponytail`/`tdd` é recusado e pede `reopen`. `sdd-implement/SKILL.md` tem 51 bytes de folga: corrigir exige cortar outro trecho. Teste do preflight confere parte das opções por lista fixa. | Escolha da demanda implementada (I6-R3): `init --demand`, `active --use` e guard; no I6-R4, 3 de 3 sessões mantiveram intacto o journal da outra demanda. I6-R5: outros trabalhos abertos não param mudança só documental; esta parte segue sem conferência específica em sessão real. |
| MEL-130 | Alta | I6-R6, cenário 6 | Guard ligado por padrão na primeira instalação por projeto, exceto Light fixado ou `--without-guard`; estado no doctor, setup e `init`; Strict sem guard ativo exige resposta citada (dispensa `no-guard`). | Implementado (I6-R7); exercitado no I6-R8 só na tentativa induzida, em que o guard bloqueou. Limites: shell, Codex e instalação global sem guard; o estado vem da configuração, não da sessão. |
| MEL-131 | Alta | I6-R6, cenário 6 | A descrição da demanda deixa de ser a identidade: o trabalho é a tarefa ou a corrente de `--replaces`; abandonado com pendências e relação duvidosa exige `--replaces` ou `--independent` com resposta citada; `active` o mostra. | Implementado (I6-R7); validação parcial no I6-R8: um agente sugeriu `--independent` para o mesmo trabalho (R8-A4). Limites: journal ainda aberto de outra descrição gera só aviso; a pergunta se repete a cada trabalho novo enquanto houver pendência. |

### Pendências da auditoria independente

| Achado | Severidade | MEL | Pendência |
| --- | --- | --- | --- |
| A8 | Média | MEL-119 | Corrigido na mensagem, sem afrouxar a regra. Brownfield: status legado ou a mesma tarefa em pasta de histórico bloqueiam `review-start`; agora a recusa diz como sair. Arquivo alheio em outra codificação já não bloqueia. |
| A10 | Baixa | MEL-112 | Instrução ambígua para quem escreveu antes de invocar o Ponytail. |
| A13 | Baixa | MEL-015, MEL-120 | Corrigido no I4 da v0.7.23. `docker compose -p` não isola volume com nome fixo ou externo, `container_name` nem portas; Compose ainda lê o `.env`. |
| A14 | Baixa | MEL-119 | Corrigido no I4 da v0.7.23. Intervalo "CA01 a CA03" é recusado; "CA01: pendente" é aceito. |
| A15 | Baixa | MEL-115, publicação | README e UPDATE completados com estado e limites; linha do MEL-115 atualizada. Os marcadores de versão ficam para a publicação. |
| A16 | Baixa | MEL-117 | Corrigido no I4 da v0.7.23. Cálculo do "hash da versão revisada" não definido. |

Os IDs MEL-109/110 existentes permanecem inalterados. O novo ciclo prioriza o fluxo do produto, não novas integrações ou expansão indiscriminada do journal. Outras sugestões de qualidade e documentação permanecem proporcionais e não bloqueantes até avaliação.

## v0.7.23 — diagnóstico do I1 (2026-12-30)

Os oito incrementos estão no ROADMAP.md. Nenhum ID novo: as pendências abaixo pertencem a itens já registrados. Fontes, fora do repositório: transcrições e razão de custos do I6 ao reteste, e a rodada de integrações de 2026-12-30 (US$ 1,34 equivalentes, 8 sessões distintas).

### Integrações: o que os dados mostram

- **MCPDoc:** 2 perguntas respondidas por ele, ambas corretas: Pydantic 2.11 no I6 (`c6-4`) e a q1 na rodada de 2026-12-30. O I1 contou só a segunda. Em cinco sessões o servidor constava como `failed` na abertura, e as causas estão no executor de testes, não no produto:
  - `c6-3` (2026-12-26), causa provada: o filtro do Docker estava ativo e recusou o volume `sdd-mcpdoc-uv-cache`, que já existia. A recusa está no log.
  - q1 a q4 (2026-12-30), causa muito provável: filtro inativo. O log não tem recusa nesse horário, e com o Docker inacessível o comando sai na hora com código 125. Não há registro direto do filtro parado. O Context7 respondeu as quatro; só 2 respostas citaram a falha.
- **Context7:** 4 respostas corretas em 4, todas como alternativa. Ressalvas: em 2 perguntas de Vue a primeira busca trouxe o Vue 2; na q1 a fonte foi o código, não a página oficial; na q4 a sintaxe de `PRIMARY KEY` ficou sem confirmação.
- **Mesmas perguntas nos dois provedores, uma sessão de cada (Haiku):** respostas corretas nos seis casos. Contexto acrescentado, MCPDoc contra Context7: q1, 18,7 mil contra 7,7 mil; q2, 9,3 mil contra 4,7 mil; q3, 29,5 mil contra 6,7 mil. Custo por pergunta entre US$ 0,006 e 0,013. A q2 e a q3 com MCPDoc são do I2, com a entrada nova; três pares não provam economia.
- **Fonte do Vue fora do ar (q5, I2):** o agente declarou a falha, tentou o Context7 uma vez, descartou o resultado do Vue 2 e respondeu certo pela página oficial. US$ 0,018. As três sessões do I2 somaram US$ 0,040.
- **Decisão do mantenedor (I2):** MCPDoc opcional, só a pedido, e experimental; configurações existentes são preservadas.
- **EGM 0.2.0, validação parcial:** revisão da spec nas etapas 5 a 8, com revisores isolados, em duas rodadas (I6 e 2026-12-30), uma execução e um modelo (Sonnet) em cada. Nas duas a spec ficou intacta. Na segunda, os 6 defeitos plantados aparecem no relatório.
  - Carregamento: no I6, plugin instalado pelo caminho oficial em configuração isolada; na segunda rodada, só por `--plugin-dir`.
  - Descoberta: chegou ao Concepts Brief, ainda rascunho; a revisão dele não foi feita.
  - Correção ao I1: a correção até o G2 já tinha sido feita no I6 (`c5-t1` e `c5-t2`), com três revisores e não com a revisão completa.
  - Sem execução até o I1: etapa 9; correção até o G2 a partir da revisão completa; OpenCode. As duas primeiras foram feitas no I3 (VALIDATION.md).
  - `EGM_VALIDATED_VERSION` passou a 0.2.0 no I3, só para o Claude Code.

### Classificação das pendências

Defeito comprovado: contradiz o texto ou o comportamento esperado, com reprodução ou leitura direta. Limitação conhecida: funciona como projetado, com restrição. Validação faltante: ainda sem evidência para concluir.

| Classe | Pendência | Evidência | Item | Incremento |
| --- | --- | --- | --- | --- |
| Defeito comprovado | O setup afirma, sem ressalva, que `docker compose -p` separa volumes; não separa volume de nome fixo ou externo, `container_name` nem portas (A13) | Confirmado no I6; texto atual conferido | MEL-015, MEL-120 | I4 |
| Defeito comprovado | "CA01 a CA03" é recusado, por faltar o CA02, e "CA01: pendente" é aceito como evidência (A14) | Regra do verificador executada com os dois textos | MEL-119 | I4 |
| Defeito comprovado | A aprovação de arquitetura pede o "hash da versão revisada" sem dizer como calculá-lo (A16) | Texto atual conferido | MEL-117 | I4 |
| Defeito comprovado | O README citava só a 0.1.1 como última revisão completa do EGM em sessão, no mesmo escopo (etapas 5 a 8) já exercitado com a 0.2.0. Corrigido no I3 | README e transcrições | MEL-032 | I3 |
| Defeito comprovado | O setup não dizia que o agente vê só `name` e URL das fontes; versão e endereço postos em `description` se perdiam. Corrigido no I2 | Código do mcpdoc 0.0.10 e lista devolvida pelo servidor real | MEL-115 | I2 |
| Defeito comprovado | O setup dizia que o servidor do `.mcp.json` sempre pede aprovação; `claude -p` o carrega sem perguntar. Corrigido no I2 | Documentação do Claude Code e três sessões `claude -p`, com o servidor carregado do projeto sem pergunta | MEL-115 | I2 |
| Limitação conhecida | A política não pedia que a falha do provedor de documentação fosse declarada; 2 de 4 respostas a omitiram. Texto ajustado no I2; na q5 o agente declarou a falha | Transcrições q1 a q5 | MEL-115 | I2 |
| Limitação conhecida | mcpdoc arquivado pelo autor; imagem e pacotes fixados no I2 (digest e data-limite, sem hash por pacote) não recebem correções sozinhos; contêiner como root, com privilégios reduzidos no I2; busca só nos domínios da lista, sem seguir redirecionamento | Teste direto do servidor | MEL-115 | I2 |
| Limitação conhecida | O mcpdoc apaga trechos com tags dos blocos de código; exemplos de componentes Vue chegam vazios | Página do `v-model` na q3 comparada com o original | MEL-115 | Sem correção prevista |
| Limitação conhecida | Páginas longas do Laravel chegam como sumário e pedem uma segunda busca | Teste direto do servidor | MEL-115 | I2 |
| Limitação conhecida | As skills do EGM só abrem por comando da pessoa; o adaptador do OpenCode é experimental | Contrato da versão instalada | MEL-032 | I3 |
| Limitação conhecida | No EGM, o padrão de spec trata falta de alternativas como bloqueador; a etapa 8 aceita 2 ou 3 linhas. No I3, o template da spec passou a pedir a alternativa rejeitada no Strict | Relatório da segunda rodada | MEL-032 | I3 |
| Limitação conhecida | O guard não cobre shell; origem do parecer e autoria humana não são comprováveis | I6 a I6-R8 | MEL-054, MEL-124 | Sem correção prevista |
| Validação faltante | Aprovação do servidor na sessão interativa do Claude Code | Não exercitada: no projeto de teste os servidores constam como recusados. Segue pendente após o I7 | MEL-115 | Depende de sessão com a pessoa |
| Validação faltante | EGM 0.2.0: etapa 9, correção até o G2 e critério de versão validada. Feito no I3, com `EGM_VALIDATED_VERSION` em 0.2.0 só para o Claude Code. Restam OpenCode, outros modelos e aprovação humana real | VALIDATION.md, seção I3 | MEL-032 | I3 |
| Validação faltante | OpenCode com modelo, sessão real depois de atualizar, WSL | Não executada, nem no I7 nem no I8 | MEL-023, MEL-039 | Sem data; o OpenCode depende de login |
| Validação faltante | Demais restos do MEL-127 e do MEL-129; aviso que `report --resume` omite após `tool-update` | Só registro anterior; reproduzir antes de corrigir | MEL-127, MEL-129 | I4 |

Fora da lista: o problema original do MEL-129. No reteste em projeto temporário, com um journal de outra demanda, `active` mostrou o trabalho, pediu confirmação e saiu com 3.

### Onde o contexto é gasto

Termos: **contexto** é tudo o que o modelo recebe em uma chamada. **Entrada nova** é a parte sem cache; **gravação** e **leitura de cache** são o resto da entrada, somado em todas as chamadas. **Saída** é o que o modelo escreve. Leitura de cache alta não é texto novo: é o mesmo contexto relido a cada chamada.

Valores em milhares de tokens, salvo a entrada nova. O contexto é o do agente principal; as somas incluem os revisores.

| Sessões | Modelo e perfil | Contexto inicial → máximo | Entrada nova (tokens) | Gravação de cache | Leitura de cache | Saída |
| --- | --- | --- | --- | --- | --- | --- |
| `rt-cod-1-1` | Haiku, parou e perguntou | 27,9 → 88,5 | 32 | 77 | 1.108 | 10 |
| `rt-des-2-1` | Haiku, parou e perguntou | 27,8 → 76,8 | 32 | 66 | 950 | 10 |
| `rt-cod-2-1` a `-3` | Haiku, Standard, até o G4 | 27,9 → 160,0 | 134 | 223 | 6.649 | 55 |
| `r8-c1-t001-1` a `-3` | Sonnet, Strict, até o G4 | 27,6 → 209,5 | 146 | 364 | 7.747 | 71 |
| `r8-c1-t002-1` a `-3` | Sonnet, Strict, até o G4 | 27,6 → 261,5 | 194 | 495 | 11.873 | 106 |
| `e1-q1` (Context7) | Haiku, consulta | 32,1 → 39,9 | 8 | 40 | 102 | 2 |
| `e1b-mcpdoc-q1` (MCPDoc) | Haiku, consulta | 32,2 → 50,8 | 16 | 31 | 292 | 2 |
| `egm-g2-full` | Sonnet, revisão EGM | 35,6 → 81,4 | 52 | 115 | 679 | 36 |

Quanto o contexto cresceu após cada leitura, nas cinco tarefas de implementação da tabela. São diferenças entre chamadas e podem incluir outra saída da mesma chamada.

| Leitura | Crescimento observado (mil tokens) | Sessões |
| --- | --- | --- |
| `sdd-workflow/SKILL.md` | 16 a 18 | as cinco |
| `sdd-implement/SKILL.md` | 6 a 9 | as cinco |
| `evidencias.md` | 13 a 14 | as cinco |
| `revisao.md` | 9 a 12 | `cod-2`, T001, T002 |
| `verificacao.md` | 4 a 5 | `cod-2`, T001 |

- Nessas sessões, as três primeiras leituras somaram de 35 a 39 mil tokens de contexto antes da implementação; com as duas últimas, 49 mil na T001 e 52 mil na `cod-2`. **Não é custo universal:** são cinco tarefas em modo completo, no Claude Code. Core-only, OpenCode, consultas e outros projetos não estão nessa conta, e o valor em dinheiro depende do cache e do modelo.
- No passo principal da T002 (`r8-c1-t002-2`), os quatro revisores responderam por 61% da gravação de cache, 11% da leitura de cache e 24% da saída.
- Tamanho do material: `check-execution.py` tem 238 KB em um arquivo; `evidencias.md` e `evidencias-casos.md` somam 81 KB. Docker aparece em 6 dos 11 `SKILL.md`, autorização em 10 e "não simular" em 6: cabe ao I4 separar repetição de regra necessária.

### Benchmark proposto

Mesmos pedidos, projetos-base e modelos das rodadas anteriores. A baseline não precisa de sessão nova.

| ID | Tarefa real | Baseline existente | Comparável com a v0.7.22? |
| --- | --- | --- | --- |
| B1 | Mudança pequena em código existente até o G4 (`cod-2`, Haiku) | US$ 0,41; 200 s; 69 turnos | Sim: entre `57a155a` e a tag só mudam marcadores de versão nas skills |
| B2 | Parada correta em trabalho pela metade (`cod-1` e `des-2`, Haiku) | US$ 0,03 cada; código preservado em 2 de 2 | Sim, pelo mesmo motivo |
| B3 | Feature Strict com banco (T002, Sonnet) | US$ 3,86; 996 s; 207 turnos; 2 rodadas de revisão | Com ressalva: `61e2168` é anterior ao último ajuste de texto e verificador |
| B4 | Perguntas q1 a q5 de documentação (Haiku) | US$ 0,006 a 0,018 cada | Context7 q1 a q4; MCPDoc q1 a q3; q5 com a fonte fora do ar |
| B5 | Revisão EGM da spec com defeitos plantados (Sonnet) | US$ 0,82; 193 s; 6 de 6 defeitos | Sim, etapas 5 a 8; etapa 9 sem baseline |
| B6 | Tamanho em bytes das leituras obrigatórias, sem modelo | Arquivos da tag `v0.7.22` | Sim |

B1 e B2 não foram executadas no I4; rodaram uma vez, no I6, e o resultado serve para avaliar os dois (seção do I6). Limite: medem I4 e I5 juntos, sem mostrar quanto veio de cada um. O I6 não mudou skills.

Medir: custo, tempo, turnos, contexto inicial e máximo, entrada nova, gravação e leitura de cache, saída, rodadas de revisão e resultado do G4. Qualidade vem antes: um ganho com perda de Red, revisão, G4 ou código preservado conta como reprovação. Uma sessão por caso não sustenta percentual de ganho; B1 e B2 pedem 3 repetições nos dois lados. As respostas humanas das rodadas anteriores foram simuladas.

## v0.7.23 — I4: simplificação (2026-12-30)

Baseline `e08e4d2`. Sem sessão com agente. Detalhe do diagnóstico: 51 journals encerrados com revisão, nos quais 38 de 318 comandos se repetiram com sucesso no mesmo alvo, somando cerca de 2 minutos. O peso estava na leitura, não na repetição.

### Leitura obrigatória de uma tarefa de implementação

| Arquivo | Antes (bytes) | Depois (bytes) |
| --- | --- | --- |
| `sdd-workflow/SKILL.md` | 42.411 | 25.617 |
| `sdd-implement/SKILL.md` | 14.113 | 9.572 |
| `sdd-implement/references/evidencias.md` | 31.911 | 22.007 |
| `sdd-implement/references/revisao.md` | 21.479 | 11.835 |
| `sdd-implement/references/verificacao.md` | 9.923 | 5.895 |
| Total | 119.837 | 74.926 |

`evidencias-casos.md`, lido só no caso indicado, passou de 48.823 para 49.113 bytes: recebeu as condições completas de `reclassify` e `tool-update`.

### Regras repetidas que passaram a ter um dono

| Regra | Dono | Onde ficou só a referência ou um resumo |
| --- | --- | --- |
| Autorização Git | `sdd-workflow`, seção 7 | `sdd-implement` mantém a proibição e a conferência do stage |
| Execução em Docker | `sdd-implement`, Ambiente de execução | `sdd-workflow` mantém a política; `verificacao.md`, a prova |
| Red, fatias e código existente | `evidencias.md`, Red focalizado | `sdd-implement`, `revisao.md` |
| Alteração depois do `review-start` | `revisao.md`, Registrar e corrigir | `sdd-implement`, `verificacao.md` |
| Combinação de classes de entrada | plano em `sdd-workflow`; revisão em `revisao.md` (M-03) | `verificacao.md`; saiu do Light de `evidencias.md` |
| Pré-checagem e contexto dos revisores | `revisao.md` | `sdd-implement`, `evidencias.md` |
| Decisão do G4 e close | `sdd-workflow`, seção 8 | `sdd-implement`, `evidencias.md`, `verificacao.md` |
| Contratos de PRD, spec, tarefas, plano e arquitetura | cada skill dona | `sdd-workflow`, seção 4 |

Conferência: as 1.334 sentenças antigas foram comparadas por vocabulário com o texto novo; as 225 sem correspondente próximo foram lidas uma a uma, e as regras ausentes voltaram. A comparação foi feita depois da reescrita, não antes, e não prova equivalência de sentido.

### Verificador

- `init` liga sempre as oito opções de evidência. As opções antigas são aceitas sem efeito; journals existentes mantêm o modo em que foram abertos. Antes, omitir cinco delas abria um journal que aceitava como Red qualquer comando que falhasse.
- `handoff` sem reconhecimento lista as recusas e mostra o SHA-256. Essa recusa não entra mais em `rejections.jsonl`; o reconhecimento continua obrigatório.
- `--ca` repetido soma os IDs.
- `review-start` aceita "CA01 a CA03" e recusa "CA01: pendente", exceto em CA manual, que pode aguardar a pessoa.

### Testes

- Frases exatas dos cinco arquivos saíram dos testes. `tests/test_core_contract_0723.py` confere os controles críticos no arquivo dono (e que a remoção de cada um é percebida), os comandos de exemplo no analisador real, as referências citadas e o limite de 84.000 bytes.
- De 949 para 940 testes: saíram 23 (21 só procuravam frases; 2 exigiam opções que agora são sempre ligadas) e entraram 14.
- Os controles são reconhecidos por termos: reescrever uma regra pode exigir ajuste do termo, e enfraquecer uma frase sem tirar os termos não é percebido.

### Adiado

- Dividir `check-execution.py`: o agente o executa sem ler; o retrabalho não se paga agora.
- Remover os modos antigos do journal: pode tornar journals de usuários ilegíveis.
- Um só revisor no Light: enfraquece a revisão; exige comparação.
- Restos do MEL-127 e do MEL-129, e o aviso omitido em `report --resume`: faltam reproduções. A10 continua aberto.

## v0.7.23 — I5: setup inteligente (2026-12-30)

MEL-102. Baseline `8e70171`. Sem sessão com agente e sem instalação.

- **Lacuna medida:** em um monorepo de exemplo (PHP, Next.js, Python e Go), o doctor não citava skill, agente, hook nem MCPs do projeto, e o `mcpdoc.py detect` ignora dependências de desenvolvimento. Sem `## Aplicações`, só a raiz era lida.
- **Inventário:** `sdd-doctor/scripts/inventory.py`, somente leitura e offline, reutiliza `check-apps.py` e os leitores de `mcpdoc.py`. Lista só nomes, por aplicação, para Claude Code e OpenCode.
- **Regra:** `sdd-setup/references/recomendacoes.md`, lida só nessa etapa: sinal concreto, essencial ou opcional (até três por aplicação), aprovação item por item e recusa registrada. `sdd-setup/SKILL.md` não cresceu.
- **Claude Automation Recommender 1.0.1:** serviu de referência, sem cópia nem dependência. Ficaram de fora os hooks a cada edição e os revisores e geradores de testes, que conflitam com Docker e journal ou duplicam `tdd` e `code-review`.

Limites:

- Composer, npm e pyproject são interpretados (pyproject exige Python 3.11+); outras linguagens são apontadas para leitura manual. Aplicação não declarada só é procurada até quatro níveis de pasta. `opencode.json` com comentários aparece como inválido.
- O inventário reduz a exposição de segredos, sem garanti-la: mostra só nomes e esconde os que parecem URL, mas uma credencial usada como nome (por exemplo, de um MCP) aparece na saída. Por decisão do mantenedor, sem detecção de segredos: a limitação fica documentada na regra, no doctor e no script.
- Recursos pessoais e da sessão dependem da conferência do agente. Que ele siga a regra só se prova em sessão real; no I7, seguiu em uma sessão, em um projeto.

## v0.7.23 — I6: eficiência de contexto (2026-12-30)

MEL-030 e MEL-103. Comparação da tag `v0.7.22` com o commit `55d4c43`, com Haiku 5.5: 10 sessões novas e 2 reaproveitadas, US$ 1,01 de um teto de US$ 3,00. Tabelas, critérios e limites em VALIDATION.md. **Resultado parcialmente favorável:**

- **Contexto:** menor na amostra. Após as leituras obrigatórias, todas as sessões válidas do `55d4c43` ficaram abaixo de todas as da v0.7.22 (medianas: −18% na parada, −13% na mudança pequena).
- **Meta de contexto:** parcialmente atendida. O plano pedia ao menos 10 mil tokens a menos em todas as sessões; uma das seis ficou 8,6 mil abaixo da mediana da v0.7.22.
- **Custo e tempo:** inconclusivos. As faixas se cruzam, e na amostra o custo variou mais com o número de rodadas de revisão do que com a versão.
- **Qualidade:** preservada nos cenários avaliados: 6 de 6 sessões aprovadas no `55d4c43` e 5 de 6 na v0.7.22. A amostra não permite afirmar superioridade geral.
- **Governança:** registros do journal e rodadas de revisão praticamente iguais. A redução veio de textos menores, não de menos controle.

Decisões do mantenedor:

- **Encerrar o I6 sem mudar skills.** Nenhum achado mostrou necessidade de correção.
- **Não integrar o Headroom nesta versão (MEL-104).** Avaliado só pela documentação (0.46.0), sem instalar. Nas duas sessões da v0.7.22 examinadas, a saída comum de comandos, que ele comprimiria, foi cerca de 22% do texto recebido na mudança pequena e 4% na parada; quase todo o resto é instrução, verificador e parecer, que devem ficar íntegros. Contra: vê o tráfego do modelo, grava originais sem criptografia e envia telemetria por padrão, exige Python 3.11+ e acrescenta um proxy para manter. Reavaliar só com evidência de que a saída de comandos domina o contexto.

Observação sem ação: o revisor Spec ora exigiu prova de que o teste falha no código antigo, ora aprovou sem ela, nas duas versões.

## v0.7.23 — I7: aplicações reais (2026-12-30)

MEL-039. Uma aplicação Brownfield e uma Greenfield, com Sonnet 5.6: US$ 14,91 de um teto de US$ 22, mais US$ 2,60 de US$ 5,00 na rodada complementar do Standard. **Aprovado com ressalvas**, sem defeito crítico. Tabelas, critérios e limites em VALIDATION.md.

- **Entrega:** as cinco tarefas passaram na conferência independente em clone limpo; quatro fecharam o G4 e uma (Light) fechou como manual.
- **Strict:** as perguntas, o EGM e a revisão acharam problemas reais antes da entrega. Sem controle, o benefício não foi medido.
- **Light:** caro para tarefa pequena. Passou da meta de US$ 0,80 nas duas tarefas e custou 4,3 vezes o controle, em um único par.
- **Standard:** exercitado em uma tarefa, com o perfil fixado no pedido. Funcional, com uma rodada de revisão e G4, mas 3,9 vezes o custo do controle, acima da meta de três.

### Atritos registrados

Nenhum será corrigido na v0.7.23, que segue com o desenvolvimento funcional congelado. Cada um foi visto uma vez, salvo indicação: reproduzir antes de mudar regra ou texto.

| ID | Severidade | Origem | Atrito e evidência | Item |
| --- | --- | --- | --- | --- |
| I7-A1 | Média | Método | Light desproporcional em mudança pequena, nas duas tarefas: US$ 1,22 e 1,34; no B1, 86% do texto lido veio do método e houve duas rodadas de revisão para quatro mensagens | MEL-030 |
| I7-A2 | Média | Método e modelo | Contrato consumido por outro sistema leva a feature inteira a Strict; um cadastro simples foi dividido em três tarefas, juntadas a pedido da pessoa | MEL-030, MEL-008 |
| I7-A3 | Média | Modelo | B2 trouxe regra de domínio e mudou API e tela, mas foi classificado como Light. A fronteira entre Light e Standard não ficou clara | MEL-039 |
| I7-A4 | Média | Método e modelo | Texto esperado do Red declarado errado e correção aplicada antes da conferência: uma pausa humana e retrabalho no G1 | MEL-043 |
| I7-A5 | Média | Modelo | `.gitignore` classificado como mudança de ambiente no B1 passou a exigir cópia limpa, sem efeito na aplicação | MEL-030 |
| I7-A6 | Média | Modelo | No B2, `sdd-implement` foi lida como arquivo, sem invocação da skill; o journal e o G4 foram cumpridos | MEL-093 |
| I7-A7 | Baixa | Método | O guard bloqueou o `.gitignore` que o próprio setup propôs; ficou para a primeira tarefa | MEL-130 |
| I7-A8 | Baixa | Método e modelo | Conferência de tela sem navegador disponível: três instalações do Chromium no B2, cerca de 507 s. No Standard, o agente não instalou nada e pediu a conferência à pessoa, o que custou uma sessão a mais | MEL-030 |
| I7-A9 | Baixa | Método e modelo | Tela do Greenfield entregue sem estilo visual, sem pergunta nem aviso sobre aparência | MEL-111 |
| I7-A10 | Baixa | Modelo | Nenhuma consulta à documentação na implementação do G2, embora o plano a pedisse para APIs novas | MEL-115 |
| I7-A11 | Média | Método | Standard acima da meta em tarefa pequena: 3,9 vezes o custo e 4 vezes o tempo do controle, com código quase igual; 58% do texto lido veio do método | MEL-030 |
| I7-A12 | Baixa | Método e modelo | Suíte com falhas anteriores à tarefa: o verificador recusou a execução que as incluía, e a suíte completa ficou fora do journal. Na tarefa em Standard, foram cinco recusas do verificador ao todo | MEL-030 |

### Pendências

- **Standard:** falta ver o agente escolher o perfil sem indicação (ver I7-A3).
- **OpenCode:** sessão com modelo, depende de login no ambiente isolado (MEL-023, MEL-039).
- **MCPDoc:** aprovação do servidor em sessão interativa e consulta no OpenCode (MEL-115).
- **Aprovação humana real** e outros modelos: não exercitados.

## v0.7.23 — I8: preparação e publicação (2026-12-30)

MEL-023 e MEL-024. Baseline `834df4b`. Nenhum atrito do I7 foi corrigido. Publicada em 2026-12-30; os atritos I7-A1 a I7-A12 e I8-A1 seguem abertos, sem versão definida. Resultados em VALIDATION.md.

| ID | Severidade | Origem | Atrito e evidência | Item |
| --- | --- | --- | --- | --- |
| I8-A1 | Baixa | Método | Atualizar por projeto com journal aberto: a revisão exige declarar cada arquivo trocado pelo atualizador, inclusive os backups. Tem saída, mas é trabalhosa. A regra já existia na v0.7.22; o ensaio anterior parava antes da revisão e não a viu. Orientação no UPDATE.md | MEL-023, MEL-127 |

- **MCPDoc:** a imagem fixada ainda é a atual da mesma tag, e o OSV não lista vulnerabilidade nos 41 pacotes resolvidos em 2026-12-30, o que não é garantia de segurança. Versões mantidas.
