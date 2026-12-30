# Journal privado de execução (schema 3)

Leia antes da primeira escrita/scaffold. Usa Python 3.10+ da metodologia, não o runtime da aplicação.

- `S` é o caminho absoluto de scripts/check-execution.py da skill instalada; `J`, o do journal.jsonl. A shell do agente pode não guardar variáveis entre chamadas nem permitir comando com elas: nesse caso, escreva os caminhos por extenso.
- Um journal por tarefa, fora do worktree, em diretório privado persistente (não /tmp nem scratchpad). Um comando por vez: o segundo escritor é recusado.
- Não edite, apague nem migre journals, logs ou pareceres, e não reconstrua evidência. Não registre segredos nem envie, publique ou descarte esses arquivos.
- O journal registra o que foi declarado e executado. Não intercepta ferramentas nem comprova independência, compreensão ou cobertura semântica.
- Sem Python, Git ou alvo suportado, só alternativa manual autorizada.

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

Antes da primeira escrita (inclusive status, bootstrap, scaffold e testes), confirme: entrada via workflow; ID, título, link e caminho da tarefa elegível selecionada; G1, G2 quando aplicável e G3 (no Strict, revisão vigente aprovada explicitamente); predecessoras, condição de entrega e bloqueios externos; critérios, contratos e seams. Reaproveite a verificação estrutural válida do plano; ela não comprova identidade, elegibilidade ou aprovação, e commit não é aprovação. Bloqueio ou divergência material: não abra journal para contornar, devolva à fonte dona. Retomada ou mudança editorial verificada não reabre G3.

## Credenciais em comandos e logs

O log captura toda a saída, e o journal grava o argv inteiro. Use credenciais descartáveis do projeto Compose da tarefa, nunca as do `.env` de trabalho nem reais, por variável de ambiente do container ou arquivo privado; não em argumento de processo, URL impressa ou `--ref`. Confirme que `.env` está ignorado antes de criá-lo e que o executor de testes não exibe variáveis locais em falhas de conexão.

Confira o log, sem imprimir o valor procurado, antes de entregá-lo a revisor, citar trecho ou registrar handoff. Se houver vazamento, não edite nem apague o log (o hash do recibo depende dele): não o repasse, troque a credencial, corrija a causa e declare o ocorrido sem o valor.

## Integrações obrigatórias na implementação (modo completo)

- Antes da primeira escrita, também em retomada sem invocação válida na sessão, confirme a origem carregada e invoque `ponytail` pelo mecanismo nativo da interface; hook isolado ou leitura de SKILL.md não comprova invocação. Reutilize a invocação da sessão enquanto ativa.
- Escolha a menor solução completa; não use simplificação para omitir TDD aplicável, revisão de código, verificações, evidências ou autorizações.
- Skill indisponível, incompatível ou desativada: pause a implementação até preparação ou autorização explícita, sem rebaixar o perfil nem trocar para core-only por conta própria. Core-only é escolha explícita do projeto e aplica KISS/YAGNI nativamente.
- Sem o registro `ponytail`, o journal recusa scaffold, test-write e change de implementação. Mudança administrativa (status, G3), sem CA, material ou ambiente, é livre somente em `docs/**/*.md`; código, configuração e outros arquivos exigem classificação real, nos dois modos.
- O evento é declaração, não prova: havendo trace, confirme com `check-skill-trace.py --require ponytail` do sdd-workflow. Se já escreveu sem invocar, declare o desvio no handoff e em task.md; não registre como se fosse anterior.

O init exige `--integrations` e `--profile`, mostra a política lida do `AGENTS.md` e recusa valor abaixo dela ou linha ambígua. Escreva um valor só, como `- Perfil padrão: strict.`, `- Perfil padrão: seleção por risco.` e `- Modo de integrações: completo.`; a explicação vem depois do ponto.

## Fluxo Light mínimo

O Light usa o mesmo journal, com menos documentos. Antes do init, confira o registro apresentado pelo workflow (G0, CA com tipo e prova, arquivos, passos, seam e mapeamento requisito → CA → cenário/prova); se faltar algo, apresente a versão curta corrigida antes de escrever. Não imponha aprovação rotineira, arquivo de plano ou documento adicional, e não reclassifique CA após executar, salvo `reclassify`.

