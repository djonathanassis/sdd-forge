# Journal temporário de execução (MEL-050–063)

Leia antes de escrever código ou importar scaffold. Python 3.10+ é ferramenta da metodologia, não runtime da aplicação. Use o script instalado da própria skill (resolva seu caminho real, local ou global). Um journal por tarefa/mudança autorizada; um escritor, comandos sequenciais. Inicie na raiz Git; sem worktree Git ou fingerprint suportado, use somente alternativa manual explicitamente autorizada. Journal antigo é preservado, não migrado retroativamente. Não use no worktree nem versione. Não registre segredos em argumentos, referências ou logs; preserve logs privados e não os publique. O journal não intercepta ferramentas nem é inviolável; só comprova o que o executor capturou, e eventos de skill/decisão continuam declarados e devem ser conferidos na sessão.

## Iniciar e registrar

Após apresentar CA e plano, antes da primeira escrita, crie diretório exclusivo com mktemp -d. Defina S como caminho absoluto de scripts/check-execution.py da skill e J como caminho absoluto journal.jsonl nesse diretório. Exemplos (substitua referências pelos fatos reais, nunca use exemplos como evidência):

~~~sh
python3 "$S" init "$J" <<'JSON'
{"criteria":[{"id":"CA1","kind":"new"}],"ref":"mensagem real com CA/plano"}
JSON
python3 "$S" event "$J" <<'JSON'
{"kind":"read","name":"scaffolds","ref":"leitura real da referência"}
JSON
~~~

Tipos de critério: new, regression, manual. Registre cada evento imediatamente após o fato, antes da etapa seguinte, não em lote no final. O init registra o plano. Para scaffold registre environment booleano; para tdd registre confirmação dos seams e invocação; tdd-manual exige authorization prévia. Para change registre ids afetados, material e environment booleanos; registre cada delta antes de testar/revisar. Não trate código de produto como scaffold. Para manual registre id e prova real. Para read use name scaffolds/revisao/verificacao após ler a referência, antes da etapa correspondente. Não invente referências.

## Capturar comandos

Execute comandos de preparação inicial, Red/Green, regressão, bootstrap limpo e verificação final pelo wrapper, não por execução avulsa seguida de relato. Use argv real, sem shell externo implícito:

~~~sh
python3 "$S" run "$J" -- docker compose run --rm app php artisan test
~~~

O wrapper registra comando, cwd, início, exit real e log privado com hash; retorna o exit real. A saída no terminal é limitada à cauda do log; leia o log privado completo se a evidência relevante não estiver visível. Leia o resultado e associe imediatamente com event via stdin, por exemplo {"kind":"red","id":"CA1","ref":"falha esperada observada no log do comando 1"}. Red exige falha esperada, não erro de ambiente. Green usa kind green e id apenas na primeira comprovação; para suíte posterior use {"kind":"regression","ids":["CA1"],"ref":"testes reais e cobertura observada"}. Para critério existente, regression também pode ser a primeira evidência verde. Nunca use Green só para consumir comando. Para comandos de staging/instalação/build/key:generate iniciais, associe grupos bem-sucedidos a prepare, antes de comportamento; registre scaffold/change imediatamente após importação ou alteração, sem agrupar retrospectivamente. Não forneça exit/receipts: são derivados dos comandos pendentes. Red/Green consomem um comando; prepare/regression/bootstrap/verify consomem o grupo pendente, todos com sucesso. Execute passos separadamente; cleanup não mascara falha. Leia verificacao antes dos comandos finais e registre read antes de executá-los. Para HTTP, use asserções reais de status e corpo. Se uma tentativa falhar ou perder validade, registre discard com motivo e repita a tentativa completa; descarte não é evidência de sucesso. Rejeições ficam em rejections.jsonl (ação, motivo de validação, classe de erro e horário, sem copiar argumentos); preserve também a saída real. Entradas aceitas têm horário UTC. Comando interrompido sem resultado mantém pendência, não edite o journal. Use check para diagnóstico de pendências.

