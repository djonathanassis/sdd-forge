# Journal privado de execução (schema 3)

Leia antes da primeira escrita/scaffold. Python 3.10+ da metodologia, não runtime da aplicação. Um journal por tarefa, um comando por vez (nunca chamadas paralelas: o segundo escritor é recusado com exit 2, sem gravar), fora do worktree em diretório privado persistente. Prefira um diretório de estado do usuário (não /tmp nem scratchpad da sessão), ou destino privado já autorizado. Inicie na raiz Git após apresentar CA/plano. Resolva S (caminho absoluto de scripts/check-execution.py da skill instalada) e J (caminho absoluto journal.jsonl). Preserve journals anteriores, não migre nem reconstrua evidências. Não registre segredos. Sem Git/alvo suportado, alternativa manual autorizada. O journal não intercepta ferramentas nem comprova independência.

## Quando abrir evidencias-casos.md

Este arquivo cobre o caminho normal. Nos casos abaixo, antes de agir, leia a seção indicada de `references/evidencias-casos.md`: ela vale tanto quanto este arquivo.

| Situação | Seção |
|---|---|
| Red recusado, não comprovado ou nascido verde; fatia nova de CA verde; `red-reject` ou `reclassify` | Red focalizado; Tentativas e rejeições |
| Comando recusado, repetido ou descartado antes do handoff | Tentativas e rejeições |
| Journal anterior, abandonado ou aberto sem perfil; retomada; guard ativo ou ausente no Strict | Fluxo normal: casos; Relatório derivado |
| Preparação de ambiente rejeitada ou tardia | Fluxo normal: casos |
| Prova de ambiente feita fora do journal ou classificada errado | Evidência de ambiente |
| Segunda rodada, rodada interrompida, alvo alterado ou parecer sem veredito | Revisão e encerramento: casos |
| Cópia limpa (bootstrap) | Alvo desde init |
| Handoff com afirmação sobre cache, contagem, métrica ou causa | Revisão e encerramento: casos |
| Antes do close de tarefa com registro em arquivo; stage, commit e próxima tarefa | Registro de entrega e histórico |
| Skill atualizada ou ferramental divergente | Integridade do ferramental |
| Código existente (Brownfield): linha de base antes de alterar; refatoração estrutural | Preflight: casos; Integrações obrigatórias: casos |
| Dispensa (`waivers`) no Strict: decisão da pessoa antes de handoff e close | Integrações obrigatórias: casos |
| Dúvida sobre o que o alvo cobre; inventário inicial ou contexto longo | Limites; Economia de contexto |

## Preflight da tarefa e G3

Antes da primeira escrita (incluindo status, bootstrap, scaffold e testes), confirme entrada via workflow, o mesmo ID da tarefa selecionada e elegível no índice/registro canônico, título/link/caminho do plano e as fontes vigentes. Confira G1, G2 quando aplicável, predecessoras e condição de entrega com evidências, bloqueios externos, critérios/contratos/seams e G3 aplicável (no Strict, revisão vigente aprovada explicitamente). Reaproveite a confirmação estrutural válida do plano e da fonte dona dos CA, ou refaça a verificação do sdd-workflow se ausente/desatualizada; resultado mecânico não comprova identidade, elegibilidade ou aprovação. Confirme conteúdo aprovado, autorização e escopo, independentemente de chamada direta/retomada; não trate commit como aprovação. Se houver bloqueio ou divergência material, não inicialize journal nem edite o alvo para contornar a pendência; preserve eventual journal existente e devolva à fonte dona. Não reabra G3 por mera retomada ou mudança editorial verificada; em mudança material, pare a execução afetada, preserve histórico e aguarde a revisão/aprovação aplicável.

## Credenciais em comandos e logs

