# Preparação Git e verificação final

## Git e segurança

1. Confirme raiz real (`git rev-parse --show-toplevel`), status, branch e HEAD. Não inicialize Git dentro de outro repositório sem decisão explícita. Leia os ignores e arquivos já rastreados; não exponha valores de credenciais nem dados pessoais. Não configure identidade Git ou remotes automaticamente.
2. Para projeto novo proponha `.gitignore` mínimo ajustado ao agente e ao ambiente. Exemplo macOS/Claude: `.DS_Store` e `.claude/settings.local.json`. Inclua desde o setup `.env`, `.env.*` e a exceção `!.env.example`, antes de existir qualquer credencial local; confirme com `git check-ignore`. Preserve regras existentes; identifique caches e backups do instalador (`.claude/modular-sdd-backups/` ou `.opencode/modular-sdd-backups/`) para evitar versioná-los quando presentes. Não ignore documentação ou código necessário. Não imponha arquivos de tecnologia ainda indefinida.
3. Em Greenfield recomende ignorar o diretório de skills instaláveis do agente inteiro, preservando refs fixas e instruções canônicas; explique reinstalação e permita escolha explícita de versionamento. Se versionar terceiros, confira licença original e avisos de copyright, origem e revisão real; se não puder comprovar licença/ref, mantenha a pendência e não inclua a cópia sem resolver. Não copie configurações pessoais, caches, plugins de usuário ou credenciais. A instalação de plugins externos pode continuar necessária; não prometa reprodução integral.
4. Proponha ações Git, diff e lista exata de arquivos; inspecione conteúdo, symlinks, arquivos binários e padrões de segredos. Uma busca por padrões não garante ausência de segredos. Preserve mudanças e staging preexistentes; se houver mudanças alheias staged, não faça commit até resolver com o usuário. Nunca use `git add .` indiscriminadamente.
5. Antes de qualquer escrita, confira todos os destinos contra o estado original inspecionado e os bytes integrais aprovados em staging. Não confie em resumo de diff. Use caminhos explícitos entre aspas ou Python 3 da metodologia para iterar a lista exata; não use `for f in $FILES` (Zsh não divide escalar como Bash). Cite globs passados a ferramentas, por exemplo `--include='*.md'`; não dependa de expansão de glob sem correspondência. Verifique a quantidade de caminhos efetivamente inspecionados, inclusive na busca de segredos. Se uma inspeção não rodou, repita antes de escrever/stage; não declare sucesso. Se aprovado, aplique somente ações autorizadas; compare bytes/diff dos arquivos com a proposta antes de stage, confira headings únicos e tamanho esperado, pare e corrija divergência sem ampliar escopo. Stage explicitamente os caminhos escolhidos, revise `git diff --cached --stat` e `git diff --cached` sem imprimir segredos; confirme conteúdo, ausência de mudanças concorrentes e escopo autorizado. Se houver divergência, pare e solicite nova aprovação. Commit apenas com autorização explícita para o conteúdo e mensagem; informe hash, branch e status final. Não faça push nem PR automaticamente.
6. Se baseline existente for válido, não crie novo commit apenas para setup. Se baseline for recusado ou adiado, registre pendência para a etapa de code-review, não como falha de descoberta. O workflow deve reavaliá-lo antes da revisão por diff. Não grave o estado transitório do baseline em AGENTS.md; use o resumo da sessão ou registro canônico existente. Nenhum commit equivale a aprovação de gate.

## Diagnósticos esperados

Interprete o exit de cada comando conforme sua finalidade: `git rev-parse` fora de Git, `git config --get` de chave não definida e `grep` sem correspondência podem ser resultados esperados, não falhas do setup. Diferencie ausência esperada, erro real (sintaxe, permissão, leitura ou comando não executado) e UNKNOWN. Não use `|| true` indiscriminadamente; confirme o motivo antes de continuar. Em Bash/Zsh, use argumentos literais e aspas, não listas de caminhos em escalares.

## Checklist de saída

| Etapa | Evidência mínima |
|---|---|
| Diagnóstico | Origem dos resultados, presença vs reconhecimento vs execução |
| Núcleo | Perfil e instruções canônicas coerentes, caminhos, política de entrega |
| Ambiente | Política Docker e organização aprovadas; Docker/Compose e daemon verificados ou pendência explícita antes da execução; sem provisionamento no setup |
| Matt | Tracker e domínio verificados ou dispensa/pendência registrada |
| EGM | Plugin/adaptador e comandos reconhecidos quando possível; isolamento não presumido |
| Ponytail e Untangle | Modo completo ou core-only confirmado; origem/disponibilidade inventariadas ou pendência da implementação/refatoração registrada, sem afirmar invocação |
| Git | Baseline válido ou pendência explícita, sem mudanças não autorizadas |
| Verificação | Arquivos relidos, sem contradições, placeholders ou artefatos de produto vazios |

Estado da preparação: PREPARADO, PREPARADO COM PENDÊNCIAS FUTURAS ou BLOQUEADO.
Indique o que impede o próximo passo real, não gates ainda não exigíveis. Em uma pausa manual, forneça comando e retomada. Em nova sessão, reconstitua o checklist pelos arquivos/estado real, sem depender de memória da conversa.
