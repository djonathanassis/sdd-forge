# Journal privado de execução (schema 3)

Leia antes da primeira escrita/scaffold. Python 3.10+ da metodologia, não runtime da aplicação. Um journal por tarefa, um escritor, fora do worktree em diretório privado persistente. Prefira um diretório de estado do usuário (não /tmp nem scratchpad da sessão), ou destino privado já autorizado. Inicie na raiz Git após apresentar CA/plano. Resolva S (caminho absoluto de scripts/check-execution.py da skill instalada) e J (caminho absoluto journal.jsonl). Preserve journals anteriores, não migre nem reconstrua evidências. Não registre segredos. Sem Git/alvo suportado, alternativa manual autorizada. O journal não intercepta ferramentas nem comprova independência.

## Fluxo Light mínimo

Antes do init e de qualquer escrita, confira o plano apresentado pelo workflow ou equivalente: G0 (tipo, abrangência, risco e dispensa justificada de módulos), IDs estáveis e tipos dos CA com a prova prevista por ID, arquivos/componentes, passos, comandos e seam aplicável. No mapeamento requisito → CA → cenário/prova, confira classes de entrada, limites, erros e cruzamentos relevantes para o pedido; não confunda lista de exemplos com cobertura. Se faltar mapeamento, apresente a versão curta corrigida antes de escrever; não copie CA de exemplos nem reclassifique após executar. Preserve a autorização real; só pergunte por decisão material, seam exigido ainda não confirmado ou bloqueio concreto. Não imponha aprovação rotineira, arquivo de plano ou documento adicional.

- Se escrever Dockerfile/Compose/configuração manualmente, registre change de ambiente com os caminhos e CA de ambiente realmente afetados. Não simule scaffold ou read de scaffolds. Capture build/install iniciais reais com prepare, um comando por recibo, após esse change e antes de Red ou outra prova de CA. Se gerar lockfile/configuração, confira e registre o novo delta de ambiente antes de prosseguir. Consulte scaffolds somente quando houver geração/importação ou saída temporária que exija o checklist. Não introduza comportamento de produto antes do Red aplicável.
- Use environment-check para CA de ambiente e Red/Green para comportamento novo. Prefira passos necessários à prova, sem guard artificial, script auxiliar, README ou dependência fora do escopo. Comandos de uso no chat bastam quando não houver documento exigido/alterado.
- Não repita preflight já coberto por execução capturada no alvo pertinente: escolha somente verificações adicionais que revelem falha distinta, exigência do projeto ou risco real. Não repita sondagens, consultas externas, leitura de referência ou confirmação de seam por rotina. Não reutilize recibos para forjar eventos distintos; a verificação final após revisão e o bootstrap limpo aplicável continuam exigidos.
- Invoque sdd-implement antes da primeira escrita, tdd para CA funcionais automatizáveis e code-review conforme contrato e política. Mantenha revisão, journal privado, handoff, G4, Docker e autorizações Git. Sem comprovação, declare pendência. Não confunda simplificação com dispensa de evidência.

## Fluxo normal

~~~sh
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/sdd-forge/journals"
JDIR="$(umask 077; mkdir -p "$STATE" && mktemp -d "$STATE/task.XXXXXXXX")"
J="$JDIR/journal.jsonl"
~~~

Confira sucesso e caminho privado fora do worktree antes de init. Não sobrescreva journals anteriores; preserve logs e referências/pareceres pertinentes junto ao journal, sem segredos. Não faça upload, commit, descarte ou cópia de credenciais automaticamente. Registre caminho e alvo no artefato canônico; não dependa da memória da sessão.

~~~sh
python3 "$S" init "$J" --observe-writes --review-verdicts --red-evidence --criterion-evidence --reference-evidence --target-evidence --attempt-evidence --tool-evidence --criterion CA1:new --criterion CA2:environment --ref "mensagem real com CA/plano"
# Somente se houver geração/importação:
python3 "$S" read "$J" --name scaffolds --ref "preparação de scaffold"
python3 "$S" prepare "$J" --ref "geração em staging" -- docker run ...
~~~

Para ambiente escrito à mão, após conferir os arquivos reais e antes da primeira prova de CA, a sequência pode ser (adapte IDs, caminhos e comandos):

~~~sh
python3 "$S" change "$J" --ca CA2 --environment yes --material no --path Dockerfile --path docker-compose.yml --ref "ambiente inicial escrito e conferido"
python3 "$S" prepare "$J" --ref "build inicial" -- docker compose build
python3 "$S" prepare "$J" --ref "dependências iniciais" -- docker compose run --rm app composer install
# Se composer.lock foi criado, confira o delta antes de registrar:
python3 "$S" change "$J" --ca CA2 --environment yes --material no --path composer.lock --ref "lockfile gerado e conferido"
~~~