Sequência normal: init → ponytail → tdd → test-write → red → change → green → read revisao → review-start → dois revisores → review-result → read verificacao → verify → handoff → close pelo workflow. Regressão troca red/green por `regression`; CA manual usa `manual`; CA de ambiente usa `environment-check`.

- Prefira os passos necessários à prova, sem guard artificial, script auxiliar, README ou dependência fora do escopo.
- Só acrescente `preflight` para risco distinto, exigência do projeto ou suíte ainda não executada no alvo. Um recibo não serve a dois eventos.
- Dockerfile, Compose ou configuração escritos à mão são `change` de ambiente, não scaffold. Leia scaffolds somente quando houver geração, importação ou saída temporária.

## Fluxo normal

~~~sh
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/sdd-forge/journals"
JDIR="$(umask 077; mkdir -p "$STATE" && mktemp -d "$STATE/task.XXXXXXXX")"
J="$JDIR/journal.jsonl"
~~~

**Retomada:** em sessão nova, antes de abrir journal ou escrever, rode `python3 "$S" active --root . --task F001-T001`.

- Código 0: mostra caminho, decisões e próxima ação; continue nesse journal. Se o verificador recusar a ação, vale a mensagem dele.
- Código 1: não há journal aberto; abra um, salvo se o aviso citar outro que seja o seu. Se listar trabalho abandonado com pendências, veja Descrição diferente em evidencias-casos.md antes do init.
- Código 3 (sem `--task`): há um aberto. Se for o seu, `python3 "$S" active --root . --use CAMINHO`; se não, abra o seu com `init`.
- Código 2: há mais de um, ou algum em uso, ilegível ou sem tarefa. Use `--use` só se um deles for, sem dúvida, o seu; na dúvida, mostre a lista ao usuário.

Mudança só de documentos (`docs/` ou `.md` da raiz), sem tarefa, não precisa de journal. Para trabalho paralelo, prefira um worktree por demanda; `active` não encontra journal de outro worktree nem de projeto movido. Journal travado termina com `python3 "$S" abandon "$J" --ref "motivo real"`: não aprova a tarefa nem apaga evidência.

~~~sh
python3 "$S" init "$J" --integrations complete --profile standard --criterion F001-T001-CA01:new --criterion F001-T001-CA02:environment --ref "mensagem real com CA/plano"
# Após invocar a skill de fato; omita em core-only:
python3 "$S" ponytail "$J" --ref "invocação nativa e origem confirmadas"
# Somente se houver geração/importação:
python3 "$S" read "$J" --name scaffolds --ref "preparação de scaffold"
python3 "$S" prepare "$J" --ref "geração em staging" -- docker run ...
~~~

- **Tipos de CA**, definidos no plano: `new` (comportamento novo), `regression` (já existente), `environment` (requisito operacional verificável) e `manual` (inspeção ou prova não automatizável).
- **ID completo da tarefa** (`F001-T001-CA01`): vincula journal, documento, revisão e entrega. O init recusa IDs de tarefas diferentes, mistura com ID curto e, em projeto com tarefas documentadas, ID curto ou sem documento. Trabalho legítimo sem tarefa canônica usa `--no-task "motivo real"`, que aparece como dispensa (`waivers`); não o use para evitar registro existente.
- **Sem ID de tarefa:** identifique o trabalho com `--demand "descrição curta"`. O init recusa segundo journal aberto para a mesma tarefa ou demanda, e journal fora do diretório acima; mantenha a mesma base em todas as sessões.
- O init grava os hashes iniciais dos arquivos rastreados e não ignorados: abra o journal antes de escrever. Arquivo ignorado pelo Git não é observado, e escrita não declarada é recusada no review-start.

Para ambiente escrito à mão, após conferir os arquivos reais e antes da primeira prova de CA (adapte IDs, caminhos e comandos):

