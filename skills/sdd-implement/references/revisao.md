# Revisão de código da tarefa

Leia pelo `read` do journal antes da primeira rodada. A revisão obrigatória já faz parte do escopo autorizado: invoque os revisores sem esperar pedido separado. Se a interface negar a ferramenta, reporte a restrição concreta e peça a ação mínima; nunca contorne permissões.

## Pré-checagem de qualidade (A07)

Corrija tudo o que for determinístico antes de gastar revisores.

- **Cobertura:** confira requisito → CA → cenário/prova no plano e compare as asserções com o comportamento implementado. Teste previsto não é teste executado. Prova obrigatória exigível nesta fase que falte é resolvida antes da rodada; bootstrap limpo e verificação final continuam pendentes até a fase própria. CA manual segue o método aprovado, com confirmação humana quando exigida, sem Red nem teste artificial.
- **Comandos:** execute os pertinentes por aplicação afetada, conforme dependências, AGENTS.md, README, CI e plano: testes, lint/formatação, tipos, build, segurança e contratos, conforme risco. Capture com `preflight` a suíte completa e o que ainda não tem recibo no alvo atual; não repita verificação já comprovada nele. Não invente comandos, não instale ferramentas nem altere configuração. SOLID, Clean Code, KISS, DRY, YAGNI, Design Patterns e convenções do framework orientam Standards, sem impor métrica, padrão ou auditoria sem requisito.
- **Resultado:** leia a saída integral pertinente. Zero testes, testes ignorados, execução parcial ou comando que oculta falha não demonstram cenário obrigatório. Variação de contagem exige causa observada ou NÃO VERIFICADO. Se RTK compactar a saída necessária, confira o log bruto.
- **Formatação:** confira as seções EditorConfig aplicáveis, inclusive as específicas de Compose; `docker compose config` valida configuração, não formatação. Sem verificador disponível, inspecione e registre a limitação.
- **Registro da tarefa:** antes do review-start, deixe em task.md/tasks.md o status canônico, o tipo dos CA igual ao do journal (`CA01 — novo; …`, em minúsculas; tipo mudado com autorização pode ficar como no plano) e a evidência de cada CA pelo ID, sem número de comando e sem "pendente" em CA automatizado. O review-start recusa a rodada se faltar; isso não avalia o mérito da evidência.

## Alvo e contexto dos revisores

- Defina o diff da tarefa contra um baseline Git resolvível, incluindo untracked, com os arquivos previstos no plano e os ajustes autorizados como filtro explícito. Confira também o status/diff global: não esconda arquivos fora do plano, gerados ou com efeito ativo do scaffold. Se não puder separar alterações alheias no mesmo arquivo, pare. Se a revisão exigir commit ou baseline inexistente, não o crie: peça autorização ou use alternativa manual autorizada.
- Entregue a spec canônica por caminho, tarefa/plano pertinentes e a configuração real do tracker; em Light, os critérios e o plano do chat, se a versão aceitar. Tracker ausente é informado, sem criar um cerimonial.
- **Light:** só CA/plano curto, baseline, lista de arquivos, diff focalizado e padrões relevantes; sem vendor, lockfile completo, scaffold inteiro ou histórico da sessão. **Standard/Strict:** acrescente contratos, ADRs, riscos e dependências pertinentes. Permita consulta adicional sob demanda; se a skill exigir mais contexto, respeite.

Origem antes do despacho: (1) caminho esperado e revisão fixada (DEPENDENCIES, lock, recibo); (2) origem efetivamente carregada pela invocação, não só a cópia no disco; (3) hash do SKILL.md, metadados e contrato consumido (check-matt-origin.py e duplicidades, conforme o documento `compatibility.md` da skill sdd-doctor). Divergência incompatível ou origem não comprovada: não despache, e mantenha a revisão pendente ou use alternativa autorizada. Não remova cópias.

## Execução independente e sincronização (adaptação Forge)

Invoque a code-review de fato, com o contrato dela (eixos, fixed point, spec, formato). A upstream pede despacho conjunto em foreground; a Forge aceita foreground ou background com as mesmas garantias. Registre a modalidade real, sem declarar cumprimento literal do foreground.

Garantias obrigatórias em qualquer modalidade:

- dois subagentes distintos, novos e de contexto fresco, um por eixo (Standards e Spec); nenhum reaproveitado de rodada anterior ou interrompida;
- despacho conjunto, após review-start, com entradas neutras e independentes (M-06);
- mesmo baseline, fingerprint e escopo nos dois eixos;
- revisores somente leitura;
- nenhum parecer, parcial ou final, de um eixo compartilhado com o outro durante a análise;
- retornos originais integrais, identificáveis por eixo;
- alvo (SDD-TARGET) e veredito (SDD-REVIEW) escritos pelo próprio revisor, a partir do fingerprint enviado no despacho; nenhuma outra linha do parecer começa com esses marcadores.

Se a interface não permitir cumprir uma garantia, não declare a rodada independente: registre review-interrupted e siga alternativa autorizada. O que a interface não expõe fica NÃO VERIFICADO, nunca comprovado.

Copie nos dois pedidos as duas linhas finais que o review-start imprime. Se ele mostrar AVISOS (journal anterior, teste ou arquivo excluído, teste alterado fora de hora), copie-os literalmente, sem justificá-los, e peça a cada eixo que diga se a prova ficou mais fraca. Se o report listar `writes.structural_files`, inclua a lista e peça que confiram se é mesmo só esqueleto.

