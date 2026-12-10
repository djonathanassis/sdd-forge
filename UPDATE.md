# Atualizador de versões — candidato (MEL-023)

Este protótipo é uma etapa da proposta v0.7.18. Não altera VERSION nem cria release. Requer Bash, Python 3.10+ e GitHub CLI autenticado no repositório privado `djonathanassis/sdd-forge`. Não requer sudo. Execute a partir do repositório da distribuição.

```bash
gh auth status
./update.sh --agent claude-code --project "$HOME/code/sdd-test-hello-world" --check --prerelease
./update.sh --agent claude-code --project "$HOME/code/sdd-test-hello-world" --version v0.7.17 --dry-run
# Após a release candidata existir e a migração ser integrada, use uma cópia isolada:
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.18 --dry-run
./update.sh --agent claude-code --project /caminho/copia-isolada --version v0.7.18
```

Use `--agent opencode --global` para OpenCode global. Agente e escopo são explícitos. `--latest` seleciona a maior versão numérica estável; `--prerelease` inclui pré-releases; uma tag explícita também autoriza selecionar a pré-release correspondente. Releases em rascunho são excluídas. `--check` apenas consulta e compara marcadores instalados; `--dry-run` baixa e valida a distribuição e verifica o conteúdo local, sem executar o instalador.

O download usa o SHA do commit resolvido pela tag, com extração restrita a arquivos regulares e diretórios. Confere VERSION, os marcadores das 11 skills e arquivos necessários. Isso não é verificação criptográfica de assinatura de release. Execute somente releases de origem confiável. O pacote é temporário.

O preflight compara o conteúdo completo de cada skill com a distribuição e snapshots anteriores. Conflitos, symlinks e downgrades bloqueiam o conjunto antes da instalação. Marcadores desconhecidos não são aceitos como prova de compatibilidade; snapshots conhecidos podem comprovar migração legada. O atualizador não remove `sdd-design` automaticamente. Não reinstala Matt ou EGM: chama `install.sh --core-only`, com diagnóstico habilitado. O instalador continua responsável por backups e migrações; não há rollback transacional nem proteção contra alterações concorrentes externas. Não execute instalações simultâneas.

Códigos: 0 sucesso da operação solicitada; 1 erro; 2 conflito/instalação ou diagnóstico pendente. Reinicie o agente após atualizar e confirme a versão realmente carregada, não só o conteúdo no disco.

## Validação e pendências

`python3 -m unittest discover -s tests -p test_update.py -v` executa 14 casos offline com fixtures, gh simulado e instalador de teste. `bash -n update.sh` valida a sintaxe do wrapper. Ambos passaram no ambiente de elaboração. Não houve execução contra a release privada real, Docker, agente real ou instalador completo. MEL-024: o instalador descobre snapshots anteriores automaticamente, com ordenação numérica e compatibilidade legada v0.7; v0.6 continua com tratamento especial. O snapshot v0.7.17 reproduz a árvore da tag original. Foram executados 8 testes de descoberta e 16 testes do atualizador com fixtures (24/24). Foram adicionados 3 testes de integração com o instalador real, a executar em checkout completo. As regressões da suíte original, a atualização real em cópia isolada e a publicação continuam pendentes. Não use a candidata para atualizar o projeto original antes dessas validações.

## Preparação de futuras versões

Antes de sincronizar VERSION e marcadores, preserve a árvore intacta de `skills/` da tag anterior em `migration/vX.Y.Z/`. Não é mais necessário enumerar versões no instalador. Não crie snapshots a partir de instalações personalizadas. `v0.6` mantém o fluxo especial de remoção legada; o atualizador continua bloqueando `sdd-design` ativo para revisão manual. Não há rollback transacional.

```bash
python3 -m unittest discover -s tests -p 'test_migration*.py' -v
python3 -m unittest discover -s tests -p test_update.py -v
python3 -m unittest discover -s tests -v
```