~~~sh
python3 "$S" change "$J" --ca F001-T001-CA02 --environment yes --material no --path Dockerfile --path docker-compose.yml --ref "ambiente inicial escrito e conferido"
python3 "$S" prepare "$J" --ref "build inicial" -- docker compose build
python3 "$S" prepare "$J" --ref "dependências iniciais" -- docker compose run --rm app composer install
# Se composer.lock foi criado, confira o delta antes de registrar:
python3 "$S" change "$J" --ca F001-T001-CA02 --environment yes --material no --path composer.lock --ref "lockfile gerado e conferido"
python3 "$S" environment-check "$J" --ca F001-T001-CA02 --ref "suíte no container conforme plano" -- docker compose run --rm app php artisan test
~~~

| Ação | Registro |
|---|---|
| prepare | Cada comando real de preparação inicial (gerador, importação, install, build, key); ambiente manual não exige scaffold. Outra aplicação preparada mais tarde: antes, registre `change --environment yes` com os arquivos dela; só sem Red em aberto nem rodada aberta, e a prova de ambiente e a revisão anteriores são refeitas |
| scaffold | `--environment yes\|no` e `--path` de cada arquivo, após importação; sem comportamento de produto |
| tdd | Invocação real e seams confirmados; tdd-manual exige authorization prévia |
| test-write | `--ca` e `--path`, após escrever ou alterar teste e antes do Red; não é change |
| red | Comando focalizado, um CA por Red; selecione o teste que comprova a falha |
| change | `--ca`, `--material`, `--environment` e `--path` repetido, após implementação/delta e antes dos testes; um `change` por fatia, não um por arquivo. Omita `--ca` somente quando legítimo |
| change --structural | `--structural --path ARQUIVO --ref "esqueleto"`; não aceita `--ca`, `--material no` nem `--environment yes`. Só para esqueleto que não atende a nenhum critério (tipos, assinaturas, stub) |
| ignored | `--path` de arquivo inalterado que a tarefa passou a ignorar; ver Limites (casos) |
| green | Comando focalizado, --ca F001-T001-CA01,F001-T001-CA03, primeira comprovação de cada CA ou fechamento de fatia aberta por novo Red |
| regression | Comando com --ca IDs já verdes ou critérios de regressão; nunca substitui primeiro Red/Green |
| preflight | Verificações determinísticas antes da revisão, sem substituir testes ou revisão |
| environment-check | `--ca` de ambiente, sucesso real antes da revisão; repita se afetado por mudança. Sem Red artificial |
| manual | `--ca` e prova real, antes de verify. Em CA automatizado, só complementa a prova já registrada: exige `--by` (quem conferiu) e `--how` (como e o que viu) |
| reclassify | CA `new` cujo Red nasceu verde e foi rejeitado vira regression; exige `--authorization` real do usuário e `--ref` com a justificativa (condições em casos) |
| waiver-decision | `--waiver`, `--answer` com a resposta humana citada e `--ref`; exigido no Strict antes de handoff e close |
| tool-update | `--authorization` e `--ref`, após atualização legítima da skill; exige nova revisão, verify e handoff (condições em casos) |

~~~sh
python3 "$S" scaffold "$J" --environment yes --path Dockerfile --path docker-compose.yml --ref "importação conferida (exemplo de caminhos)"
python3 "$S" tdd "$J" --ref "invocação e seams confirmados"
python3 "$S" test-write "$J" --ca F001-T001-CA01 --path tests/Feature/HelloTest.php --ref "testes escritos"
python3 "$S" red "$J" --ca F001-T001-CA01 --failure-kind functional --expect-failure "nome do teste: falha esperada específica" --ref "falha esperada: rota ausente" -- docker compose run --rm app php artisan test --filter=HelloTest
python3 "$S" change "$J" --ca F001-T001-CA01 --path routes/api.php --material yes --environment no --ref "delta implementado após Red"
python3 "$S" green "$J" --ca F001-T001-CA01 --ref "teste do contrato" -- docker compose run --rm app php artisan test --filter=HelloTest
python3 "$S" manual "$J" --ca F001-T001-CA02 --ref "prova manual real (se o CA constar no plano)"
~~~