Em novos journals com --criterion-evidence e CA de ambiente, o metadado interno environment_prepare mantém a preparação inicial aberta após change explícito exclusivamente ambiental, independentemente de material yes/no. Não muda a restrição de scaffold nem autoriza alteração de comportamento antes de Red. Change funcional/misto, change material/de ambiente sem CA ou primeira evidência de CA encerra essa preparação; o verificador distingue ordem de sucesso. Journals anteriores preservam a ordem anterior, sem alterar cabeçalho ou fabricar recibos. Report e report --resume expõem preparation.status (captured/not-recorded), recibos associados e modo; nenhum status prova que todos os comandos foram capturados ou que faltaram comandos. Se comando necessário for rejeitado, cite a mensagem real, investigue a causa sem afirmar hipótese como fato, preserve a tentativa e encaminhe pendência/alternativa autorizada. Não use shell direto, run/event ou scaffold fictício para contornar a rejeição.

Exemplos ilustrativos: substitua comandos e referências pelos reais. Critérios new, regression, manual e environment (modo --criterion-evidence). Em novo journal de execução, use `--observe-writes`: ele registra hashes iniciais dos arquivos rastreados e não ignorados. Cada `test-write` e `change` exige `--path caminho/relativo` (repita por arquivo realmente alterado); bytes iguais ao último checkpoint ou teste inexistente são recusados. Declare somente arquivos pertinentes e realmente alterados, não documentação alheia para satisfazer o teste. No modo --target-evidence, scaffold exige --path de cada delta real; em journals anteriores atualiza o checkpoint inicial. Journals anteriores continuam legíveis, sem observação retroativa. Use subcomandos tipados abaixo, um comando real por chamada. Não agrupe comandos em variável de shell nem use pipeline que mascare falha. Use argv literal, argumentos entre aspas e caminhos absolutos; funciona em Bash/Zsh. Para executar em outro diretório, use subshell `(cd "$DIR" && python3 "$S" ...)` ou opção nativa do comando. Nunca execute runtime da aplicação no host.

| Ação | Registro |
|---|---|
| prepare | Cada comando real de preparação inicial (gerador, importação, install, build, key); sucesso associado imediatamente; ambiente manual não exige scaffold |
| scaffold | event com environment booleano após importação/preparação; sem comportamento de produto |
| tdd | event com invocação real e seams confirmados; tdd-manual exige authorization prévia |
| test-write | event com ids automatizáveis após escrever/alterar teste, antes de Red; não é change |
| red | comando focalizado, um CA por Red no modo --criterion-evidence; selecione o teste que comprova a falha |
| change | event com ids afetados, material e environment booleanos, após implementação/delta e antes dos testes |
| green | comando focalizado, --ca CA1,CA3, primeira comprovação de cada CA ou fechamento de fatia aberta por novo Red |
| regression | comando com --ca IDs já verdes ou critérios de regressão; nunca substitui primeiro Red/Green |
| preflight | verificações determinísticas aplicáveis antes da revisão, sem substituir testes ou revisão |
| environment-check | comando tipado com --ca de ambiente, sucesso real antes da revisão; repita se afetado por mudança |
| manual | event com id e prova real, antes de verify |

~~~sh
python3 "$S" red "$J" --ca CA1 --failure-kind functional --expect-failure "nome do teste: falha esperada específica" --ref "falha esperada: rota ausente" -- docker compose run --rm app php artisan test --filter=HelloTest
# Após implementar e registrar change:
python3 "$S" green "$J" --ca CA1 --ref "teste do contrato" -- docker compose run --rm app php artisan test --filter=HelloTest
~~~

No fluxo normal, prefira declarações tipadas; `event "$J"` com JSON stdin continua disponível para compatibilidade e exceções (`tdd-manual`, `review-manual`). As declarações não executam a ação que registram. Consulte `python3 "$S" <ação> --help` em caso de dúvida, sem ler o código do verificador. **Não encadeie uma declaração de test-write/change com uma edição ainda não conferida.** Depois de cada escrita, confirme o delta real do arquivo (diff ou leitura focalizada do trecho), incluindo a existência do teste previsto, antes de declarar. Exit 0 de uma substituição não prova que houve alteração. Se o delta não ocorreu, não registre a ação; corrija ou mantenha pendente. Se já houver declaração inexata, preserve o journal original e registre a discrepância; não alegue G4 confiável até revalidar a evidência afetada. Não confunda o plano aprovado com o plano efetivamente apresentado.

Exemplos após a ação real:

~~~sh
python3 "$S" scaffold "$J" --environment yes --path Dockerfile --path docker-compose.yml --ref "importação conferida (exemplo de caminhos)"
python3 "$S" tdd "$J" --ref "invocação e seams confirmados"
python3 "$S" test-write "$J" --ca CA1 --path tests/Feature/HelloTest.php --ref "testes escritos"
python3 "$S" change "$J" --ca CA1 --path routes/api.php --material yes --environment no --ref "delta implementado após Red"
python3 "$S" manual "$J" --ca CA2 --ref "prova manual real (se CA2 constar no plano)"
python3 "$S" red-reject "$J" --ca CA1 --ref "motivo real da tentativa rejeitada"
~~~

