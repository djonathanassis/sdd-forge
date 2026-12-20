# Compatibilidade e limites do diagnóstico

- O instalador da distribuição suporta OpenCode e Claude Code, Linux/macOS/WSL. O script usa Bash 3.2+ e comandos comuns. Versão e presença do executável não comprovam a capacidade da sessão de carregar skills.
- O adaptador EGM experimental **desta distribuição** exige OpenCode 1.18.29, Python 3.10+ e SHA explicitamente escolhido. Isso não é uma matriz atual da upstream: não conclua que outras versões são incompatíveis apenas por esse requisito. Nenhum downgrade automático. O candidato em diretório separado não comprova ativação ou isolamento.
- O EGM declara Claude Code 2.1.271+ (`omitClaudeMd`) como mínimo para isolamento; o script avisa quando a versão encontrada é anterior. Verifique a documentação da versão efetivamente instalada e o estado real do plugin; arquivos de cache não comprovam ativação.
- `setup-matt-pocock-skills` e `grill-with-docs` podem exigir invocação manual. Examine o metadado da versão instalada; não remova a restrição. Matt Pocock local usa `.scratch/` por padrão; não duplique fontes canônicas em `docs/features/`. Preserve CONTEXT.md e GLOSSARY.md. Triagem só é necessária quando configurada. Simplify é opcional.
- A lista de caminhos inspecionados é uma lista de candidatos, não de caminhos garantidamente carregados. Configurações personalizadas, plugins, symlinks e precedência dependem do agente; marque UNKNOWN quando não confirmados. Não use comandos debug não comprovados.
- Ausência de documentos de produto em Greenfield é normal. O doctor não os cria. Não invente requisitos, testes, aprovadores ou execução de skills.
- Códigos do script: 0 sem erros/avisos detectados; 1 erro impeditivo; 2 avisos/diagnóstico parcial. UNKNOWN informativo não implica erro automaticamente; verificação real no agente continua necessária. `--core-only` torna a ausência de dependências externas informativa, mas não ignora conflitos encontrados.

## Revisão de integração (2026-12-10)

- Matt Pocock: ref padrão `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`, consultada no GitHub. A descoberta de arquivos não comprova a invocação. `grilling` vive em `skills/productivity/`; as seis outras skills selecionadas em `skills/engineering/`.
- OpenCode V2: issue upstream #282 e PRs #644/#661 ainda abertos na consulta. Não instale PR experimental de V2 automaticamente. A opção `--no-egm` dispensa a instalação/aviso de ausência, não a revisão G2. Veja https://github.com/google/elephant-goldfish-model/issues/282 e https://github.com/google/elephant-goldfish-model/issues/660.
- `--no-matt` torna ausência de skills/configuração Matt informativa; nenhuma opção desinstala cópias. Colisões e erros do núcleo permanecem visíveis.

## Inventário v0.7.14

- Claude: diretório `CLAUDE_CONFIG_DIR` ou `~/.claude`, skills globais e `.claude/skills` do projeto; não examina caminhos exclusivos de OpenCode. Com Python 3, lê `plugins/installed_plugins.json` e `enabledPlugins` dos settings de usuário/projeto/local; não executa plugins. Entradas de outro projeto e configurações explicitamente desabilitadas não contam como habilitadas. Cache desacompanhado de manifestos/configuração não comprova disponibilidade. Configuração habilitada não prova carregamento em sessão (políticas gerenciadas, flags, outros diretórios e precedência não são inferidos).
- OpenCode: inventaria roots candidatos de OpenCode e de compatibilidade; configuração personalizada e precedência exigem confirmação na sessão. Cópias idênticas são informativas; conteúdo divergente exige confirmar origem. Plugin namespaced não equivale a colisão de nome; informe a origem distinta e eventual risco de seleção.
- Núcleo: `VERSION` da distribuição gera os marcadores de versão e a cópia instalada do doctor; versões divergentes geram WARN. `DEPENDENCIES` contém a ref Matt padrão, a referência EGM de instalação (versão e commit) e a versão EGM exercitada anteriormente em sessão, não versões garantidas em execução. O registro opcional `modular-sdd-matt-ref` no diretório do agente indica origem da última instalação compatível, não integridade atual.
- A verificação de estado transitório em AGENTS.md é informativa; o workflow confronta estado real do Git e dos artefatos. Doctor permanece somente leitura.