O log captura toda a saída do comando, inclusive traceback com argumentos e variáveis locais. Use credenciais descartáveis, geradas para o projeto Compose da tarefa, nunca as do `.env` de trabalho nem reais. Confirme que `.env` está ignorado antes de criá-lo. Não passe segredo em argumentos de processo (o journal grava o argv inteiro), URL impressa ou `--ref`: prefira variável de ambiente do container ou arquivo privado, lido pelo próprio programa. Configure o executor de testes para não exibir variáveis locais em falhas de conexão.

Confira antes de entregar log a revisor, citar trecho ou registrar handoff, sem imprimir o valor procurado. Se houver vazamento, não edite nem apague o log (o hash do recibo depende dele): não o repasse, troque a credencial, corrija a causa e declare o ocorrido sem o valor.

## Integrações obrigatórias na implementação (modo completo)

Na instalação completa, antes da primeira escrita de implementação (também em retomada sem invocação válida na sessão), confirme a origem efetivamente carregada e invoque `ponytail` pelo mecanismo nativo da interface. Reutilize a invocação comprovada na mesma sessão se ainda ativa e compatível; hook isolado ou leitura de SKILL.md não comprova invocação. Escolha a menor solução completa; não use simplificação para omitir TDD aplicável, revisão de código, verificações, evidências ou autorizações. Se a skill estiver indisponível, incompatível ou desativada, pause a implementação até preparação/autorização explícita de mudança da política, sem rebaixar o perfil. Em core-only explicitamente escolhido, aplique KISS/YAGNI nativamente sem exigir Ponytail.

Registre nas evidências existentes a origem e revisão identificadas, o retorno/nome da invocação real, ou a dispensa core-only confirmada e os controles preservados. Informe o modo no init: `--integrations complete` ou `--integrations core-only` (dispensa explicitamente escolhida, nunca para contornar a skill ausente). No modo complete, depois da invocação real e antes de escrever, registre `python3 "$S" ponytail "$J" --ref "invocação nativa e origem"`: sem isso o journal recusa scaffold, test-write e change de implementação; mudança administrativa (status, G3), sem CA, material ou ambiente, é livre somente em `docs/**/*.md`, conferida pelos caminhos observados; código, configuração e outros arquivos exigem classificação real, nos dois modos. O `--target-evidence` recusa no review-start escrita não declarada. Arquivo escrito antes do init entra na linha de base e arquivo ignorado pelo Git não é observado: inicie o journal antes de escrever. O evento é declaração, não prova: confirme invocação e ordem com `check-skill-trace.py --require ponytail` do sdd-workflow quando houver trace. Se já escreveu sem invocar, declare o desvio no handoff e em task.md; não registre como se fosse anterior.

O init exige `--integrations` e `--profile light|standard|strict` (o perfil classificado no G0), mostra a política lida do `AGENTS.md` e recusa valor abaixo dela ou linha ambígua. Escreva um valor só, como `- Perfil padrão: strict.`, `- Perfil padrão: seleção por risco.` e `- Modo de integrações: completo.`; a explicação vem depois do ponto.

## Fluxo Light mínimo

Antes do init e de qualquer escrita, confira o plano apresentado pelo workflow ou equivalente: G0 (tipo, abrangência, risco e dispensa justificada de módulos), IDs estáveis e tipos dos CA com a prova prevista por ID, arquivos/componentes, passos, comandos e seam aplicável. No mapeamento requisito → CA → cenário/prova, confira classes de entrada, limites, erros e cruzamentos relevantes para o pedido; não confunda lista de exemplos com cobertura. Se faltar mapeamento, apresente a versão curta corrigida antes de escrever; não copie CA de exemplos nem reclassifique após executar, salvo `reclassify` (abaixo). Preserve a autorização real; só pergunte por decisão material, seam exigido ainda não confirmado ou bloqueio concreto. Não imponha aprovação rotineira, arquivo de plano ou documento adicional.