**Escrita:** depois de cada edição, confirme o delta real do arquivo antes de declarar; exit 0 de uma substituição não prova que houve alteração. `--path` cita só arquivos realmente alterados: bytes iguais ao último registro e teste inexistente são recusados. Declaração inexata é preservada, com a discrepância registrada e a evidência afetada revalidada.

**Comando:** um comando real por chamada, com argv literal após `--`, sem pipeline que mascare falha e sem agrupar em variável de shell. Para outro diretório, use subshell `(cd "$DIR" && python3 "$S" ...)`. Leia o log quando a saída não bastar. Falha tipada não satisfaz a etapa: corrija e repita com os mesmos `--ref`/`--ca`; outro comando bem-sucedido não a substitui, e comando interrompido mantém pendência. Transição inválida é recusada antes de executar. `run`, `event` e `discard` são para diagnóstico e compatibilidade.

### Red focalizado (v0.7.21)

- Red → change → Green é obrigatório para CA `new`. Cada fatia com comportamento ainda ausente repete test-write → red → change → green, com `--ref` distinto dos ciclos anteriores do CA. Green e regression podem agrupar CA efetivamente cobertos.
- Um Red comprova um só CA. Antes de executar, declare `--failure-kind functional|bootstrap` e `--expect-failure`, trecho literal específico do teste e motivo (8–512 caracteres, uma linha, sem segredos), escolhido pelo contrato e não copiado de uma falha já vista.
- Falha de configuração, dependência ou inicialização não prova asserção funcional: investigue com run/discard até obter o Red esperado. `bootstrap` só vale para CA novo cujo contrato é o próprio bootstrap, identificado no plano e no init com `--bootstrap-ca ID`.
- Falha diferente da esperada: `red-reject` com o motivo real, antes de implementar, e novo Red. Não fabrique falha.

**Antes do Red:** o Red só é aceito com toda escrita já registrada: teste com `test-write`, esqueleto com `change --structural`, dependência e documento de `docs/` com `change --material no` e o `--environment` real (com ciclo reaberto, a dependência cita `--ca`). Isso também vale depois de Red não comprovado, por exemplo por módulo ausente: registre e repita o mesmo Red. Se o esqueleto já faz o teste passar, não é esqueleto.

**Código que já existe:** nunca desfaça, restaure, remova nem troque trabalho presente na pasta para obter Red, por edição, cópia ou comando (`git checkout`, `git restore`, `git stash`), nem que seja temporário ou com cópia guardada. Mostre à pessoa quais arquivos já têm o comportamento e pergunte como seguir. Se ela quiser manter o código: comece um journal que já o encontre na pasta (`abandon` no atual, se houver), escreva o teste (se o teste também já estava na pasta, vá direto ao Red, sem `test-write`) e rode o Red; ele nasce verde, então use `red-reject`, `reclassify` com a resposta dela e `regression`. Se for só um documento, basta o journal novo, e o Red segue o fluxo normal. Refazer o código do zero só a pedido dela.

**Avisos de teste enfraquecido:** o verificador avisa, sem julgar, quando um teste já registrado é excluído ou renomeado, passa a ser ignorado, muda por `change` ou `scaffold`, muda entre a implementação e o Green, ou muda e é aprovado sem novo Red; e quando outro arquivo é excluído.

- Só um Red novo e não rejeitado, do mesmo CA e executando o teste alterado, dispensa o aviso. Cite no `test-write` todos os CA que a alteração toca. CA de regressão sempre gera aviso. Sem novo Red, o aviso passa ao journal seguinte.
- Não são vistos: teste sem `test-write` neste journal ou no anterior da tarefa; teste novo depois da implementação; alteração desfeita antes do próximo registro. Confira no log o que cada Green executou.
- Escreva o motivo no `--ref`, inclua os avisos nos pedidos dos dois revisores e reconheça com `handoff --ack-notices SHA-256`.

## Revisão e encerramento

