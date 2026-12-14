# Preflight experimental R20-02

Opcional, para operadores que escolherem testar o mecanismo em cópias isoladas. `scripts/check-authorization.py` verifica declarações privadas de aprovação e não autentica identidade humana, não intercepta ferramentas do agente e não impede escrita, shell, Git ou edições fora do comando `run`. Não é sandbox nem requisito adicional de G3/G4. Não crie arquivos de aprovação em nome do operador. Sem opt-in, siga o workflow vigente. Não altere permissões, hooks ou configuração do agente automaticamente.

No exemplo, `S` é o caminho absoluto do script instalado, `J` um journal privado schema 3 e `A` um recibo privado criado e conferido pelo operador fora do worktree (arquivo 0600, diretório 0700). Use os caminhos e IDs reais. A operação `proposal` imprime uma proposta JSON com `approval_ref` vazio; não é aprovação. O operador decide e preenche uma referência real, sem credenciais; o modo `--allow-declared` reconhece expressamente a ausência de autenticação independente. Revogue/remova o recibo quando a autorização deixar de valer. Mudança no conteúdo de spec/plano invalida a correspondência. A proposta de implementação e a de commit são distintas; o escopo de commit precisa coincidir exatamente com o staged.

~~~sh
python3 "$S" proposal --project "$PWD" --task F001-T001 \
  --spec docs/features/F001/spec.md --plan docs/features/F001/plan.md \
  --action implement --path src/example.php
# Após aprovação real, check ou run verifica o recibo declarado.
python3 "$S" check --project "$PWD" --task F001-T001 \
  --spec docs/features/F001/spec.md --plan docs/features/F001/plan.md \
  --action implement --path src/example.php --receipt "$A" --allow-declared
~~~

O novo `delivery` é uma verificação somente leitura antes de um commit especificamente autorizado, para tarefas com `close ATENDIDO --task ... --delivery-file ...` vinculado à tarefa. Reutiliza `report` atual do journal e recusa fechamento manual, histórico, incompleto ou de outro projeto/tarefa, documentos fora do fingerprint, e diferença entre os bytes/modo do índice e os arquivos revisados. A conferência abrange todo o inventário rastreado e não ignorado usado no fingerprint, além dos caminhos autorizados; alterações não staged fora do escopo e arquivos novos não ignorados impedem entrega. Não restringe a comparação apenas a `--path`. O custo cresce com o inventário; use este experimento apenas em worktree estável. Arquivos ignorados continuam fora da evidência. Exige recibo **de commit** distinto (nunca reaproveite o de implementação).

~~~sh
python3 "$S" delivery --project "$PWD" --task F001-T001 \
  --spec docs/features/F001/spec.md --plan docs/features/F001/plan.md \
  --action commit --path src/example.php --receipt "$A" --allow-declared --journal "$J"
~~~

`delivery` não faz stage/commit, não autoriza push/merge e não substitui revisão semântica do staged. O caminho experimental é conservador: documentos separados de spec/plano e tarefa vinculada obrigatórios; exclusões/renames que alterem o inventário do fingerprint, normalização de fim de linha/filtros Git, submódulos e symlinks podem ser recusados. Não contorne o verificador para declarar sucesso. Light sem registros em arquivo continua no fluxo vigente. O modelo que tem as mesmas permissões do operador pode alterar recibos/journals ou contornar o CLI. Não há proteção contra concorrência maliciosa, nem verificação de identidade ou de independência do revisor. O mecanismo deve ser validado em agentes reais antes de uso obrigatório.