- Se escrever Dockerfile/Compose/configuração manualmente, registre change de ambiente com os caminhos e CA de ambiente realmente afetados. Não simule scaffold ou read de scaffolds. Capture build/install iniciais reais com prepare, um comando por recibo, após esse change e antes de Red ou outra prova de CA. Se gerar lockfile/configuração, confira e registre o novo delta de ambiente antes de prosseguir. Consulte scaffolds somente quando houver geração/importação ou saída temporária que exija o checklist. Não introduza comportamento de produto antes do Red aplicável.
- Use environment-check para CA de ambiente e Red/Green para comportamento novo. Prefira passos necessários à prova, sem guard artificial, script auxiliar, README ou dependência fora do escopo. Comandos de uso no chat bastam quando não houver documento exigido/alterado.
- Não repita preflight já coberto por execução capturada no alvo pertinente: escolha somente verificações adicionais que revelem falha distinta, exigência do projeto ou risco real. Não reutilize recibos para forjar eventos distintos; a verificação final após revisão e o bootstrap limpo aplicável continuam exigidos.
- Invoque sdd-implement antes da primeira escrita, tdd para CA funcionais automatizáveis e code-review conforme contrato e política. Mantenha revisão, journal privado, handoff, G4, Docker e autorizações Git. Sem comprovação, declare pendência. Não confunda simplificação com dispensa de evidência.

## Fluxo normal

~~~sh
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/sdd-forge/journals"
JDIR="$(umask 077; mkdir -p "$STATE" && mktemp -d "$STATE/task.XXXXXXXX")"
J="$JDIR/journal.jsonl"
~~~

Confira sucesso e caminho privado fora do worktree antes de init. Não sobrescreva journals anteriores; preserve logs e referências/pareceres pertinentes junto ao journal, sem segredos. Não faça upload, commit, descarte ou cópia de credenciais automaticamente. Registre caminho e alvo no artefato canônico; não dependa da memória da sessão.

**Retomada:** antes de abrir journal ou escrever em sessão nova, rode `python3 "$S" active --root . --task F001-T001`. Ele só lê e procura no diretório acima. Código 0: mostra o caminho, o que já foi decidido e a próxima ação; continue nesse journal. A ação é orientação: se o verificador recusar, vale a mensagem dele. Código 1: não há journal aberto para este projeto ou tarefa; abra um, salvo se o aviso citar outro que seja o seu; se listar trabalho abandonado com pendências, veja Descrição diferente em evidencias-casos.md antes do init. Outro worktree ou projeto movido não é encontrado. Código 3 (sem `--task`): há um journal aberto; confira se é o seu trabalho. Se for, `python3 "$S" active --root . --use CAMINHO`; se não for, abra o seu com `init`. Código 2: há mais de um, ou algum em uso, ilegível ou sem tarefa; use `--use` só se um deles for, sem dúvida, o seu, e na dúvida mostre a lista ao usuário. Mudança só de documentos (`docs/` ou `.md` da raiz), sem tarefa, não precisa de journal: os abertos de outros trabalhos não a impedem. `init` e `--use` gravam a escolha no diretório de estado, fora do projeto; é ela que o guard segue. Duas demandas na mesma pasta misturam alterações: para trabalho paralelo, prefira um worktree por demanda. Journal travado (por exemplo, comando sem resultado) termina com `python3 "$S" abandon "$J" --ref "motivo real"`: isso não aprova a tarefa e não apaga evidência; o trabalho recomeça em outro journal.

~~~sh
python3 "$S" init "$J" --observe-writes --review-verdicts --red-evidence --criterion-evidence --reference-evidence --target-evidence --attempt-evidence --tool-evidence --integrations complete --profile standard --criterion F001-T001-CA01:new --criterion F001-T001-CA02:environment --ref "mensagem real com CA/plano"
# Após invocar a skill de fato; omita em core-only:
python3 "$S" ponytail "$J" --ref "invocação nativa e origem confirmadas"
# Somente se houver geração/importação:
python3 "$S" read "$J" --name scaffolds --ref "preparação de scaffold"
python3 "$S" prepare "$J" --ref "geração em staging" -- docker run ...
~~~

