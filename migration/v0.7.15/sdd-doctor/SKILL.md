---
name: sdd-doctor
description: Diagnostica instalação, configuração, dependências e capacidade de execução do Modular SDD, sem alterar arquivos. Use após instalação, setup, atualização ou falha de integração.
---

<!-- Modular SDD release: 0.7.15 -->

# Doctor do Modular SDD

Diagnóstico somente leitura, não setup nem implementação. Identifique agente, escopo e raiz reais. Localize `scripts/doctor.sh` relativo à skill instalada; execute com `--agent opencode|claude-code` e `--project PATH` ou `--global`. Não execute instaladores, não altere arquivos, permissões, remotes, versões ou plugins. Use `--core-only` quando o usuário pediu diagnóstico apenas do núcleo; dependências externas continuam informativas. Use `--no-egm` ou `--no-matt` apenas quando o usuário escolheu dispensar a integração no diagnóstico; não ocultam colisões nem dispensam gates. Leia `references/compatibility.md` para interpretar as limitações. Se o script não puder rodar, explique o motivo e registre o que não foi verificado.

O script verifica arquivos e versão do pacote, metadados, roots candidatos por agente e (com Python 3 disponível) manifestos/configuração Claude; não comprova invocação. Compare namespace e origem na sessão; plugin e cópia local podem coexistir sem colisão efetiva. Versões das dependências externas são separadas da versão do núcleo. Se a configuração não estiver legível ou tiver formato desconhecido, informe UNKNOWN, nunca deduza ausência. Na sessão, confira a lista de skills realmente disponível e as restrições de invocação, origem/precedência quando expostas, instruções canônicas do projeto e conflitos entre caminhos, tracker e glossário. Não invoque skills que alterem estado só para testar disponibilidade; não contorne restrições de invocação manual. Compare o núcleo instalado com a distribuição quando disponível; não trate diferenças locais como corrupção automaticamente. Não solicite nem exponha segredos.

Informe OK, WARN, ERROR, INFO e UNKNOWN, com evidência (caminho, versão, comando ou resultado), impacto e correção proposta. Diferencie arquivo presente de execução comprovada. Verifique a viabilidade de Light, Standard e Strict conforme o risco e as dependências realmente necessárias; não aprove G1–G4. No Strict, ausência de EGM compatível exige revisão humana explicitamente registrada para G2. Se nenhuma feature chegou à revisão, G2 está PENDENTE/NÃO APLICÁVEL agora, não ERROR; bloqueie o avanço apenas quando a etapa exigir G2 e a revisão faltar. Diferencie avisos estáticos de evidência contextual: caminhos de outros agentes não comprovam colisão na sessão, e cache/plugin não inspecionado não comprova ausência de EGM. Se code-review/TDD não estiver disponível, encaminhe ao workflow para alternativa autorizada e não simule execução.

Apresente primeiro bloqueios e depois avisos, indicando o que não pôde verificar. Recomende sdd-setup para ajustes de configuração, ou instruções de instalação para módulos ausentes. Nenhuma correção automática. Não torne a execução do doctor obrigatória antes de cada tarefa. Não grave relatório sem solicitação.

## Ambiente Docker

No diagnóstico de projeto, confira Docker CLI, Compose moderno, contexto e daemon de desenvolvimento autorizado, política canônica e arquivos Compose existentes. Sem configuração, ausência é pendência futura de execução, não erro de instalação; política confirmada e Docker indisponível impede execução dependente, não descoberta. O script inventaria CLI/Compose e arquivos, sem consultar daemon remoto ou iniciar containers. Confirme o daemon na sessão somente no contexto autorizado. Validação de include e execução real cabe ao plano/implementação; não imprima valores de ambiente nem declare G4 aprovado. Em Brownfield respeite equivalentes existentes.
