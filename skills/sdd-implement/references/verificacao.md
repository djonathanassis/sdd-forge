# Conferência da tarefa e G4

Leia pelo `read` do journal depois da revisão aprovada e antes de qualquer bootstrap limpo ou verificação final. Use critérios e contrato do plano atual autorizado; não invente exigências nem evidências.

## Conferência focalizada

1. **Escopo:** compare o diff com tarefa, spec e plano; separe mudanças alheias, divergências e decisões novas. Divergência material retorna ao workflow, sem alterar a aprovação retroativamente.
2. **Critérios:** para cada ID, confira requisito original → CA → cenário/prova e resultado real, inclusive limites, erros e combinações de classes de entrada (Correção focalizada de cobertura, M-03, em revisao.md). Registre no artefato canônico método, referência ao teste ou evidência e resultado (passou, falhou, pendente ou não executado com motivo), distinguindo Red natural de teste nascido verde. Exemplo documentado sem teste não tem cobertura. Revisão humana exigida só passa com confirmação humana registrada. Não marque a caixa antes da evidência.
3. **Contratos** novos, alterados ou removidos: compare a forma real com o plano: API/BFF (método, rota, autenticação, campos, respostas e erros); eventos (direção, payload, autorização, idempotência); dados (schema, tipos, índices, chaves, restrições e migrations). Contrato planejado não prova implementação. Snapshots gerados usam o comando do projeto. Sem contrato afetado, registre não aplicável.
4. **Riscos**, quando pertinente: regressões, autorização, concorrência, idempotência, erros, compatibilidade, migração/rollback e seed/backfill. Teste em produção ou operação destrutiva não é presumidamente autorizado; registre o que não pode ser verificado com segurança.
5. **Revisão:** achado bloqueante ou critério sem prova mantém G4 pendente. Correção agora altera o alvo e volta à revisão (Registrar e corrigir, em revisao.md).

## Ambiente Docker (G4)

- Execute testes, instalação, build e lint pertinentes dentro dos containers. Execução nativa não cumpre a política; sem daemon, Compose ou evidência obrigatória, G4 fica pendente.
- Tarefa que altera o ambiente: verifique `docker compose config --quiet`, comunicação entre serviços, comportamento observável, regressões, hot reload se exigido, e que o host não precisa de dependências ou runtimes.
- Após mudança de ambiente, instalação, dependências, Compose ou configuração que afete a primeira execução, repita a primeira execução limpa completa dos comandos canônicos finais (README quando existente; plano/chat no Light sem README) em cópia isolada, sem dependências nem configuração local reaproveitadas e com recursos exclusivos; teste focalizado não substitui esse critério.
- Registre plataforma, cache real e limites de portabilidade: log parcial não comprova pull a frio, que só é forçado por requisito ou risco pertinente. Confira rotas implícitas, scripts e dependências do scaffold contra as exclusões da spec.

## Sincronização documental

- README e instruções canônicas refletem os comandos efetivamente verificados; não crie README só para o bootstrap. Conflito material de instruções geradas mantém G4 pendente; resíduos descartáveis são tratados sem afetar arquivos do usuário.
- Atualize a situação de itens só após evidência, com os donos dos documentos, referenciando contratos e ADRs. Não reescreva plano aprovado nem documentos para mascarar falha.
- Registre evidências e status na entrada canônica, com referência ao journal privado e resultado por CA, sem número de comando (ele muda a cada correção; fica no report). Não crie relatório permanente de testes ou code review por tarefa.

## Verificação completa e conclusão

- Após ambos os eixos aprovarem o mesmo alvo (ou alternativa manual autorizada), execute os comandos completos de AGENTS.md/README/CI conforme escopo e perfil, como eventos `verify`. Esta é a execução final: não reutilize preflight como verify nem abra preflight separado nesta etapa. Tarefa sem suíte definida usa verificações proporcionais justificadas.
- Bootstrap limpo: rode só o que instala e sobe a aplicação e confere que ela responde; suíte, lint e tipos rodam uma vez, no verify, salvo requisito de prová-los na cópia limpa. Vincule cada passo à cópia com `--clean-copy` e `--copy-path` (evidencias-casos.md). Falha repete a tentativa limpa completa.
- Um comando por recibo, sem pipelines que escondam falhas, sem `|| true` e sem cleanup que mascare o resultado. Para HTTP, verifique status e corpo; exit 0 de curl sem asserção não prova HTTP 200.
- Confira seleção, resultado e log de cada comando: recibo não comprova o requisito, mesmo com exit 0. Zero testes, testes ignorados que cubram CA obrigatório ou execução parcial não equivalem a suíte completa. Falha é corrigida ou escalada, e a verificação completa é repetida. Verificação obrigatória sem prova mantém G4 pendente.
- Registre evidência manual antes de verify, e as falhas preexistentes.

Checklist de saída (não crie documento separado): critérios comprovados; contratos conferidos; revisão concluída; regressão, compatibilidade e dados verificados quando pertinentes; documentos sincronizados; verificação completa concluída; sem bloqueio material.

Antes do handoff, confronte cada afirmação de entrega com o log e o alvo: inventário de rotas sem filtro que esconda as implícitas (não diga “única rota” a partir de listagem filtrada), quantidade de testes relevantes, status/corpo observado, alterações posteriores, plataforma, cache e limites. Divergência corrige o relato ou a implementação. Depois, handoff e check conforme evidencias.md e devolução ao workflow, que decide G4: não declare conclusão aqui. O modo legado JSON por stdin é diagnóstico e não satisfaz G4.