Os exemplos são independentes; não execute red-reject em ciclo válido. Para change sem CA, omita --ca somente quando legítimo; as mesmas validações do schema 3 continuam aplicáveis. `review-start`, `handoff` e `read` também aceitam `--ref` (read exige `--name`). Recupere a referência com read --name scaffolds/revisao/verificacao antes da etapa correspondente; no modo --reference-evidence consuma a própria saída, sem leitura duplicada. Transições inválidas são rejeitadas antes de aceitar evento ou executar comando tipado. Não declare exit/receipts/target. O executor registra argv, cwd, horários, duração, exit, log privado e associação; Red exige exit 1–125, mas confira motivo e cobertura no log (uma falha de status não prova por si só outro critério). Não associe CA sem prova; agrupe critérios inseparáveis no plano quando apropriado. Se falha não for a esperada, registre event red-reject com ids e motivo real antes de implementar; repita Red válido. Não fabrique falha. Green/regression exigem exit 0. Falha tipada preserva log e sucessos anteriores, não satisfaz a etapa; repita com mesmos --ref/--ca (referência estável à finalidade) após corrigir. Tentativa final falha não pode ser mascarada por outro comando bem-sucedido. Comando interrompido mantém pendência; não edite o journal. `run` + `event`/ `discard` continuam para diagnóstico/compatibilidade, não são fluxo normal. Rejeições privadas em rejections.jsonl. Confira saída real, leia log completo se necessário.

### Tentativas e rejeições observadas (C9)

Use --attempt-evidence nos novos journals, junto a --criterion-evidence. O modo vincula retentativa tipada da mesma finalidade (--ref/--ca/tipo) à última tentativa descartada. Mantém argv e marcador pré-declarados, ou exige --changed-reason antes de executar caso mudem. Declare a causa real e por que a nova execução comprova a mesma finalidade. Não transforme falha antiga em Red aceito só mudando marcador: execute novamente e confronte log, alvo, ordem e asserção. Não relaxe validação obrigatória; preflight estrito autoimposto só pode ser substituído com justificativa explícita e escopo equivalente ao requisito. Mudança material de contrato volta ao workflow. Mesma assinatura não requer justificativa extra. O journal preserva argv, marcador e motivo privados no start; report.attempts lista descartes (recibo, tipo, CA, exit) e retentativas vinculadas, campos alterados e presença do motivo, sem textos livres. Não prova equivalência semântica ou honestidade.

Report e report --resume leem o diagnóstico auxiliar rejections.jsonl (best-effort, não recibos), exibem índices, ações, recibo quando conhecido, status e hash; check sinaliza diagnóstico registrado/indisponível. Antes do handoff, confira rejeições, descartes, preparação e retentativas com o plano. Reconheça resoluções e limites no mesmo resumo de quatro campos e use handoff --ack-rejections SHA-256 de report.rejections.snapshot.sha256 quando houver entradas. Sem entradas, use handoff normal. Se o diagnóstico mudar antes de close, reabra com motivo, confira e atualize o resumo. Rejeição não é automaticamente defeito ou falha funcional. Ausência de diagnóstico não prova ausência de rejeições/comandos fora do journal; não apague diagnóstico para fechar. Histórico encerrado não é invalidado por diagnóstico posterior ou indisponível; report distingue snapshot reconhecido do estado atual. Não migre journals existentes: mantêm política anterior, novas visões apenas diagnósticas. Não exponha razões, logs ou argv em relatórios compartilhados.

## Fatias sucessivas do mesmo CA

### Evidência de ambiente, sem Red artificial

Classifique no plano antes do init: new para comportamento novo, regression para comportamento existente, environment para requisito operacional verificável (por exemplo, suíte executada em Docker), manual para inspeção/documentação ou prova não automatizável. Não invente um comportamento de produto ou teste de higiene de build para tornar ambiente um CA:new. O modo --criterion-evidence exige --red-evidence e preserva o modo de journals anteriores.

Após scaffold/preparação ou mudança de ambiente autorizada, execute o comando real que demonstra o CA:

```bash
python3 "$S" environment-check "$J" --ca CA2 --ref "suíte no container conforme plano" -- docker compose run --rm app php artisan test
```

O comando exige sucesso capturado no alvo estável e CA de ambiente; não exige Red nem tdd. Não substitui Red/Green funcional, bootstrap limpo após revisão ou verify final. Alteração de ambiente invalida evidência de ambiente; mudança que cite o CA de ambiente ou material sem IDs também exige repetir a prova. Se a prova já ocorreu fora do journal, não declare recibo retroativo. Use a execução real pertinente, sem repetir comandos só para fabricar falhas. Se a classificação já registrada não corresponder ao plano, preserve o journal, reporte a divergência e solicite revalidação/alternativa autorizada; não invente testes para fechar G4. Exit 0 demonstra execução capturada, não semântica do requisito nem isolamento Docker.

### Red focalizado (v0.7.21)

Em novos journals use também `--red-evidence --criterion-evidence`. Um Red tipado comprova somente um CA: filtre o teste correspondente e use o marcador pertinente. Green/regression podem agrupar CA efetivamente cobertos. Journals anteriores mantêm seu contrato, sem reclassificação retroativa. Antes de executar cada Red, declare `--failure-kind functional|bootstrap` e `--expect-failure` com trecho literal específico esperado do teste e motivo (8–512 caracteres, uma linha, sem segredos). Escolha pelo contrato e formato do teste, nunca copiando uma falha arbitrária depois da execução. Se um comportamento novo realmente exige uma falha de bootstrap como parte do contrato, identifique o CA novo no plano e passe `--bootstrap-ca ID` no init (repetível); não use para simples requisito de execução em ambiente. Não marque CA de HTTP, autorização ou regras de negócio como bootstrap só porque o ambiente ainda não inicializa. Separe CA quando os motivos não são inseparáveis. Falha de configuração, dependência ou inicialização em teste funcional não prova a asserção: investigue com run/discard e obtenha o Red esperado; se necessário, retorne ao workflow para ajustar plano/CA, sem reconstruir journal.