## Revisão e handoff

Leia revisao antes da revisão. Antes de cada invocação real de code-review, registre event {"kind":"review-start","ref":"alvo e invocação a iniciar"}; aguarde ambos os pareceres sem editar o alvo. Se houver achado que exija correção, não registre review sem bloqueio: corrija, registre change, execute regression e abra novo review-start antes de reinvocar a skill. Evento review: axes ["Standards","Spec"], reports {"Standards":"referência real","Spec":"referência real distinta"}, blocking false e ref com alvo final e resumo; review-manual exige authorization anterior e limitações. Registre change após correções materiais, repita testes afetados e reinvoque code-review para o delta. Não marque revisão com bloqueios. Registre bootstrap após última mudança de ambiente e verify após revisão, bootstrap, critérios e sincronização. Registre manual antes de iniciar verify; não consuma comandos finais para liberar evento manual. Sincronize documentos do alvo antes da revisão final; mudanças posteriores em arquivos cobertos exigem novo review-start, revisão e verificação.

Prepare resumo por CA, comandos/logs, pareceres e limitações. Registre event {"kind":"handoff","ref":"resumo real preparado para o workflow"} e execute:

~~~sh
python3 "$S" check "$J"
~~~

Entregue imediatamente caminho absoluto de S/J, resumo e resultado ao sdd-workflow, que assume o controle na mesma sessão. O workflow confronta referências, alvo e resultados reais, executa check e registra decisão com:

~~~sh
python3 "$S" close "$J" ATENDIDO "referência à conferência real do workflow"
~~~

Use PENDENTE ou BLOQUEADO com motivo se não puder concluir (exit 1, estado informado no chat sem selar o journal); não autorize Git. ATENDIDO exige journal consistente e conferência humana/agente conforme política, não é aprovação automática do script. Se o workflow encontrar problema após handoff, use reopen "$J" "motivo real", corrija somente o necessário e emita novo handoff; não apague histórico. Após close ATENDIDO, journal não aceita novos eventos. Preserve temporários até a conferência e eventual retomada; depois consolide apenas evidências pertinentes no registro canônico (chat no Light), descarte somente temporários próprios comprovadamente descartáveis. Sem journal contemporâneo, não reconstrua eventos; mantenha G4 pendente ou use alternativa manual explicitamente autorizada e evidência equivalente. Modo legado stdin é diagnóstico, não satisfaz G4.

## Alvo e limites do fingerprint

O journal schema 2 calcula SHA-256 dos caminhos, bytes e bit executável de arquivos rastreados e não ignorados ainda não rastreados, incluindo ausência de arquivo rastreado. Não recebe hash do agente. review-start e review devem corresponder; cada comando de bootstrap/verify captura o alvo antes e depois, e handoff/check/close exigem a mesma versão. Mudança mesmo não declarada invalida o encerramento. O alvo é conservador: inclui documentação e alterações alheias; não ignore arquivos para passar no controle. Scaffold de ambiente exige prepare capturado; review-start exige evidência automatizada dos critérios afetados. Após close, atualização de status/evidência prevista é registro posterior à decisão histórica; check sobre worktree alterado não confirma o alvo antigo. Confira delta de registro antes de Git; qualquer outra alteração exige revalidar G4. Symlinks, submódulos, arquivos especiais ou worktree não Git exigem alternativa manual autorizada. O fingerprint não cobre dependências/arquivos ignorados, serviços externos, conteúdo da cópia isolada nem mudanças transitórias revertidas; confirme a origem da cópia e o escopo real, não alegue prova de revisão independente. Não altere o worktree durante revisão/verificação. Registre horários, contagem de comandos/rejeições e tokens/tempo reportados pela interface quando disponíveis; não estime tokens ausentes nem crie relatório permanente por padrão.
