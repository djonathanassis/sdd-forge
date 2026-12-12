# Journal temporário de execução (schema 3)

Leia antes da primeira escrita/scaffold. Python 3.10+ da metodologia, não runtime da aplicação. Um journal por tarefa, um escritor, fora do worktree em diretório privado `mktemp -d`. Inicie na raiz Git após apresentar CA/plano. Resolva S (caminho absoluto de scripts/check-execution.py da skill instalada) e J (caminho absoluto journal.jsonl). Preserve journals anteriores, não migre nem reconstrua evidências. Não registre segredos. Sem Git/alvo suportado, alternativa manual autorizada. O journal não intercepta ferramentas nem comprova independência.

## Fluxo normal

~~~sh
python3 "$S" init "$J" <<'JSON'
{"criteria":[{"id":"CA1","kind":"new"},{"id":"CA3","kind":"new"}],"ref":"mensagem real com CA/plano"}
JSON
python3 "$S" event "$J" <<'JSON'
{"kind":"read","name":"scaffolds","ref":"leitura real"}
JSON
python3 "$S" prepare "$J" --ref "geração em staging" -- docker run ...
~~~

Exemplos ilustrativos: substitua comandos e referências pelos reais. Critérios new, regression, manual. Use subcomandos tipados abaixo, um comando real por chamada. Não agrupe comandos em variável de shell nem use pipeline que mascare falha. Use argv literal, argumentos entre aspas e caminhos absolutos; funciona em Bash/Zsh. Para executar em outro diretório, use subshell `(cd "$DIR" && python3 "$S" ...)` ou opção nativa do comando. Nunca execute runtime da aplicação no host.

| Ação | Registro |
|---|---|
| prepare | Cada comando de preparação (gerador, importação, install, build, key); sucesso associado imediatamente |
| scaffold | event com environment booleano após importação/preparação; sem comportamento de produto |
| tdd | event com invocação real e seams confirmados; tdd-manual exige authorization prévia |
| test-write | event com ids automatizáveis após escrever/alterar teste, antes de Red; não é change |
| red | comando focalizado, --ca CA1,CA3 se o mesmo teste realmente comprovar a falha esperada de ambos |
| change | event com ids afetados, material e environment booleanos, após implementação/delta e antes dos testes |
| green | comando focalizado, --ca CA1,CA3, somente primeira comprovação de cada CA |
| regression | comando com --ca IDs já verdes ou critérios de regressão; nunca substitui primeiro Red/Green |
| preflight | verificações determinísticas aplicáveis antes da revisão, sem substituir testes ou revisão |
| manual | event com id e prova real, antes de verify |

~~~sh
python3 "$S" red "$J" --ca CA1,CA3 --ref "falha esperada: rota ausente" -- docker compose run --rm app php artisan test --filter=HelloTest
# Após implementar e registrar change:
python3 "$S" green "$J" --ca CA1,CA3 --ref "teste do contrato" -- docker compose run --rm app php artisan test --filter=HelloTest
~~~

Eventos sem comando usam `event "$J"` com JSON stdin: kind, ref real e campos da tabela. Leia e registre read com name scaffolds/revisao/verificacao antes da etapa correspondente. Transições inválidas são rejeitadas antes de aceitar evento ou executar comando tipado. Não declare exit/receipts/target. O executor registra argv, cwd, horários, duração, exit, log privado e associação; Red exige exit 1–125, mas confira motivo e cobertura no log (uma falha de status não prova por si só outro critério). Não associe CA sem prova; agrupe critérios inseparáveis no plano quando apropriado. Se falha não for a esperada, registre event red-reject com ids e motivo real antes de implementar; repita Red válido. Não fabrique falha. Green/regression exigem exit 0. Falha tipada preserva log e sucessos anteriores, não satisfaz a etapa; repita com mesmos --ref/--ca (referência estável à finalidade) após corrigir. Tentativa final falha não pode ser mascarada por outro comando bem-sucedido. Comando interrompido mantém pendência; não edite o journal. `run` + `event`/ `discard` continuam para diagnóstico/compatibilidade, não são fluxo normal. Rejeições privadas em rejections.jsonl. Confira saída real, leia log completo se necessário.

## Revisão e encerramento

Antes de cada rodada, leia revisao, registre review-start e invoque efetivamente code-review conforme contrato instalado. Aguarde ambos os pareceres sem editar. Se houver correção, registre change/test-write, regressão e novo review-start; reinvoque a skill, não prompts livres. Com os dois pareceres reais sem bloqueio, prefira o comando tipado (não executa revisão):
 
~~~sh
python3 "$S" review-pass "$J" --standards "referência real Standards" --spec "referência real Spec" --ref "conferência dos dois pareceres sem bloqueio"
~~~

Equivale ao evento review com axes ["Standards","Spec"], reports como objeto {"Standards":"ref1","Spec":"ref2"} (não lista), blocking false e ref real. Não use se houver bloqueio ou parecer ausente; review-manual exige authorization prévia e limitações. Sincronize documentos antes da revisão final.

Leia verificacao após revisão e registre read. Capture cada passo da cópia limpa com bootstrap, cada verificação final com verify, ambos com --ref estável e argv após --. Registre evidência manual antes de verify, após obter a prova (por exemplo, bootstrap). Apenas red/green/regression aceitam --ca; bootstrap/verify/preflight/prepare não aceitam. Consulte `python3 "$S" verify --help` se necessário. Exemplo de sintaxe: `python3 "$S" verify "$J" --ref "suíte final" -- docker compose run --rm app php artisan test`. Execute asserções HTTP reais; up/stop isolados não comprovam resposta. Se uma chamada for rejeitada antes de executar, corrija a sintaxe e repita a sequência necessária, sem alegar prova da tentativa incompleta. Se bootstrap falhar, repita a tentativa limpa completa; não use cleanup para mascarar falha. Confirme cobertura completa, não apenas exit 0. Registre handoff com ref do resumo real e execute:

~~~sh
python3 "$S" check "$J"
python3 "$S" close "$J" ATENDIDO "referência à conferência real do workflow"
~~~

O implement entrega S/J, CA, logs, pareceres e limites; somente o workflow confere e decide close na mesma sessão. Check consistente não é aprovação. PENDENTE/BLOQUEADO com motivo registra decisão sem selar (exit 1). Se handoff precisar correção, use reopen "$J" "motivo". Sem evidência equivalente, não encerre. Alternativa manual excepcional: autorização explícita informada, conferência das provas e limitações pelo workflow; `close-manual "$J" --authorization "referência real da autorização" --ref "decisão fundamentada, provas e limites"` sela como manual, check permanece não zero. Não é aprovação automática nem cura ausência de evidência; se journal indisponível/interrompido, registre decisão no artefato canônico. Não recomende manual só para contornar erro operacional. Não solicite Git sem G4 atendido e autorização específica.

## Limites

Fingerprint SHA-256 dos caminhos, bytes e bit executável rastreados/não ignorados, incluindo ausência de rastreado. review-start/review, comandos finais antes/depois, handoff/check/close exigem alvo idêntico. Não cobre ignorados, cópia isolada, serviços externos ou mudanças transitórias revertidas. Symlinks/submódulos/especiais não suportados. Qualquer mudança coberta exige revisão/verificação novamente; não ignore arquivos para passar. Após close, só registro de status/evidência previsto, confira delta antes de Git. Preserve temporários até conferência/retomada; consolide só evidência pertinente no registro canônico. Registre métricas observadas (horários, comandos/rejeições, tokens por eixo quando disponíveis), não estime ausentes. Modo JSON stdin legado é diagnóstico, não G4.