Use nos critérios o ID completo da tarefa (`F001-T001-CA01`, ou `F001-T001-CA1` se o registro usa CA1): é ele que vincula journal, documento, revisão e entrega. O init recusa IDs de tarefas diferentes, mistura com ID curto e, em projeto com tarefas documentadas, ID curto ou sem documento localizado. Trabalho legítimo sem tarefa canônica (por exemplo, Light) usa `--no-task "motivo real"`; sem tarefas documentadas, ID curto basta. ID completo sem documento localizado também é recusado no init, antes de haver evidência a perder. Dispensas aparecem em check e report (`waivers`); não as use para evitar registro existente.

**Trabalho sem ID de tarefa:** identifique-o com `--demand "descrição curta"`. O init recusa um segundo journal aberto para a mesma tarefa ou demanda, e recusa journal de tarefa ou demanda fora de `${XDG_STATE_HOME:-~/.local/state}/sdd-forge/journals/<pasta>/journal.jsonl`, onde o próximo init o procura; mantenha a mesma base em todas as sessões.

Para ambiente escrito à mão, após conferir os arquivos reais e antes da primeira prova de CA, a sequência pode ser (adapte IDs, caminhos e comandos):

~~~sh
python3 "$S" change "$J" --ca F001-T001-CA02 --environment yes --material no --path Dockerfile --path docker-compose.yml --ref "ambiente inicial escrito e conferido"
python3 "$S" prepare "$J" --ref "build inicial" -- docker compose build
python3 "$S" prepare "$J" --ref "dependências iniciais" -- docker compose run --rm app composer install
# Se composer.lock foi criado, confira o delta antes de registrar:
python3 "$S" change "$J" --ca F001-T001-CA02 --environment yes --material no --path composer.lock --ref "lockfile gerado e conferido"
~~~

Exemplos ilustrativos: substitua comandos e referências pelos reais. Critérios new, regression, manual e environment (modo --criterion-evidence). Em novo journal de execução, use `--observe-writes`: ele registra hashes iniciais dos arquivos rastreados e não ignorados. Cada `test-write` e `change` exige `--path caminho/relativo` (repita por arquivo realmente alterado); bytes iguais ao último checkpoint ou teste inexistente são recusados. Declare somente arquivos pertinentes e realmente alterados, não documentação alheia para satisfazer o teste. No modo --target-evidence, scaffold exige --path de cada delta real; em journals anteriores atualiza o checkpoint inicial. Journals anteriores continuam legíveis, sem observação retroativa. Use subcomandos tipados abaixo, um comando real por chamada. Não agrupe comandos em variável de shell nem use pipeline que mascare falha. Use argv literal, argumentos entre aspas e caminhos absolutos; funciona em Bash/Zsh. Para executar em outro diretório, use subshell `(cd "$DIR" && python3 "$S" ...)` ou opção nativa do comando. Nunca execute runtime da aplicação no host.

