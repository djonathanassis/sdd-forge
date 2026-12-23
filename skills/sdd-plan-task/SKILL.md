---
name: sdd-plan-task
description: Planeja uma tarefa elegível antes da implementação, com contratos, verificação de cada critério, pontos de teste e aprovação conforme o perfil. Cria, revisa e atualiza o plano individual.
---

<!-- Modular SDD release: 0.7.21 -->
# SDD PLAN-TASK — planejamento verificável

Módulo do Modular SDD v0.7.21, inspirado em plan-task da Full Cycle. Pode ser invocado diretamente ou pelo sdd-workflow. Não implementa código nem autoriza outras tarefas.

| Modo | Quando | Leia |
| --- | --- | --- |
| Criar | Tarefa selecionada sem plano | references/planejar.md e references/contratos.md |
| Revisar / atualizar | Plano existente, feedback ou mudança de contexto | references/revisar-atualizar.md e, para os trechos afetados, references/planejar.md e references/contratos.md |

Use templates/plan.md; carregue templates/contract.md apenas para os tipos de contrato afetados.

## Pré-requisitos

Em pedido direto de criação ou atualização sem entrada confirmada, retome sdd-workflow antes de editar; consulta somente leitura é exceção. Confirme o mesmo ID da tarefa selecionada, seu caminho e sua fonte canônica no índice aprovado (ou registro proporcional autorizado). Não troque de tarefa por inferência.

- Localize por ID estável (ex. F001-T001), caminho ou referência inequívoca. Leia AGENTS.md e instruções locais, task.md ou entrada canônica de tasks.md, spec.md, PRD quando houver, GLOSSARY.md, CONTEXT.md, HLD, LLD, ADRs e review.md pertinentes; inspecione código e testes afetados. Reutilize caminhos/documentos equivalentes existentes. Não repita descoberta. Resolva as aplicações afetadas e leia o AGENTS.md raiz e o de cada aplicação afetada; o plano cita os comandos e restrições locais aplicáveis.
- Confirme G1 e, no Strict, G2 registrado, decomposição aprovada (ou rascunho condicional agrupado pelo workflow; sem aprovação efetiva nem G3 até a quebra aprovada), predecessoras concluídas com evidências, condição de entrega satisfeita e bloqueios externos resolvidos. Confirme decisões compartilhadas disponíveis nas fontes proprietárias. Sem spec aprovada ou com conflito material, interrompa e encaminhe ao workflow; no Light não imponha uma spec formal, use requisitos verificáveis existentes. Não invente testes ou aprovações.
- Inspecione plano existente e histórico Git quando houver; reutilize plano aprovado vigente sem nova aprovação se não houver mudança material. Commit não equivale a aprovação; preserve planos aprovados, não altere sem revisão explícita. Se o rascunho não foi aprovado, revise-o em vez de criar duplicata. Não exija Git ou commit em projeto sem repositório.

## Regras centrais