O verificador associa marcador, classificação, recibo e fingerprint ao comando tipado, exige exit 1–125 e busca literal no log capturado, inclusive no replay histórico. Ausência de marcador, comando instável ou Red que nasceu verde é tentativa não comprovada (exit 2 do verificador; exit original permanece no recibo); repita com mesma referência/CA quando a falha for resolvida. Se nasceu verde, siga red-reject. Não use run/event para contornar. `report.tdd` informa histórico de Reds registrados, tipos, recibos, alvos e contagem de rejeições, sem copiar os marcadores. Um marcador encontrado não comprova que uma asserção foi alcançada, que todos os CA falharam pelo motivo alegado ou que a declaração é honesta; revisores e workflow devem conferir o log e o teste. Evite padrões genéricos como mensagens de resumo do runner. Journals anteriores mantêm o modo original e não recebem marcadores retroativos.

O primeiro ciclo Red → change → Green é obrigatório para CA `new`. Depois do Green, cada fatia com comportamento ainda ausente repete: test-write → red → change → green, com `--ref` distinto dos ciclos anteriores do CA.

- Novo Red exige Green ou regressão do CA sem nenhum change depois, seguido de test-write. Change que cite o CA, ou change sem ids com `material` ou `environment` verdadeiro, invalida o Green: rode `regression` antes de abrir a fatia. Change sem ids, não material e sem ambiente, não invalida.
- Com ciclo reaberto, change material ou de ambiente sem ids é recusado; identifique os CA.
- Ciclo aberto bloqueia revisão e handoff. Regressão, `run`/`discard` e evidência manual não o fecham.
- `red-reject` (event com ids e `ref` = motivo real) descarta uma tentativa por vez, antes do change: primeiro a que nasceu verde, se houver; senão o Red aceito mais recente. Os demais Reds permanecem, e o ciclo só fecha quando não resta Red aceito. O registro original é preservado e não conta como Red nem Green.
- Red tipado que nasce verde fica pendente: registre `red-reject` com o motivo e exatamente os CA do comando, antes de implementar. Se não restar Red aceito no ciclo, registre depois a `regression`. No primeiro ciclo isso não dispensa o Red: se o comportamento já existe, o CA foi classificado errado, e o workflow decide.
- Teste de comportamento existente é `regression`. Sondagem, diagnóstico e controle negativo (proteção desativada de propósito) usam `run` + `discard`, nunca `red`.

A observação de escrita confere diferenças de conteúdo nos caminhos declarados entre checkpoints; não intercepta a ferramenta, não prova momento exato, função do arquivo, causalidade ou cobertura semântica, e não detecta alterações transitórias/revertidas. No journal observado, não use JSON legado para test-write/change. O journal não detecta código removido para fabricar falha; revisores e workflow conferem o motivo de cada Red no log. Journals com mais de um ciclo, ou com `red-reject` de Red nascido verde, exigem este verificador ou posterior.

Limitações: depois de um `red-reject` é preciso novo test-write; a distinção entre `--ref` é textual e separada por Red e Green; um Red que falhou ao executar (exit 126 ou superior) só se resolve repetindo o mesmo `--ref/--ca` com falha válida.

## Integridade do ferramental instalado (M-02)

Use --tool-evidence com --reference-evidence nos novos journals. O init registra SHA-256 dos bytes dos sete arquivos distribuídos da skill sdd-implement: SKILL.md, check-execution.py, quatro referências e template de PR. O manifesto usa caminhos relativos à própria skill, inclusive se instalada em diretório ignorado pelo Git ou fora do projeto; não muda o fingerprint da aplicação. Confere arquivos regulares e estáveis, sem redirecionamentos internos. Cada operação que escreve/executa no journal exige igualdade com o manifesto; o comando tipado também a confere antes de associar o resultado, e close ATENDIDO vincula o hash do manifesto. Referência recuperada deve coincidir com a entrada do init e seus bytes arquivados. Não exclua ferramentas do inventário de aplicação quando nele estiverem.

Report e --resume expõem tool_integrity (match, mismatch, unavailable, not-recorded), hash do manifesto, contagem e nomes relativos divergentes quando disponíveis. TOOL_INTEGRITY_PENDING indica impedimento atual. Check atual e close não passam com divergência. Preserve journal, arquivos e configuração; investigue e restaure bytes legítimos da versão compatível somente com autorização ou encaminhe nova validação pelo workflow. Não edite o manifesto, substitua a baseline ou faça downgrade automático. Troca de agente com cópia byte a byte equivalente é possível; não exige caminho absoluto igual. Check histórico usa o manifesto e snapshot de fechamento registrados e valida arquivos de referência arquivados, sem exigir a instalação original; report histórico diz historical-not-checked, não confirma a instalação atual. Journals sem metadado continuam legíveis, sem acrescentar prova retrospectiva. Este controle é focalizado na skill de implementação, não cobre todas as skills ignoradas, runtime carregado, autoria, dependências, permissões, mutações transitórias ou falsificação por quem controla verificador/journal. Não é raiz externa de confiança. Compare as origens e versões reais conforme doctor e auditoria.