| Ação | Registro |
|---|---|
| prepare | Cada comando real de preparação inicial (gerador, importação, install, build, key); sucesso associado imediatamente; ambiente manual não exige scaffold. Outra aplicação preparada mais tarde: antes, registre `change --environment yes` com os arquivos dela; só sem Red em aberto nem rodada de revisão aberta, e a prova de ambiente e a revisão anteriores precisam ser refeitas |
| scaffold | event com environment booleano após importação/preparação; sem comportamento de produto |
| tdd | event com invocação real e seams confirmados; tdd-manual exige authorization prévia |
| test-write | event com ids automatizáveis após escrever/alterar teste, antes de Red; não é change |
| red | comando focalizado, um CA por Red no modo --criterion-evidence; selecione o teste que comprova a falha |
| change | event com ids afetados, material e environment booleanos, após implementação/delta e antes dos testes; um `change` por fatia, com `--path` repetido para todos os arquivos dela, não um por arquivo |
| change --structural | `--structural --path ARQUIVO --ref "esqueleto"`; não aceita `--ca`, `--material no` nem `--environment yes`. Só para esqueleto que não atende a nenhum critério (tipos, assinaturas, stub) |
| ignored | `--path` de arquivo inalterado que a tarefa passou a ignorar; ver Limites (casos) |
| green | comando focalizado, --ca F001-T001-CA01,F001-T001-CA03, primeira comprovação de cada CA ou fechamento de fatia aberta por novo Red |
| regression | comando com --ca IDs já verdes ou critérios de regressão; nunca substitui primeiro Red/Green |
| preflight | verificações determinísticas aplicáveis antes da revisão, sem substituir testes ou revisão |
| environment-check | comando tipado com --ca de ambiente, sucesso real antes da revisão; repita se afetado por mudança |
| manual | event com id e prova real, antes de verify. Em CA `new`, `regression` ou `environment`, só complementa a prova automatizada já registrada (por exemplo, conferência da página): exige `--by` (quem conferiu) e `--how` (como e o que viu) |
| reclassify | `--ca` um CA new, `--authorization` real do usuário e `--ref` com a justificativa; exige journal com `--target-evidence`, nenhuma tentativa Red do CA pendente (cada recibo é resolvido ou rejeitado individualmente, em qualquer ordem) e que a última tentativa tenha nascido verde com alvo estável e sido rejeitada; recusa com Red aceito em qualquer momento, test-write/change no CA ou change material sem CA depois da última tentativa, Green ou ciclo reaberto; vira regression, só aceita `regression` tipada com alvo estável |
| waiver-decision | `--waiver`, `--answer` com a resposta humana citada e `--ref`; exigido no Strict antes de handoff e close |
| tool-update | `--authorization` e `--ref`; adota o manifesto da skill instalada após atualização legítima, sem comando ou revisão aberta e, após handoff, só depois de `reopen` (permitido com ferramental divergente); exige nova revisão, verify e handoff antes do close; manifesto do init e histórico ficam; report lista hashes antes/depois e arquivos alterados; referências alteradas devem ser relidas |

~~~sh
python3 "$S" red "$J" --ca F001-T001-CA01 --failure-kind functional --expect-failure "nome do teste: falha esperada específica" --ref "falha esperada: rota ausente" -- docker compose run --rm app php artisan test --filter=HelloTest
# Após implementar e registrar change:
python3 "$S" green "$J" --ca F001-T001-CA01 --ref "teste do contrato" -- docker compose run --rm app php artisan test --filter=HelloTest
~~~

**Não encadeie uma declaração de test-write/change com uma edição ainda não conferida.** Depois de cada escrita, confirme o delta real do arquivo (diff ou leitura focalizada do trecho), incluindo a existência do teste previsto, antes de declarar. Exit 0 de uma substituição não prova que houve alteração. Se o delta não ocorreu, não registre a ação; corrija ou mantenha pendente. Se já houver declaração inexata, preserve o journal original e registre a discrepância; não alegue G4 confiável até revalidar a evidência afetada. Não confunda o plano aprovado com o plano efetivamente apresentado.

O verificador avisa, sem julgar, quando um teste já registrado é excluído (renomear também conta), passa a ser ignorado, é alterado por `change` ou `scaffold`, é alterado entre a implementação e o Green, ou é alterado e aprovado sem um novo Red; e quando outro arquivo é excluído.

- Só um Red novo e não rejeitado, do mesmo CA e executando o teste alterado, dispensa o aviso; o verificador não sabe qual arquivo o comando rodou. Cite no `test-write` todos os CA que a alteração toca. CA de regressão não tem Red e sempre gera aviso.
- Sem novo Red até o fim do journal, o aviso aparece no seguinte, mesmo com outros CA.
- Não são vistos: teste sem `test-write` neste journal ou no anterior da tarefa; teste novo depois da implementação; alteração desfeita antes do próximo registro. Confira no log o que cada Green executou.
- Escreva o motivo no `--ref`, inclua os avisos nos pedidos dos dois revisores e reconheça com `handoff --ack-notices SHA-256`.

