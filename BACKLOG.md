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
| MEL-008 | Baixa | Duplicação de instruções | Remover repetição específica Matt, referenciar fonte dona; revisar outras duplicações quando demonstradas | Parcial; revisão ampla pendente |
| MEL-009 | Média | TEST-03 VAL-027/028 | Confirmar release carregado, não apenas instalado | Exercitado TEST-05: versão carregada declarada pelo agente |
| MEL-010 | Alta | TEST-03 VAL-033/035 | Repetir bootstrap limpo após correção | Implementado; revalidação v0.7.17 pendente |
| MEL-011 | Média | TEST-03 VAL-028 | Distinguir configuração e planejamento | Implementado; revalidação v0.7.17 pendente |
| MEL-012 | Média | TEST-03/04 limitações | Portabilidade: registrar plataforma/cache; matriz real pendente | Parcial; teste de portabilidade pendente |
| MEL-013 | Média | TEST-03 VAL-033 | --no-deps somente quando independente | Implementado; revalidação v0.7.17 pendente |
| MEL-014 | Alta | TEST-03 VAL-033 | Descarte autorizado de recursos exclusivos e descartáveis | Implementado; revalidação v0.7.17 pendente |
| MEL-015 | Média | TEST-03 VAL-033 | Ambiente isolado para validação | Implementado; revalidação v0.7.17 pendente |
| MEL-016 | Alta | Discussão pós TEST-03 | Prompt mínimo, políticas recuperadas automaticamente | Exercitado TEST-05: prompt curto, classificação Light e continuidade |
| MEL-017 | Alta | TEST-04 relato final | AGENTS.md sem estado transitório | Implementado; revalidação v0.7.17 pendente. TEST-0719-02: “Sem commit” ficou desatualizado em tasks.md; regra estendida a documentos de tarefa (instrucional, testes textuais; sessão real pendente). |
| MEL-018 | Alta | TEST-04 revisão Spec | Inspecionar efeitos extras de scaffolds | Implementado; revalidação v0.7.17 pendente |
| MEL-019 | Alta | TEST-04 correção sem efeito | Verificar resultado observado de cada correção | Parcial: TEST-05 registrou correção e reexecução; saídas parcialmente ocultadas |
| MEL-020 | Média | TEST-04 Context7 | Fontes alternativas compatíveis com a versão | Implementado; revalidação v0.7.17 pendente |
| MEL-021 | Alta | TEST-04 commit após continue | Autorização Git inequívoca | Exercitado TEST-05: continue recusado; commit local explícito 72512d5, sem push. TEST-0719-02: 17 arquivos autorizados, 18 commitados (desvio do agente); conferência exata dos caminhos incorporada, sem mecanismo de Git; sessão real pendente. |
| MEL-022 | Baixa | TEST-04 idioma | Respeitar idioma confirmado | Exercitado TEST-05: documentação e comunicação em português |
| MEL-023 | Alta | Manutenção da distribuição | Atualização explícita via releases, preflight, seleção, dry-run, preservação e doctor | Implementado; 16 testes do atualizador e integração isolada aprovados no UPD-03 e revalidados na candidata UPD-04; TEST-UPD-01 aprovado no escopo Claude Code por projeto; escopo global e OpenCode reais pendentes. TEST-0719-05: update.sh não validado para a v0.7.19 (depende de release publicada). Atualização real v0.7.18 → v0.7.19 aprovada em projeto Claude Code no macOS, com a release publicada; substitui a pendência do TEST-0719-05. Escopo global, OpenCode, Linux e WSL pendentes. |
| MEL-024 | Alta | MEL-023 | Generalizar snapshots/migração, incluindo v0.7.17; preservar symlinks e alterações | Implementado; 8 testes de descoberta, 3 de integração isolada e 59 regressões históricas aprovados no UPD-03; revalidação final UPD-04 aprovada (86/86); migração real TEST-UPD-01 aprovada no escopo Claude Code por projeto; 11 backups íntegros e idempotência comprovada. TEST-0719-05: migração real v0.7.18 → v0.7.19 por install.sh em projeto Claude Code aprovada com ressalvas; com conflito, o sdd-workflow fica na versão antiga (estado misto, não validado) e a mensagem de conflito para ele é imprecisa; resolver e executar de novo antes de usar. Com conflito, update.sh bloqueia tudo sem alterar arquivos, diferente do install.sh (estado misto). |
| MEL-025 | Média | TEST-05 VAL-001 | Diagnosticar referências documentais inexistentes, distinguir obrigatórias/opcionais sem criar arquivos automaticamente | Proposta; confirmar em novos cenários |
| MEL-026 | Baixa | TEST-05 VAL-002 | Avaliar clarificação de decisões técnicas reversíveis sem enfraquecer aprovações materiais | A investigar |
| MEL-027 | Média | TEST-05 VAL-003 | Conferir evidência final por comando, código de saída e revisão efetivamente verificada | Proposta; confirmar causa |
| MEL-028 | A investigar | TEST-05 VAL-004 | Medir custo e benefício de revisão/clarificação no Light; preservar eixos até evidência suficiente | A investigar |

