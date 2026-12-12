# Conferência da tarefa e G4

Carregue após implementação e revisão, antes de executar qualquer bootstrap limpo final ou verificação G4; registre a leitura no journal e reutilize para a verificação final. Não substitui a revisão de código nem G2. Use critérios e contrato do plano atual autorizado; em Light ou Standard use o registro proporcional existente. Não invente novas exigências nem evidências.

## Conferência focalizada

1. Compare escopo e diff com a tarefa, spec e plano. Separe mudanças alheias, divergências, alterações previstas e decisões novas. Verifique que dependências e decisões compartilhadas foram respeitadas. Divergência material retorna ao workflow, não é corrigida alterando a aprovação retroativamente.
2. Para cada ID de critério, confira cenário e resultado real. Registre no artefato canônico o método (teste automatizado, revisão humana ou documento), referência ao teste/evidência, comando e resultado quando pertinente: passou, falhou, pendente ou não executado com motivo. Registre Red natural ou teste nascido verde, distinguindo regressão; a previsão de teste não é prova. Revisão humana exigida só passa com confirmação humana registrada. Não marque a caixa antes da evidência.
3. Para cada contrato novo, alterado ou removido, compare a forma real com o plano: API/BFF (método, rota, autenticação, campos, respostas e erros); eventos (direção, payload, autorização, idempotência); dados (schema, tipos, índices, chaves, restrições e migrations); outras interfaces aplicáveis. Confira a cobertura por critérios e os artefatos donos existentes (OpenAPI, schema, migrations, testes). Contrato planejado não prova implementação. Se o projeto gera snapshots, use seu comando autorizado, não edite à mão. Se não houver contrato afetado, registre não aplicável.
4. Valide, quando pertinente, regressões, autorização, concorrência, idempotência, tratamento de erros, compatibilidade, migração/rollback, seed/backfill e riscos. Testes de produção ou operações destrutivas não são presumidamente autorizados. Registre verificações que não podem ocorrer com segurança.
5. Confira achados da revisão e seus resultados. Corrija problemas no escopo, reexecute testes e revise o delta material conforme SKILL.md; para ajustes comprovadamente sem efeito semântico, registre motivo e verificação completa. Achados bloqueantes ou critérios sem prova mantêm G4 pendente.

## Ambiente Docker (G4)

- Execute testes aplicáveis, instalação/build/lint pertinentes dentro dos containers; capture comando real, serviço, resultado e limitações. Não marque execução nativa como cumprimento da política. Sem daemon/Compose ou evidência obrigatória, G4 fica pendente.
- Quando a tarefa altera o ambiente, verifique `docker compose config --quiet`, bootstrap reproduzível, comunicação entre serviços e comportamento observável, regressões, hot reload se exigido, e que dependências/runtimes não são exigidos no host. Use instâncias/volumes de teste isolados, sem apagar dados reais. Após qualquer mudança de ambiente, scripts de instalação, dependências, Compose ou configuração que afete a primeira execução, repita a primeira execução limpa completa do README final em cópia isolada sem dependências instaladas e sem configuração local reaproveitada, com recursos exclusivos conforme política do ambiente; teste focalizado não substitui esse critério. Registre plataforma, cache real e limites de portabilidade. Confira rotas implícitas, scripts, dependências e outros efeitos do scaffold contra exclusões da spec; valide o efeito observado de cada correção e não apenas saída bem-sucedida do comando. README e instruções canônicas devem refletir os comandos efetivamente verificados.

## Sincronização documental

- Confira o delta de instruções e artefatos gerados conforme SKILL.md: conflitos materiais resolvidos, comandos canônicos sincronizados com a execução real, evidências preservadas e resíduos descartáveis tratados sem afetar arquivos do usuário. Não considere G4 atendido com conflito material de instruções pendente.

- Confira os documentos afetados com os respectivos donos. Atualize situação de itens somente após evidência; diferencie previsto e existente. Referencie contratos canônicos e ADRs, sem duplicar fatos. Se houver mudança material, reabra aprovações necessárias; não reescreva plano aprovado nem documentos para mascarar falha.
- Registre evidências e status em task.md ou entrada canônica equivalente, sem duplicar no tasks.md Strict. A aprovação do G4 não significa que merge obrigatório já aconteceu.

## Verificação completa e conclusão

Execute os comandos completos definidos no AGENTS.md/README/CI conforme escopo e perfil (por exemplo suíte de testes, lint, análise estática, build e verificações documentais aplicáveis). Não imponha comandos inexistentes. Em tarefa simples sem suíte definida, use verificações proporcionais justificadas. Registre comando, resultado observado, falhas preexistentes, data e referência ao log quando útil, sem segredos. Se houver falha, corrija ou escale e repita as verificações afetadas e a completa aplicável. Testes não executados ou revisão obrigatória pendente não equivalem a sucesso; se uma verificação exigida não puder ser feita, mantenha G4 pendente.

### Controle mecânico de encerramento

Use o journal iniciado antes da implementação conforme a referência de evidências. Capture cada passo do bootstrap limpo e da verificação final com o executor; use comandos separados, sem pipelines que escondam falhas, sem `|| true` e sem deixar cleanup mascarar o resultado. Para HTTP, verifique status/corpo explicitamente; exit 0 de curl sem asserção não prova HTTP 200. Registre falhas e repita a tentativa limpa completa quando necessário. Leia o resultado real antes de associar comandos ao critério. O modo legado JSON por stdin é diagnóstico e não satisfaz G4. Prepare e registre handoff, execute check e devolva ao workflow; não declare conclusão aqui. Se faltar Python ou evidência obrigatória, mantenha G4 pendente ou solicite alternativa manual explícita, sem inventar dados.

Checklist de saída (não crie documento separado por padrão): critérios comprovados; contratos conferidos; revisão aplicável concluída; regressão/compatibilidade/dados verificadas quando pertinentes; documentos sincronizados; verificação completa aplicável concluída; sem bloqueios materiais. Só após G4 e condição de entrega efetivamente satisfeita marque Concluída. Se merge for obrigatório e ainda não ocorreu, registre a pendência. O workflow valida o conjunto da feature antes de concluir o roadmap.