~~~sh
# Claude Code: ID de cada subagente; o texto vem da transcrição, sem copiar
python3 "$S" review-result "$J" --standards "referência real Standards" --spec "referência real Spec" --standards-transcript ID --spec-transcript ID --standards-origin subagent --spec-origin subagent --ref "conferência dos retornos originais"
# Interface sem transcrição legível: arquivo com o retorno integral de cada revisor
python3 "$S" review-result "$J" --standards "referência real Standards" --spec "referência real Spec" --standards-file /caminho/privado/standards.md --spec-file /caminho/privado/spec.md --standards-origin subagent --spec-origin subagent --ref "conferência dos retornos originais"
~~~

- Só depois da barreira de sincronização de revisao.md, com os dois retornos válidos; informe no `--ref` a modalidade (foreground ou background) e a conferência.
- `--standards`/`--spec` identificam o revisor (ID do subagente, sessão ou pessoa) e `--*-origin` diz quem ele é (`subagent`, `session` ou `human`). O parecer termina com `SDD-TARGET: <alvo impresso pelo review-start>` e o veredito; alvo ausente ou de outra rodada é recusado.
- A transcrição tem de ser deste projeto e posterior ao review-start; vale a última entrega do subagente. Arquivo é o retorno integral, UTF-8, até 2 MiB, sem symlink nem segredos. Sem transcrição, a origem fica "declarada": no Strict é a dispensa `unproven-review`, que bloqueia handoff e close até a decisão da pessoa para o alvo atual. Transcrição prova que o texto não foi reescrito, não que o revisor era independente.
- Saída 0: ambos PASS. 1: rodada BLOCKED registrada, que não permite verify, handoff nem close ATENDIDO. 2: entrada inválida. Não altere arquivos ou pareceres para obter PASS; o histórico bloqueante permanece.

Depois do PASS, recupere verificacao com `read` e capture a cópia limpa com `bootstrap`, quando aplicável, e as verificações finais com `verify`: `python3 "$S" verify "$J" --ref "suíte final" -- docker compose run --rm app php artisan test`. Só red, green, regression e environment-check aceitam `--ca` entre os comandos capturados.

### Referências recuperadas e resumo fiel (C9)

`read --name scaffolds|revisao|verificacao` mostra e arquiva a referência antes da etapa dela: consuma a própria saída, sem leitura duplicada. Antes do handoff, derive os fatos de `report` e confronte recibos e retornos reais. No Light, o resumo é o do próprio chat. Quatro campos curtos:

- **Escopo e resultado:** IDs, evidências e recibos por CA; diferencie comportamento novo, regressão, ambiente e manual. Não atribua Red funcional a erro de ambiente.
- **Revisão e verificação:** alvos, rodadas (inclusive bloqueadas/interrompidas), bootstrap/verify com exit e recibos (report.verification); confira se o teste demonstra o CA. Não atribua ao próprio trabalho artefatos preexistentes, resultados externos ou limpeza não executada.
- **Limites e exceções:** origem não confirmada, alternativa autorizada, tracker/spec/baseline ausente, execução parcial, cache, recusas relevantes e sugestões não aplicadas, com motivo. Se parecer foi retranscrito, declare-o.
- **Decisão e entrega:** estado registrado do G4 e pendências/autorizações Git. Antes do close, não anuncie G4 atendido; depois, confira report/check e corrija afirmação inexata, sem reescrever a evidência original.

Registre `handoff --ref` com o resumo real; se houver recusas ou avisos, ele os mostra e indica `--ack-rejections` ou `--ack-notices`. Em seguida, `python3 "$S" check "$J"`: consistente não é aprovação.

- O implement entrega S/J, CA, logs, pareceres e limites; somente o workflow confere e decide close, seguindo **Registro de entrega e histórico** (evidencias-casos.md) antes de selar G4.
- `close PENDENTE` ou `close BLOQUEADO` registra a decisão sem selar (exit 1). Para corrigir o handoff, `reopen "$J" "motivo"`.
- `close-manual "$J" --authorization "referência real da autorização" --ref "decisão fundamentada, provas e limites"` é alternativa excepcional: exige autorização explícita e evidência equivalente, e o check continua não zero. Não a use para contornar erro operacional. Com journal indisponível, registre a decisão no artefato canônico.