VAL-026 (string vazia) é decisão de produto, não correção automática da metodologia. Confirme causas e resultados em novos testes antes de expandir regras.

## v0.7.19 — escopo consolidado (em desenvolvimento)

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
| MEL-054 | Alta | TEST-0719-01C | Pareceres Standards/Spec e reinvocação code-review no delta material. | Implementado; validação real pendente. TEST-0719-02: journal guarda só referências; complemento candidato: persistir o texto dos pareceres junto ao journal. TEST-0719-04: journal guardou resumos dos pareceres; transcrições preservadas fora do repositório. TEST-0720-01: resumos aceitos como arquivos de parecer e full_reports true; originais só na transcrição. Integralidade não validada; resolver semântica/proveniência antes da release. TEST-0720-02: declaração incorreta sobre bloqueio de fechamento na T001, corrigida por adendo; T001/T003 sem pareceres integrais no journal. C9 reprova a rodada; recorrência a corrigir antes da release. |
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
| MEL-095 | Alta | TEST-0719-02 specs | Verificador estrutural e referências entre specs. | Candidata |
| MEL-096 | Alta | TEST-0719-02 specs | Preservar specs aprovadas durante redistribuição. | Candidata |
| MEL-097 | Crítica | TEST-0719-02 F001-T002 | Snapshot no close e registro de entrega restrito a status/CA/evidências canônicos; fingerprint completo preservado, rejeitar delta material. | Exercitado no TEST-0719-02: quatro record-delivery em tarefas sucessivas. Rejeição de delta material comprovada só offline. TEST-0719-04: record-delivery exercitado em Strict com task.md individual. |
| MEL-098 | Alta | TEST-0719-02 F001-T002 | Check histórico separado de check atual; exigir close e logs íntegros, não usar histórico como prova de alvo novo. | Exercitado no TEST-0719-02: check --historical ATENDIDO em seis journals. Recusa de log adulterado não exercitada em sessão real. |
| MEL-099 | Alta | TEST-0719-02 F001 | Journal e logs privados persistentes fora do worktree, referências duráveis, sem reconstruir registros antigos. | Parcial no TEST-0719-02: journals persistidos fora do worktree. A cópia privada da F001 não levou os 10 pareceres nem a spec original; a metodologia não grava pareceres. |
| MEL-100 | Alta | TEST-0719-02 achados 1 e 2 | Múltiplos ciclos Red–Green por CA (fatias), com referências distintas, red-reject para Red que nasce verde e ciclo incompleto bloqueando o handoff; schema 3. | Implementado; 1ª revisão independente não aprovou; 2ª aprovou com ressalvas, sem bloqueadores; validada em sessão real no TEST-0719-03 (dois ciclos Red–Green), o que resolve o bloqueio desta melhoria; caminhos negativos cobertos só offline. A publicação ainda depende da matriz em VALIDATION.md. red-reject descarta um Red aceito por vez. Não bloqueantes, sem implementação na v0.7.19 (avaliar depois): novo test-write após red-reject; referências comparadas como texto, por Red e Green; Red que falha ao executar só se resolve pela mesma referência; estado redundante e muitos conjuntos em check(); cobertura de mutação parcial; com Red que falhou ao executar pendente em ciclo reaberto, red-reject descarta o Red aceito (recuperável por regression, test-write e a mesma referência). |
| MEL-101 | Média | TEST-0719-02 achados 3 e 10 | Validação integrada de features e releases, incluindo quando repetir a instalação limpa. | Candidata para versão futura; não implementada. |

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