- Não crie planos vazios ou de tarefas futuras. Planeje somente a tarefa escolhida e elegível (ou o rascunho condicional do primeiro plano no agrupamento autorizado pelo workflow). Preserve IDs dos critérios locais (ex. F001-T001-CA01 ou CA1 existente), vinculados aos requisitos da spec/PRD na fonte dona dos CA. Registre referências às fontes vigentes e respectivas revisões ou referências de aprovação no contexto do plano, sem duplicar o conteúdo. Não renumere nem mude escopo silenciosamente. Se faltar ID, proponha sua atribuição estável; se faltar critério ou houver divergência, encaminhe a correção ao documento dono e aguarde aprovação. Não copie o texto canônico no plano.
- Para cada critério, identifique tipo de evidência (novo, regressão, ambiente ou manual) e registre método de verificação, cenário Dado/Quando/Então, teste previsto ou evidência manual/documental, e ponto de teste (seam) quando aplicável. Mapeie requisito → CA → cenário/prova no plano existente, preservando requisitos explícitos, limites, erros e cruzamentos relevantes de classes de entrada. Não imponha produto cartesiano sem risco/contrato que o justifique. Cruze classes literalmente nomeadas quando coexistem validamente no mesmo domínio; exclusões exigem justificativa de contrato, não custo. Prefira o ponto mais alto suficiente que prove comportamento, reutilize seams da spec e reduza duplicação sem sacrificar cobertura. Diferencie previsão de resultado executado.
- Registre contratos novos/alterados/removidos (API, BFF, eventos síncronos/assíncronos, tabelas e outras interfaces relevantes), com antes/depois quando aplicável. Mapeie cada item verificável a critérios. Sem contrato afetado, registre isso e referencie a fonte dona; não repita detalhes. Para consumidor, use um plano breve, mantendo prova por critério. Não edite snapshots gerados, schema, migrations, configuração ou código durante o planejamento.
- Liste arquivos/interfaces previstos, sequência incremental/TDD conforme skill instalada (Matt validado: Red → Green, refatoração na revisão; regressão pode nascer verde), testes existentes afetados, dados, compatibilidade, segurança, riscos e rollback proporcionais. Caminhos previstos podem mudar na implementação; desvios materiais exigem nova aprovação. Decisões de produto/arquitetura fora do escopo retornam à fonte dona e reabrem gates afetados. Defeito em tarefa já concluída ou decisão de outro dono aciona procedimento de exceção do workflow; não corrija silenciosamente.
- Documentos: identifique mudanças planejadas e encaminhe HLD/LLD às respectivas skills, sem duplicar fatos. Só aplique atualização documental autorizada, distinguindo desenho aprovado, implementação observada e mudança planejada. Nunca marque um contrato como existente antes de evidência. G4 verifica sincronização efetiva.

## Ambiente de execução

Planeje bootstrap, instalação, execução e verificação exclusivamente via containers Docker Compose; use serviços e comandos reais ou indique propostas a confirmar. Em primeira tarefa Greenfield, planeje geração do esqueleto dentro de container autorizado, Dockerfile/.dockerignore por aplicação e Compose raiz (direto para aplicação única; `include` por módulo em monorepo). Planeje volumes de dependências, lockfiles, permissões, rede interna, portas e prontidão quando pertinentes. Em Brownfield preserve estrutura e planeje migração aprovada sem fallback nativo. Registre comandos de build/test/lint (quando aplicáveis), condição de Docker/daemon indisponível e critérios de aceitação pertinentes; não invente resultados nem crie arquivos de infraestrutura durante planejamento.

## Persistência e aprovação

- Strict: `tasks/<id>-<slug>/plan.md` ao lado de task.md; no Standard, plano curto no local apropriado ou plan.md se a tarefa for individualizada; Light: plano curto, sem exigir arquivos novos; quando esta skill for necessária, mantenha G0, IDs/tipos de CA, evidência prevista, arquivos, passos e comandos no registro existente. Evite duplicar fontes. No Strict, registre Em planejamento e depois Aguardando aprovação na tarefa (não Em andamento até iniciar implementação autorizada).
- Execute a conferência estrutural aplicável de planejar.md antes de solicitar G3, também em invocação direta; confira título, link e caminho da tarefa selecionada. No formato canônico, corrija inconsistências na fonte dona, não trate exit 1/2 como sucesso. Registre o resultado e limitações no próprio plano.
- Mostre caminho, resumo breve de contratos, riscos e decisões pendentes; a versão revisável é o arquivo. Não faça commit automaticamente; commit documental opcional apenas com autorização específica, após aprovação, sem decisões abertas, e sem incluir alterações alheias. Não publique no tracker nem aplique ready-for-agent automaticamente.
- G3 no Strict exige dependências satisfeitas, G1/G2 válidos, cobertura dos critérios, contrato coerente, ausência de bloqueios materiais e aprovação explícita da revisão atual. Registre evidência real (referência à mensagem/decisão, data e revisão do plano); se não houver, mantenha pendente. Uma aprovação não autoriza outras tarefas. Pode agrupar decomposição e primeiro plano numa interação, registrando cada aprovação e verificando os pré-requisitos em ordem. Pare antes de implementar; o workflow coordena TDD e G4. Alteração material invalida a aprovação anterior e exige revalidação.

Referência: https://github.com/devfullcycle/imersao-ia1/tree/main/.claude/skills/plan-task (SKILL.md blob ebe313e1a89f102c926e00ebafb6a5e0f3a08742). Adaptação própria.