**Barreira de sincronização:** review-start → invocação real de code-review → despacho dos dois eixos → aguardar ambos → conferir alvo inalterado e dois retornos distintos, integrais, com veredito → review-result. Enquanto qualquer eixo estiver pendente: nenhuma edição do alvo, nenhuma correção antecipada, nenhum avanço para verify, handoff ou G4. A espera pode atravessar notificações da sessão: lançamento, notificação ou retorno sem parecer válido não equivale a conclusão. Falha, cota, cancelamento, alvo alterado ou retorno inválido: review-interrupted (evidencias-casos.md) e, depois, nova rodada completa, sem reciclar pareceres.

## Modelos de entrada neutra por eixo (M-06)

Campos para a invocação real de code-review, não skill substituta. Preserve o idioma do projeto e os marcadores literais. Não envie histórico do implementador, autoavaliação, previsão de PASS, rótulo de Red aceito, justificativa para um extra ou veredito desejado: passe o dado original e deixe o revisor concluir. Em nova rodada, envie o achado original e o delta.

### Base comum aos dois eixos

- Baseline Git resolvível, alvo e escopo aprovado (arquivos/diff incluindo untracked), caminho de trabalho e comandos de inspeção que preservem o worktree.
- Pedido original, contratos e plano pertinentes, instruções/padrões reais e tracker ou sua ausência.
- Modo somente leitura; examine diff focalizado e status global, não modifique código, dependências, serviços Docker ou journal. Não execute build/teste sem necessidade e autorização: prova adicional indispensável é pedida ao implementador. Evite vendor, caches, internals de framework e skills não pertinentes; consulte fonte adicional só por dúvida concreta.
- Atribua achados ao próprio eixo, cite arquivo/símbolo ou fonte real; diferencie bloqueio, sugestão e não verificado. Retorne no idioma do projeto, com as duas últimas linhas SDD-TARGET: <SHA-256 do alvo recebido> e SDD-REVIEW: PASS ou SDD-REVIEW: BLOCKED. BLOCKED inclui qualquer impedimento de fechamento (documentos, Red, evidências), mesmo sem defeito no código.

### Standards — entrada focalizada

> Examine o delta indicado contra instruções e padrões aplicáveis, critérios de qualidade e comandos aplicáveis. Verifique os resultados pertinentes sem tomar o exit como prova. Identifique defeitos, riscos e violações concretos, inclusive alterações não previstas e efeitos ativos. Não reaudite toda a metodologia nem inspecione internals de dependências/cache sem dúvida concreta. Informe achados, fontes e impedimentos de fechamento conforme a base comum.

### Spec — entrada focalizada

> Confronte pedido original, critérios, plano autorizado, diff e cenários/testes reais. Confira requisito → CA → cenário/prova, inclusive combinações relevantes, limites, erros, exclusões e exemplos documentados. Examine os recibos/logs pertinentes, identificados por número, caminho exato e exit bruto (report.commands.receipts), sem rótulo de resultado interpretado pelo implementador. Determine por conta própria se demonstram o requisito, se o escopo está completo e se há comportamento extra ou prova faltante. Informe achados, fontes e impedimentos de fechamento conforme a base comum.

Não dê acesso ao diretório do journal por padrão: indique somente os logs/recibos necessários, sem segredos e autorizados para leitura. Não esconda evidência desfavorável nem impeça detectar desvio de escopo. Antes de lançar, corrija entrada que induza conclusão ou exponha contexto alheio. O modelo é minimização, não isolamento, e não prova independência.

## Registrar e corrigir

- Registre cada rodada com `review-result` (formas em evidencias.md) **antes** de corrigir. Preserve o parecer integral de cada revisor, nunca resumo. Não altere o contrato upstream, não escreva o veredito pelo revisor e não use `review-pass` para contornar. No chat, apresente `## Standards` e `## Spec`, a linha-resumo exigida pela versão instalada, achados, resolução, pendências e alvo.
- Confronte veredito e texto: se incoerentes, peça correção ao próprio revisor. Sem dois retornos com veredito inequívoco, G4 fica pendente. PASS parcial não é reaproveitado.
- Agrupe os achados, corrija os pertinentes no escopo, confira o efeito real de cada correção por conteúdo ou símbolo (comando com exit 0 não prova alteração) e rode a regressão. Decisão material retorna ao workflow. Mudança de bootstrap repete a primeira execução limpa.
- **Delta depois do review-start:** qualquer arquivo coberto alterado, mesmo por ajuste editorial, exige nova rodada independente, com os dois eixos, contexto fresco e escopo focalizado no delta. Concentre correções antes da rodada final. Correção seguida apenas de teste não encerra a revisão. Em alternativa manual autorizada, justifique ajuste sem efeito semântico e rode a suíte completa.
- Preserve rodadas bloqueadas e suas resoluções no handoff. Hash e veredito não comprovam independência.

## Correção focalizada de cobertura (M-03)

Compare a prova com o pedido original, não apenas com o plano aprovado. Classes de entrada literalmente nomeadas que coexistem validamente no mesmo domínio exigem cruzamentos representativos ou exclusão explícita fundamentada no contrato (e confirmação humana se alterar requisito). Exemplo: aceitar números positivos, negativos e decimais inclui ao menos um decimal negativo não nulo como operando; -0.0 e inteiros negativos não o demonstram. Não exija produto cartesiano completo.

- Caso obrigatório sem prova é bloqueio, não sugestão, ainda que haja PASS anterior, risco percebido baixo ou custo de re-revisão. Sem exclusão sustentada, G4 fica pendente.
- Se o comportamento já existe e falta só o teste: registre o test-write para o CA, execute regressão no alvo atualizado (sem Red fabricado), confira cenário e asserção e reinvoque os dois eixos. Se o teste revelar comportamento ausente, siga TDD antes de alterar produto. Não altere critérios para caber no teste.
- Depois de PASS nos dois eixos, sugestão opcional não abre nova rodada: registre-a com motivo e aplique só se a pessoa pedir ou junto de uma correção obrigatória.