**Antes do Red:** o Red só é aceito com toda escrita já registrada: teste com `test-write`, esqueleto com `change --structural`, dependência e documento de `docs/` com `change --material no` e o `--environment` real (com ciclo reaberto, a dependência cita `--ca`); código ou outro documento já escrito segue **Código que já existe**. Tudo isso também vale depois de Red não comprovado (por exemplo, módulo ausente): registre e repita o mesmo Red. Se o esqueleto já faz o teste passar, não é esqueleto: o Red nasce verde. Teste não é esqueleto: sem `test-write`, as alterações dele não serão avisadas.

**Código que já existe:** nunca desfaça, restaure, remova nem troque trabalho presente na pasta para obter Red, por edição, cópia ou comando (`git checkout`, `git restore`, `git stash`), nem que seja temporário ou com cópia guardada. Mostre à pessoa quais arquivos já têm o comportamento e pergunte como seguir. Se ela quiser manter o código: comece um journal que já o encontre na pasta (`abandon` no atual, se houver), escreva o teste (se o teste também já estava na pasta, vá direto ao Red, sem `test-write`) e rode o Red; ele nasce verde, então use `red-reject`, `reclassify` com a resposta dela e `regression`. Se for só um documento, basta o journal novo, e o Red segue o fluxo normal. Refazer o código do zero só a pedido dela.

Exemplos após a ação real:

~~~sh
python3 "$S" scaffold "$J" --environment yes --path Dockerfile --path docker-compose.yml --ref "importação conferida (exemplo de caminhos)"
python3 "$S" tdd "$J" --ref "invocação e seams confirmados"
python3 "$S" test-write "$J" --ca F001-T001-CA01 --path tests/Feature/HelloTest.php --ref "testes escritos"
python3 "$S" change "$J" --ca F001-T001-CA01 --path routes/api.php --material yes --environment no --ref "delta implementado após Red"
python3 "$S" manual "$J" --ca F001-T001-CA02 --ref "prova manual real (se o CA constar no plano)"
python3 "$S" red-reject "$J" --ca F001-T001-CA01 --ref "motivo real da tentativa rejeitada"
~~~

Os exemplos são independentes; não execute red-reject em ciclo válido. Para change sem CA, omita --ca somente quando legítimo; as mesmas validações do schema 3 continuam aplicáveis. `review-start`, `handoff` e `read` também aceitam `--ref` (read exige `--name`). Recupere a referência com read --name scaffolds/revisao/verificacao antes da etapa correspondente; no modo --reference-evidence consuma a própria saída, sem leitura duplicada. Transições inválidas são rejeitadas antes de aceitar evento ou executar comando tipado. Não declare exit/receipts/target. O executor registra argv, cwd, horários, duração, exit, log privado e associação; Red exige exit 1–125, mas confira motivo e cobertura no log (uma falha de status não prova por si só outro critério). Não associe CA sem prova; agrupe critérios inseparáveis no plano quando apropriado. Se falha não for a esperada, registre event red-reject com ids e motivo real antes de implementar; repita Red válido. Não fabrique falha. Green/regression exigem exit 0. Falha tipada preserva log e sucessos anteriores, não satisfaz a etapa; repita com mesmos --ref/--ca (referência estável à finalidade) após corrigir. Tentativa final falha não pode ser mascarada por outro comando bem-sucedido. Comando interrompido mantém pendência; não edite o journal. `run` + `event`/ `discard` continuam para diagnóstico/compatibilidade, não são fluxo normal. Rejeições privadas em rejections.jsonl. Confira saída real, leia log completo se necessário.

## Fatias sucessivas do mesmo CA

### Evidência de ambiente, sem Red artificial