## Revisão e encerramento

Antes de cada rodada, confira revisao recuperada pelo read do journal (reutilize se já disponível e inalterada), registre review-start e invoque efetivamente code-review conforme contrato instalado. Journals novos com ambas as opções do init ativam automaticamente a cadeia causal. Em --target-evidence, o primeiro review-start compara o snapshot com baseline do init e deltas declarados (inclusive scaffold); não aceita redefinir baseline. Journals anteriores mantêm o primeiro checkpoint de revisão histórico. Nenhum modo intercepta escritas. Em toda mudança de alvo após esse ponto, registre todos os caminhos alterados em change/test-write no momento da escrita, incluindo documentos pertinentes, e execute Green/regression, environment-check ou evidência manual dos CA afetados depois da última escrita, no alvo final estável. Sem IDs em change, revalide todos os CA. O novo review-start recusa delta sem registro, snapshot divergente ou evidência de CA de outro fingerprint. Para recomeçar revisão interrompida sem mudar o alvo, não é exigido delta fictício. Red/Green/regression capturam fingerprint antes/depois do comando; report expõe o alvo da última evidência de cada CA. Fatias anteriores podem ter alvos diferentes; isso não comprova semanticamente o teste nem substitui verify final. No modo de alvo, o delta inclui bit executável, mas outras permissões, symlinks, arquivos ignorados e mudanças transitórias não são integralmente representáveis; não contorne a recusa, use alternativa autorizada quando necessária. Journals anteriores preservam o modo original sem reconstrução. Aguarde ambos os pareceres sem editar. Se houver correção, registre change/test-write, regressão e novo review-start; reinvoque a skill, não prompts livres. Em novos journals, `--review-verdicts` exige os dois retornos originais com um único veredito final do próprio revisor (`SDD-REVIEW: PASS` ou `SDD-REVIEW: BLOCKED`). Registre toda rodada, inclusive bloqueante, antes de qualquer correção. O comando tipado deriva o resultado dos arquivos, não de uma declaração do executor:
 
~~~sh
python3 "$S" review-result "$J" --standards "referência real Standards" --spec "referência real Spec" --standards-file /caminho/privado/standards.md --spec-file /caminho/privado/spec.md --ref "conferência dos retornos originais"
~~~

Saída 0: ambos PASS; 1: rodada BLOCKED registrada (não permite verify/handoff/close ATENDIDO); 2: entrada inválida, inclusive veredito ausente, ambíguo ou arquivos iguais. Não altere arquivos/pareceres para obter PASS. Corrija achados, registre o delta, rode regressão pertinente e inicie nova revisão com ambos os eixos. O histórico bloqueante permanece. Arquivos de entrada devem ser UTF-8 não vazio, até 2 MiB, sem symlink; o executor arquiva bytes em review-<sha256>.txt (0600), valida hashes e deriva vereditos no replay atual/histórico. Se texto original não estiver disponível ou contradizer veredito, mantenha pendência e solicite parecer válido, ou alternativa manual explicitamente autorizada. Não copie segredos nem publique arquivos.

Se uma rodada for interrompida (cota, falha do provedor, cancelamento, modo indisponível ou retorno inválido), preserve os retornos originais disponíveis, inclusive texto parcial sem veredito, e registre antes de corrigir ou reiniciar: `python3 "$S" review-interrupted "$J" --reason provider-limit --ref "referência real à falha, sem segredos" --spec-file "$SPEC"`. Use apenas os arquivos efetivamente recebidos; ambos são opcionais, nenhum retorno também é registrável. Motivos: provider-limit, provider-error, cancelled, unsupported-mode, invalid-return, other. Exit 1 = interrupção registrada, G4 pendente; exit 2 = entrada inválida. No modo causal, o verificador recusa novo review-start e registros de escrita com rodada anterior aberta; registre o resultado real ou review-interrupted primeiro. Esse bloqueio se aplica a novos eventos, não reescreve histórico nem intercepta edições externas. O comando encerra a rodada sem aprovação, guarda hashes privados e distingue alvo de início do alvo observado na interrupção; não vincula semanticamente o texto ao alvo se houve mudança. `report` apresenta review.interruptions (motivo, eixos arquivados/ausentes e alvos, sem texto ou referência privada) e review.open_target. Retome somente a revisão: nova rodada completa com ambos os eixos, mesmo no mesmo alvo, sem reciclar PASS parcial ou inventar delta. Se o alvo mudou, aplique a cadeia causal. Não repita chamada à instância com limite conhecido sem mudança de disponibilidade; use provedor autorizado compatível ou alternativa humana explicitamente autorizada. Não execute comandos ou revisão apenas para preencher o histórico.

Journals anteriores sem --review-verdicts mantêm review-pass com referências e arquivos opcionais; não reclassifique histórico nem use modo legado para contornar o controle em novas execuções. A alternativa review-manual exige autorização prévia e limitações reais. O verificador confere vereditos fornecidos, não autentica subagentes, não interpreta o mérito do texto e não impede falsificação por quem controla arquivos/journal. Sincronize documentos antes da revisão final; no handoff, preserve achados bloqueantes, correções e novo parecer.

