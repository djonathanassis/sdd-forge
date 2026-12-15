# Compatibilidade e limites do diagnóstico

- O instalador da distribuição suporta OpenCode e Claude Code, Linux/macOS/WSL. O script usa Bash 3.2+ e comandos comuns. Versão e presença do executável não comprovam a capacidade da sessão de carregar skills.
- O adaptador EGM experimental **desta distribuição** exige OpenCode 1.18.29, Python 3.10+ e SHA explicitamente escolhido. Isso não é uma matriz atual da upstream: não conclua que outras versões são incompatíveis apenas por esse requisito. Nenhum downgrade automático. O candidato em diretório separado não comprova ativação ou isolamento.
- O instalador anterior documenta Claude Code 2.1.271+ para EGM. Verifique a documentação da versão efetivamente instalada e o estado real do plugin; arquivos de cache não comprovam ativação.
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
- Núcleo: `VERSION` da distribuição gera os marcadores de versão e a cópia instalada do doctor; versões divergentes geram WARN. `DEPENDENCIES` contém a ref Matt padrão e a versão EGM exercitada anteriormente, não versões garantidas em execução. O registro opcional `modular-sdd-matt-ref` no diretório do agente indica origem da última instalação compatível, não integridade atual.
- A verificação de estado transitório em AGENTS.md é informativa; o workflow confronta estado real do Git e dos artefatos. Doctor permanece somente leitura.

- Sem marcador de release, o doctor lê cabeçalhos legados explícitos; a versão declarada por um módulo não prova a versão do pacote inteiro. Módulos sem declaração continuam UNKNOWN. Para cópias equivalentes, informa o comando namespaced e a opção local, sem escolher origem nem presumir precedência.

## Ambiente Docker v0.7.15

- Inventário de projeto: Docker CLI, versão de Compose via `docker compose version --short`, arquivos Compose raiz e política canônica. Ausência de Docker antes de configurar o projeto é INFO; com política Docker obrigatória registrada no bloco padrão, WARN (execução pendente). Não impede instalar skills ou elaborar documentação. Não usa daemon, não executa includes, não inspeciona segredos e não comprova G4. Contexto/daemon, suporte efetivo a include e execução precisam ser verificados na sessão autorizada.

## Untangle Codebase v0.7.19

- Instalado por padrão no escopo selecionado, com SHA fixado em DEPENDENCIES. `--no-untangle` ou `--core-only` dispensam instalação e aviso de ausência, sem remover cópias nem ocultar conflitos. O registro `modular-sdd-untangle-ref` indica a origem registrada, não a integridade atual. Doctor não executa a skill. Preserve `disable-model-invocation: true`; instalação não autoriza refatoração nem comprova modo somente leitura.

## Diagnóstico de compatibilidade (ciclo v0.7.21)

- OpenCode: inventário inclui raízes ancestrais potenciais; caminhos e SHA-256 do SKILL.md são evidências de arquivos, não de precedência nem de invocação. Cópias com auxiliares diferentes também divergem. Confirme a origem na sessão antes de utilizar um contrato ambíguo; não remova cópias automaticamente.
- No diagnóstico normal OpenCode, um núcleo não vazio com metadado de nome válido em root candidato evita falso ERROR de ausência no destino preferencial. A origem efetivamente carregada continua UNKNOWN. Auxiliares do doctor devem coexistir no mesmo candidato. O modo `--install-check` continua exigindo o destino selecionado pelo instalador; não confunda compatibilidade com instalação bem-sucedida. O diagnóstico Claude permanece restrito aos seus caminhos.