Classifique no plano antes do init: new para comportamento novo, regression para comportamento existente, environment para requisito operacional verificável (por exemplo, suíte executada em Docker), manual para inspeção/documentação ou prova não automatizável. O modo --criterion-evidence exige --red-evidence e preserva o modo de journals anteriores.

Após scaffold/preparação ou mudança de ambiente autorizada, execute o comando real que demonstra o CA:

```bash
python3 "$S" environment-check "$J" --ca F001-T001-CA02 --ref "suíte no container conforme plano" -- docker compose run --rm app php artisan test
```

### Red focalizado (v0.7.21)

Em novos journals use também `--red-evidence --criterion-evidence`. Um Red tipado comprova somente um CA: filtre o teste correspondente e use o marcador pertinente. Green/regression podem agrupar CA efetivamente cobertos. Journals anteriores mantêm seu contrato, sem reclassificação retroativa. Antes de executar cada Red, declare `--failure-kind functional|bootstrap` e `--expect-failure` com trecho literal específico esperado do teste e motivo (8–512 caracteres, uma linha, sem segredos). Escolha pelo contrato e formato do teste, nunca copiando uma falha arbitrária depois da execução. Se um comportamento novo realmente exige uma falha de bootstrap como parte do contrato, identifique o CA novo no plano e passe `--bootstrap-ca ID` no init (repetível); não use para simples requisito de execução em ambiente. Não marque CA de HTTP, autorização ou regras de negócio como bootstrap só porque o ambiente ainda não inicializa. Separe CA quando os motivos não são inseparáveis. Falha de configuração, dependência ou inicialização em teste funcional não prova a asserção: investigue com run/discard e obtenha o Red esperado; se necessário, retorne ao workflow para ajustar plano/CA, sem reconstruir journal.

O primeiro ciclo Red → change → Green é obrigatório para CA `new`. Depois do Green, cada fatia com comportamento ainda ausente repete: test-write → red → change → green, com `--ref` distinto dos ciclos anteriores do CA.

## Revisão e encerramento

~~~sh
# Claude Code: ID de cada subagente; o texto vem da transcrição, sem copiar
python3 "$S" review-result "$J" --standards "referência real Standards" --spec "referência real Spec" --standards-transcript ID --spec-transcript ID --standards-origin subagent --spec-origin subagent --ref "conferência dos retornos originais"
# Interface sem transcrição legível: arquivo com o retorno integral de cada revisor
python3 "$S" review-result "$J" --standards "referência real Standards" --spec "referência real Spec" --standards-file /caminho/privado/standards.md --spec-file /caminho/privado/spec.md --standards-origin subagent --spec-origin subagent --ref "conferência dos retornos originais"
~~~

Em journals novos, `--standards`/`--spec` identificam o revisor (ID do subagente, sessão ou pessoa), `--*-origin` diz quem ele é (`subagent`, `session` ou `human`) e o parecer termina com `SDD-TARGET: <alvo impresso pelo review-start>` e, em seguida, o veredito; alvo ausente ou de outra rodada é recusado. Nunca arquive resumo no lugar do retorno. A transcrição tem de estar na pasta de dados do Claude Code, ser deste projeto e posterior ao review-start; o verificador guarda o texto e o hash dela e recusa `--*-file` diferente. Vale a última entrega do subagente; retratação posterior exige nova entrega. Sem transcrição, o registro fica como "origem declarada": no Strict isso é a dispensa `unproven-review`, que bloqueia handoff e close até a decisão da pessoa para o alvo atual; nos demais perfis só aparece em check e report. Transcrição prova que o texto não foi reescrito, não que o revisor era independente.