Após revisão, recupere verificacao com read do journal. Capture cada passo da cópia limpa com bootstrap, cada verificação final com verify, ambos com --ref estável e argv após --. Registre evidência manual antes de verify, após obter a prova (por exemplo, bootstrap). Apenas red/green/regression/environment-check aceitam --ca entre os comandos capturados; bootstrap/verify/preflight/prepare não aceitam. Consulte `python3 "$S" verify --help` se necessário. Exemplo de sintaxe: `python3 "$S" verify "$J" --ref "suíte final" -- docker compose run --rm app php artisan test`. Execute asserções HTTP reais; up/stop isolados não comprovam resposta. Se uma chamada for rejeitada antes de executar, corrija a sintaxe e repita a sequência necessária, sem alegar prova da tentativa incompleta. Se bootstrap falhar, repita a tentativa limpa completa; não use cleanup para mascarar falha. Confirme cobertura completa, não apenas exit 0. ### Referências recuperadas e resumo fiel (C9)

Use --reference-evidence em novos journals. O comando read --name recupera o arquivo instalado correspondente ao nome permitido, exibe seu conteúdo e arquiva os bytes sob reference-<sha256>.txt (0600) no diretório privado do journal. A entrada guarda o hash, que o replay confere inclusive no histórico. Não declare leitura por event genérico; ele não recupera arquivo. Se faltar arquivo ou a saída estiver truncada, resolva a pendência e confira o conteúdo completo, sem inventar leitura. Use uma chamada no lugar de ler e depois declarar. Não releia por rotina referências já obtidas e inalteradas, respeitando a fase (verificacao depois de cada revisão). Journals anteriores continuam com modo declarado, não retropreencha hashes. O relatório reference_access distingue captured-bytes de declared e a fase vigente; não comprova atenção, compreensão, invocação ou cumprimento do contrato. Uma cópia arquivada não comprova a origem upstream da skill.

Antes do handoff, derive os fatos mecânicos de report e confronte os recibos e retornos reais. Em Light, use o próprio resumo no chat, não crie documento extra. Inclua quatro campos curtos:

- **Escopo e resultado:** IDs, evidências e recibos por CA; diferencie comportamento novo, regressão, ambiente e manual. Não atribua Red funcional a erro de ambiente.
- **Revisão e verificação:** alvos, rodadas (inclusive bloqueadas/interrompidas), bootstrap/verify com exit e recibos (report.verification); confira se o teste efetivamente demonstra o CA. Não atribua ao próprio trabalho artefatos preexistentes, resultados externos ou limpeza não executada.
- **Limites e exceções:** origem/revisão não confirmada, autorização de alternativa, tracker/spec/baseline ausente, execução parcial/cache e demais limitações pertinentes; cite sugestões relevantes não aplicadas, com motivo. Se parecer foi retranscrito, declare-o; não diga igualdade byte a byte sem prova.
- **Decisão e entrega:** estado registrado do G4 e pendências/autorizações Git. Antes de close, não anuncie G4 atendido. Após close, confira report/check e confronte o resumo final; corrija afirmação inexata, não reescreva a evidência original.

Conferência de afirmações materiais (M-07), no próprio campo pertinente:

| Afirmação | Fonte mínima e tratamento fiel |
|---|---|
| Cobertura de requisito/contrato ou seam | Teste real, cenário/asserção, código pertinente e recibo; grep de log não é inspeção do código. Caso documentado não exercitado não tem cobertura integral. |
| Cache/pull a frio | Log completo pertinente (etapas FROM/CACHED, pull/download quando observados) e estado anterior quando necessário. Etapa de build executada não prova imagens-base novas. Tail parcial ou estado inicial ausente = NÃO VERIFICADO para pull a frio; não force execução só para obter esse dado. |
| Causa de rejeição | Mensagem real em rejections.jsonl e recibo quando houver; se causa interna não demonstrada, cite a mensagem e identifique hipótese como hipótese. Não leia código do verificador por rotina; encaminhe suspeita à auditoria. |
| Red retentado | Recibos anterior/novo, marcador e argv reais; diga se a escolha veio de log anterior, formato ou teste. Não atribua predeclaração à primeira tentativa se ocorreu depois. |
| Parecer e sugestão | Eixo, rodada, achado e disposição efetiva; não generalize nota de Spec para ambos. Se retranscrito, indique limite de origem/integralidade. |
| Ações e contagens | Eventos, recibos e ferramentas efetivamente observados; não transforme exit 0, previsão ou consulta parcial em ação realizada. |

Se faltar prova de requisito, aplique a rota de teste/regressão e revisão focalizada de revisao.md, ou mantenha G4 pendente. Não invente campos para fatos ausentes: use NÃO VERIFICADO, NÃO APLICÁVEL com motivo ou PENDENTE conforme o caso. Não reproduza logs completos, nem transforme este roteiro em novo gate mecânico.

Registre handoff com ref do resumo real e execute:

~~~sh
python3 "$S" check "$J"
python3 "$S" close "$J" ATENDIDO "referência à conferência real do workflow"
~~~