- Sem marcador de release, o doctor lê cabeçalhos legados explícitos; a versão declarada por um módulo não prova a versão do pacote inteiro. Módulos sem declaração continuam UNKNOWN. Para cópias equivalentes, informa o comando namespaced e a opção local, sem escolher origem nem presumir precedência.

## Ambiente Docker v0.7.15

- Inventário de projeto: Docker CLI, versão de Compose via `docker compose version --short`, arquivos Compose raiz e política canônica. Ausência de Docker antes de configurar o projeto é INFO; com política Docker obrigatória registrada no bloco padrão, WARN (execução pendente). Não impede instalar skills ou elaborar documentação. Não usa daemon, não executa includes, não inspeciona segredos e não comprova G4. Contexto/daemon, suporte efetivo a include e execução precisam ser verificados na sessão autorizada.

## Ponytail e Untangle no modo completo

Ponytail: o instalador padrão copia somente a skill upstream `ponytail` no SHA fixado em DEPENDENCIES, sem plugins, hooks, configurações ou outras skills. `--core-only` ou `--no-ponytail` pulam a cópia, sem desativar instalações existentes. O recibo informa a origem registrada, não a integridade ou execução atual. Confirme origem efetivamente carregada, revisão/contrato compatíveis e invocação nativa; não confunda hook com skill. Plugin existente pode ser reutilizado quando comprovado, sem reinstalação. No modo completo, uso real obrigatório para implementação; ausência é pendência dessa etapa. Core-only usa KISS/YAGNI nativo.

## Untangle Codebase v0.7.19

- Instalado por padrão no escopo selecionado, com SHA fixado em DEPENDENCIES. `--no-untangle` ou `--core-only` dispensam instalação e aviso de ausência, sem remover cópias nem ocultar conflitos. O registro `modular-sdd-untangle-ref` indica a origem registrada, não a integridade atual. Doctor não executa a skill. Preserve `disable-model-invocation: true`; instalação não autoriza refatoração nem comprova modo somente leitura. No modo completo, Untangle é obrigatório em refatoração estrutural Brownfield autorizada, com invocação manual e escopo compatível com TDD/journal/gates; se não puder ser executado, a refatoração permanece pendente até decisão explícita. G0 sem escrita continua com procedimento nativo quando necessário. Core-only não exige Untangle.

## Diagnóstico de compatibilidade (ciclo v0.7.21)

- OpenCode: inventário inclui raízes ancestrais potenciais; caminhos e SHA-256 do SKILL.md são evidências de arquivos, não de precedência nem de invocação. Cópias com auxiliares diferentes também divergem. Confirme a origem na sessão antes de utilizar um contrato ambíguo; não remova cópias automaticamente.
- No diagnóstico normal OpenCode, um núcleo não vazio com metadado de nome válido em root candidato evita falso ERROR de ausência no destino preferencial. A origem efetivamente carregada continua UNKNOWN. Auxiliares do doctor devem coexistir no mesmo candidato. O modo `--install-check` continua exigindo o destino selecionado pelo instalador; não confunda compatibilidade com instalação bem-sucedida. O diagnóstico Claude permanece restrito aos seus caminhos.

## Precedência e seleção da skill de revisão (P3)

- Política de uso: revisao.md, seção Execução independente e sincronização. Aqui só a resolução de cópias.
- OpenCode (documentação oficial, branch dev, consultada em 2026-12-18): fontes registradas da menor para a maior precedência: built-in; `.claude/skills` global e depois do ancestral mais distante ao diretório atual; `.agents/skills` na mesma ordem; `~/.config/opencode/skills`; `.opencode/skills` do projeto e ancestrais; entradas explícitas `skills` da configuração, por prioridade de configuração e ordem do array. O mesmo ID numa fonte posterior substitui o anterior. Assim, uma cópia ancestral divergente pode ser selecionada sem aviso.
- Para fixar uma fonte local confiável, acrescente, mediante autorização, o diretório dela ao array `skills` do `opencode.json` do projeto, antes do congelamento do alvo (init/review-start). Não altere configuração global, não remova cópias nem mude dependências; depois confirme a origem efetivamente carregada pela invocação real, com hash do SKILL.md e check-matt-origin.py.
- Ensaio isolado (OpenCode 2.4.4, HOME/XDG temporários, `opencode api --standalone skill.list`): a lista voltou vazia mesmo para `.opencode/skills` do projeto, então a precedência não foi observada por esse meio. Resultado: UNKNOWN até confirmação numa sessão real.
- Claude Code: confirme a origem pelo que a invocação exibe (nesta correção, a sessão mostrou o diretório base da code-review carregada). Precedência entre cópias homônimas não documentada aqui: UNKNOWN até confirmação.