Execute review-result somente após a barreira de Execução independente e sincronização (revisao.md), com os dois retornos válidos; informe no --ref a modalidade real (foreground ou background) e a conferência do alvo e dos retornos. Saída 0: ambos PASS; 1: rodada BLOCKED registrada (não permite verify/handoff/close ATENDIDO); 2: entrada inválida, inclusive veredito ausente, ambíguo ou arquivos iguais. Não altere arquivos/pareceres para obter PASS. Corrija achados, registre o delta, rode regressão pertinente e inicie nova revisão com ambos os eixos. O histórico bloqueante permanece. Arquivos de entrada devem ser UTF-8 não vazio, até 2 MiB, sem symlink; o executor arquiva bytes em review-<sha256>.txt (0600), valida hashes e deriva vereditos no replay atual/histórico. Se texto original não estiver disponível ou contradizer veredito, mantenha pendência e solicite parecer válido, ou alternativa manual explicitamente autorizada. Não copie segredos nem publique arquivos.

Após revisão, recupere verificacao com read do journal. Capture cada passo da cópia limpa com bootstrap, cada verificação final com verify, ambos com --ref estável e argv após --. Registre evidência manual antes de verify, após obter a prova (por exemplo, bootstrap). Apenas red/green/regression/environment-check aceitam --ca entre os comandos capturados; bootstrap/verify/preflight/prepare não aceitam. Consulte `python3 "$S" verify --help` se necessário. Exemplo de sintaxe: `python3 "$S" verify "$J" --ref "suíte final" -- docker compose run --rm app php artisan test`. Execute asserções HTTP reais; up/stop isolados não comprovam resposta. Se uma chamada for rejeitada antes de executar, corrija a sintaxe e repita a sequência necessária, sem alegar prova da tentativa incompleta. Se bootstrap falhar, repita a tentativa limpa completa; não use cleanup para mascarar falha. Confirme cobertura completa, não apenas exit 0. ### Referências recuperadas e resumo fiel (C9)

Antes do handoff, derive os fatos mecânicos de report e confronte os recibos e retornos reais. Em Light, use o próprio resumo no chat, não crie documento extra. Inclua quatro campos curtos:

- **Escopo e resultado:** IDs, evidências e recibos por CA; diferencie comportamento novo, regressão, ambiente e manual. Não atribua Red funcional a erro de ambiente.
- **Revisão e verificação:** alvos, rodadas (inclusive bloqueadas/interrompidas), bootstrap/verify com exit e recibos (report.verification); confira se o teste efetivamente demonstra o CA. Não atribua ao próprio trabalho artefatos preexistentes, resultados externos ou limpeza não executada.
- **Limites e exceções:** origem/revisão não confirmada, autorização de alternativa, tracker/spec/baseline ausente, execução parcial/cache e demais limitações pertinentes; cite sugestões relevantes não aplicadas, com motivo. Se parecer foi retranscrito, declare-o; não diga igualdade byte a byte sem prova.
- **Decisão e entrega:** estado registrado do G4 e pendências/autorizações Git. Antes de close, não anuncie G4 atendido. Após close, confira report/check e confronte o resumo final; corrija afirmação inexata, não reescreva a evidência original.

Registre handoff com ref do resumo real e execute `python3 "$S" check "$J"`. O implement entrega S/J, CA, logs, pareceres e limites; somente o workflow confere e decide close na mesma sessão, seguindo **Registro de entrega e histórico** (evidencias-casos.md) antes de selar G4. Não execute close simples para uma tarefa que ainda terá registros canônicos atualizados. Check consistente não é aprovação. PENDENTE/BLOQUEADO com motivo registra decisão sem selar (exit 1). Se handoff precisar correção, use reopen "$J" "motivo". Sem evidência equivalente, não encerre. Alternativa manual excepcional: autorização explícita informada, conferência das provas e limitações pelo workflow; `close-manual "$J" --authorization "referência real da autorização" --ref "decisão fundamentada, provas e limites"` sela como manual, check permanece não zero. Não é aprovação automática nem cura ausência de evidência; se journal indisponível/interrompido, registre decisão no artefato canônico. Não recomende manual só para contornar erro operacional. Não solicite Git sem G4 atendido e autorização específica.