O implement entrega S/J, CA, logs, pareceres e limites; somente o workflow confere e decide close na mesma sessão. Se haverá atualização de status/evidência canônica após close, use a forma abaixo em vez do close simples. Check consistente não é aprovação. PENDENTE/BLOQUEADO com motivo registra decisão sem selar (exit 1). Se handoff precisar correção, use reopen "$J" "motivo". Sem evidência equivalente, não encerre. Alternativa manual excepcional: autorização explícita informada, conferência das provas e limitações pelo workflow; `close-manual "$J" --authorization "referência real da autorização" --ref "decisão fundamentada, provas e limites"` sela como manual, check permanece não zero. Não é aprovação automática nem cura ausência de evidência; se journal indisponível/interrompido, registre decisão no artefato canônico. Não recomende manual só para contornar erro operacional. Não solicite Git sem G4 atendido e autorização específica.

## Relatório derivado do journal

Use `python3 "$S" report "$J" --resume` para triagem compacta na retomada (sem --historical): deriva pendências, recibos sem associação, tentativa interrompida, CA sem evidência registrada, referências lidas, rodada aberta e comparação do alvo atual com revisão/entrega ou última rodada iniciada (inclusive bloqueada/interrompida) quando houver âncora. `target.changed: null` indica ausência de âncora, não prova de estabilidade. `pending_checks` orienta inspeção, não libera nenhuma etapa; dados de duração somam apenas resultados com duration_ms observado, sem estimar custo, tokens ou tempo de sessão. Exit e validação são os do report normal; a visão compacta não substitui pareceres originais, logs, aprovações ou relatório integral no encerramento. Não reconstrua evidências ao retomar. Use `python3 "$S" report "$J"` para obter um resumo JSON somente leitura após a execução ou na retomada; `--historical` consulta um fechamento anterior sem exigir o worktree original. O relatório usa o mesmo replay e as mesmas verificações de `check`, sem novos registros. Inclui estado mecânico de G4, última decisão registrada (não necessariamente vigente), critérios com evidência ainda válida no registro, referências numéricas dos comandos, contagem de eventos Green por CA, comandos capturados e estado da última revisão/arquivos de parecer. Saída 0: registro consistente no escopo consultado; 1: pendente ou encerramento manual; 2: journal/alvo inválido. `CONSISTENTE_SEM_CLOSE` não significa G4 aprovado. `ATENDIDO_HISTORICO` não prova o alvo atual. O contador de exits não zero inclui Reds esperados, não é quantidade de testes falhos. A evidência por CA é mecânica, não prova cobertura semântica; `green_events` conta eventos históricos, não testes distintos. O resumo não inclui argv, logs, referências textuais livres nem textos dos pareceres. Em modo reviewer-verdicts, review.rounds lista os vereditos de cada rodada e alvo, inclusive bloqueios resolvidos. `writes.mode` distingue `observed-content` de `declared`; `observed_events` conta eventos de escrita com delta encadeado, não provas semânticas nem todas as alterações do projeto. `review.report_files_present` indica arquivos vinculados com hashes conferidos, não pareceres integrais. `review.full_reports` é false quando ausentes e null (integralidade não comprovada) quando presentes; não interpretar arquivos arquivados como prova de origem ou completude. A candidata anterior usava true indevidamente. Mantenha-o privado e confira as evidências reais antes de compartilhar. Execute sem escritor concorrente. Não substitui a decisão do workflow, check de entrega nem autorização Git.

## Registro de entrega e histórico

Antes de close, indique a tarefa e os registros canônicos existentes que terão somente status/evidências atualizados. Exemplo Standard (Strict usa task.md individualizado; roadmap/backlog só quando existente e aplicável):

~~~sh
python3 "$S" close "$J" ATENDIDO "conferência real do workflow" --task F001-T002 --delivery-file docs/features/F001-categorias/tasks.md --delivery-file docs/roadmap.md
# Após close, atualize apenas status, caixas comprovadas e evidências da tarefa; status da feature somente se integrada e entregue.
# Confira o diff real contra o estado fechado, incluindo semântica e condição de entrega.
python3 "$S" record-delivery "$J" --ref "referência real à conferência do delta de entrega"
python3 "$S" check "$J"
~~~

O close guarda hashes dos registros existentes no alvo revisado; record-delivery reconstrói o fingerprint original em memória, exigindo os demais arquivos idênticos e formato canônico. Aceita apenas status da tarefa identificada, marcações dos seus CA sem mudar texto, conteúdo da seção existente de evidências e status da linha da feature no roadmap/backlog. Não exclui documentos do fingerprint. A conferência semântica do delta pelo workflow é obrigatória: texto em evidências não autoriza requisito, decisão, contrato, escopo ou mudança de outro dono. O comando não revisa código, não autoriza Git e não prova semântica. Se o delta não for suportado, não force normalização nem edite journal: preserve histórico e valide a mudança aplicável em nova execução, sem fabricar Red ou repetir etapas não afetadas. Em Light sem registro em arquivo, use close simples; não crie documento só para o journal.