## EGM 0.2.0 (incremento 25)

- Referência: tag v0.2.0, commit `95a088f4348798a1e0053d026d27d9b4b81ec613`. A versão declarada não identifica o commit: a branch principal upstream também declara 0.2.0 com conteúdo diferente. Para Claude, compare o `gitCommitSha` registrado no manifesto, como faz o script; commit ausente é UNKNOWN.
- Claude Code: oito skills, todas manual-only, e dez agentes. Os oito adaptadores de revisor declaram `tools: [Read, Grep, Glob]` e `omitClaudeMd: true`. Isso é isolamento de contexto e ferramentas, não de sistema de arquivos. Na sessão, confirme que os tipos `egm:egm-*` estão registrados e que cada revisor iniciou e concluiu em contexto novo.
- O próprio EGM interrompe a revisão sem ferramenta de subagentes e marca revisores que falharam como `not run`. Use esse resultado como evidência de capacidade; não crie sondagem paralela. O efeito em G2 pertence ao workflow.
- OpenCode: o adaptador continua experimental e só para 1.18.29 (V1): oito comandos, oito revisores e o agente `egm`; bootstrap delegado fora do escopo. O suporte a V2 é apenas proposta upstream.

## Origem Matt focalizada (TEST-0721-06 / F-01)

Antes de usar a capacidade necessária, identifique na interface a skill/caminho e namespace realmente selecionados, ou declare UNKNOWN. Para cópia local com dúvida de revisão, use o diagnóstico somente leitura do doctor instalado, com o caminho real (sem inventar caminho ou ref):

```bash
python3 /caminho/sdd-doctor/scripts/check-matt-origin.py \
  --skill tdd --path /caminho/tdd/SKILL.md \
  --lock /caminho/skills-lock.json
```
Omita --lock se não houver lock do mesmo escopo; para plugin, confira metadados/contrato da versão real pela interface, sem presumir um commit. O auxiliar compara apenas a ref padrão de DEPENDENCIES com o recibo modular-sdd-matt-ref da raiz física correspondente e, opcionalmente, o campo commit explícito (40 hex) da entrada GitHub mattpocock/skills no skills-lock.json v1/v2. Não usa computedHash como commit nem trata ref solicitada como commit instalado. Lock e recibo são metadados, não prova da integridade dos bytes ou da origem carregada; confira o hash do SKILL.md, a origem/namespace expostos na sessão e o contrato pertinente (seams, tracker, baseline, fonte de critérios e modo de revisão). A semântica dos campos do lock é documentada em https://github.com/vercel-labs/skills/blob/main/src/local-lock.ts e pode mudar; formatos desconhecidos permanecem UNKNOWN.

Exit 0: MATCH_METADATA sem avisos; 2: MISMATCH, CONFLICT, UNKNOWN ou avisos; 1: entrada inválida. Não equivale a compatibilidade aprovada. Quando revisão for diferente ou desconhecida, confira somente o contrato consumido e registre caminho/namespace, revisão ou UNKNOWN, resultado da conferência, diferenças e limitações no plano/tarefa/chat existente; se o contrato necessário não puder ser confirmado, mantenha a etapa dependente pendente ou use alternativa autorizada. Não exija nova aprovação quando o contrato compatível já estiver confirmado e não houver decisão material. Reutilize a conferência enquanto origem, versão e contrato permanecerem válidos; invalide-a na troca de agente, cópia ou configuração material. Não crie arquivo obrigatório, não instale nada, não exponha caminhos privados em relatório público e não declare G2/G4 aprovados pelo diagnóstico.