Antes de commit/avanço, check atual deve corresponder ao alvo revisado ou ao último registro de entrega aceito. Após iniciar outra tarefa, mudanças legítimas tornam o alvo anterior diferente; não reabra automaticamente tarefa concluída por isso. Para auditoria de fechamento anterior (inclusive schema 3 sem snapshot e cópia privada com logs intactos):

~~~sh
python3 "$S" check "$J" --historical
~~~

Exige close ATENDIDO e replay consistente com logs; não exige o worktree original, não valida estado atual, não aceita close-manual ou handoff aberto. Não substitui check atual antes de entrega. Journals antigos não ganham snapshot retroativo: confira delta e baseline real com evidências preservadas, registre limites e valide o que falta antes de avançar. Não confunda registro histórico com aprovação de mudanças posteriores.

## Limites

Fingerprint SHA-256 dos caminhos, bytes e bit executável rastreados/não ignorados, incluindo ausência de rastreado. Com --target-evidence, exclui somente .DS_Store regular, não executável, não rastreado e sem redirecionamento; demais arquivos, inclusive instruções/skills, permanecem cobertos quando no inventário Git. review-start/review, comandos finais antes/depois, handoff/check/close exigem alvo idêntico. Não cobre ignorados, serviços externos ou mudanças transitórias revertidas. O manifesto selecionado da cópia isolada é evidência separada, não fingerprint integral do ambiente. Symlinks/submódulos/especiais não suportados. Qualquer mudança coberta antes de close exige revisão/verificação novamente; não ignore arquivos para passar. Após close, somente o registro controlado acima preserva o check atual sem nova revisão. Preserve evidências privadas além da sessão; consolide só evidência pertinente no registro canônico. O schema 3 continua legível; registros delivery novos exigem o verificador atualizado. Registre métricas observadas (horários, comandos/rejeições, tokens por eixo quando disponíveis), não estime ausentes. Modo JSON stdin legado é diagnóstico, não G4.

## Alvo desde init e bootstrap em cópia vinculada (F-08)

Use --target-evidence nos novos journals. O inventário de integridade não é a lista de entrega ou diff dos revisores: inclua no último apenas escopo aprovado e delta pertinente, sem omitir alterações alheias do inventário. Não exclua skills/configuração/instruções da proteção. A exceção automática é estreita (.DS_Store regular, não executável, não rastreado, sem symlinks); não apague nem edite .gitignore para obter PASS. O snapshot de escrita incorpora conteúdo e bit executável nesse modo. Registre todos os caminhos efetivamente alterados em scaffold, test-write ou change, sem checkpoint que absorva mudanças não declaradas. Review-start exige igualdade do snapshot com baseline e deltas desde init; em caso de divergência, investigue, preserve evidência e registre apenas ações realmente comprovadas, ou mantenha pendente/alternativa autorizada. Não reconstitua histórico. O verificador não prova momento, autoria, semântica ou alterações revertidas entre checkpoints.

Para bootstrap limpo aplicável, prepare cópia física isolada sem Git, dependências ou configuração local reaproveitada, fora do projeto e journal. Selecione todos os arquivos necessários e revisados, incluindo configurações/scripts/lockfiles pertinentes, e confira escopo sem omissões. No primeiro comando a cópia deve conter exatamente esses arquivos regulares, sem symlinks; repita a lista em cada passo, mantendo os arquivos selecionados intactos. Exemplo ilustrativo (adapte lista e serviço reais):

```bash
python3 "$S" bootstrap "$J" --clean-copy "$DIR" \
  --copy-path Dockerfile --copy-path docker-compose.yml \
  --copy-path composer.json --copy-path src/Calculator.php \
  --copy-path tests/CalculatorTest.php --ref "execução limpa da suíte" \
  -- docker compose run --rm --build app
```

O comando roda com cwd da cópia, não do worktree original. O manifesto selecionado (caminhos, conteúdo e bit executável) é comparado ao snapshot revisado antes e depois de cada comando; o fingerprint original continua estável. O primeiro comando verifica inventário exato da cópia; passos subsequentes podem produzir dependências/saídas, mas não alterar arquivos selecionados. Após tentativa falha, prepare novamente uma cópia limpa e repita a sequência conhecida desde o primeiro passo, com referências estáveis por finalidade. Em journals novos, o replay impede misturar cópias numa sequência e retomar diretamente no passo que falhou; exige repetir na ordem os passos já observados e o que falhou antes de verify. Não comprova a completude semântica dos passos previstos. Se plano material mudou, declare a limitação e encaminhe revalidação/alternativa autorizada. Journals candidatos anteriores sem esse metadado interno preservam o replay. Não use caminhos absolutos do projeto original, mounts ou serviços preexistentes para fingir isolamento. Se a primeira execução legítima modifica os próprios arquivos selecionados ou precisa de symlink/arquivo ignorado, esta prova não cobre o caso: declare a limitação e encaminhe alternativa autorizada, não omita arquivo necessário para contornar. Report.target_evidence.clean_copy_receipts vincula recibos, hash original e hash do manifesto selecionado, quantidade de arquivos e se era inventário inicial. Não prova que a seleção é completa, que o comando usa somente esses bytes, que Docker está isolado ou que não há cache/serviços externos. Journals anteriores mantêm scope original e bootstrap sem manifesto; não retropreencha evidência.
