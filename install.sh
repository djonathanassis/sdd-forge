#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
RELEASE="$(cat "$ROOT/VERSION")"
AGENT=opencode
SCOPE=global
PROJECT=""
CORE=0
NO_MATT=0
NO_EGM=0
EXPERIMENTAL=0
DRY=0
DOCTOR=1
MATT_REF="$(sed -n 's/^MATT_DEFAULT_REF=//p' "$ROOT/DEPENDENCIES")"
EGM_REF=""
usage() {
  printf 'SDD Forge v%s — instalador\n' "$RELEASE"
  cat <<'HELP'
  ./install.sh [--agent opencode|claude-code] [--global|--project PATH]
               [--core-only] [--no-egm] [--no-matt] [--dry-run] [--no-doctor] [--matt-ref REF]
               [--experimental-egm --egm-ref COMMIT]
Padrão: OpenCode global. EGM OpenCode experimental exige versão 1.18.29
        e commit Git completo explicitamente selecionado.
--core-only instala somente os módulos próprios, sem rede.
--no-egm / --no-matt pulam a integração selecionada sem desinstalar cópias.
Matt usa SHA fixado por padrão; --matt-ref permite selecionar outro ref.
Diagnóstico automático após instalação (inclusive parcial); --no-doctor desativa.
--dry-run não executa o diagnóstico.
HELP
}
fail(){ printf 'ERRO: %s\n' "$*" >&2; exit 1; }
warn(){ printf 'AVISO: %s\n' "$*" >&2; }
need(){ command -v "$1" >/dev/null 2>&1 || fail "Comando necessário: $1"; }
while (($#)); do
  case "$1" in
    --agent) (($# >= 2)) || fail 'Falta agente'; AGENT="$2"; shift 2;;
    --global) SCOPE=global; PROJECT=""; shift;;
    --project) (($# >= 2)) || fail 'Falta caminho'; SCOPE=project; PROJECT="$2"; shift 2;;
    --core-only) CORE=1; shift;;
    --no-matt) NO_MATT=1; shift;;
    --no-egm) NO_EGM=1; shift;;
    --dry-run) DRY=1; shift;;
    --no-doctor) DOCTOR=0; shift;;
    --experimental-egm) EXPERIMENTAL=1; shift;;
    --matt-ref) (($# >= 2)) || fail 'Falta ref Matt'; MATT_REF="$2"; shift 2;;
    --egm-ref) (($# >= 2)) || fail 'Falta commit EGM'; EGM_REF="$2"; shift 2;;
    -h|--help) usage; exit 0;;
    *) fail "Argumento inválido: $1";;
  esac
done
if ((CORE)); then NO_MATT=1; NO_EGM=1; fi
if ((EXPERIMENTAL && NO_EGM)); then fail "--experimental-egm conflita com --no-egm/--core-only"; fi
case "$AGENT" in
  opencode) BIN=opencode; BASE="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"; LOCAL=.opencode;;
  claude-code) BIN=claude; BASE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"; LOCAL=.claude;;
  *) fail 'Use opencode ou claude-code';;
esac
if [[ $SCOPE == project ]]; then
  [[ -d "$PROJECT" ]] || fail "Projeto inexistente: $PROJECT"
  PROJECT="$(cd -- "$PROJECT" && pwd -P)"
  BASE="$PROJECT/$LOCAL"
fi
DEST="$BASE/skills"
STATE="${XDG_DATA_HOME:-$HOME/.local/share}/modular-sdd"
OWN=(sdd-workflow sdd-hld sdd-lld sdd-roadmap sdd-prd sdd-spec sdd-tasks sdd-plan-task sdd-implement sdd-setup sdd-doctor)
MATT=(grill-with-docs grilling domain-modeling tdd codebase-design setup-matt-pocock-skills code-review)
printf 'SDD Forge v%s\nAgente: %s\nEscopo: %s\nSkills: %s\n' "$RELEASE" "$AGENT" "$SCOPE" "$DEST"
if ((DRY)); then
  printf 'Módulos próprios: %s\n' "${OWN[*]}"
  printf 'Migração: versões v0.6 intactas e módulos conhecidos v0.7, v0.7.1, v0.7.2, v0.7.3, v0.7.4, v0.7.5, v0.7.6, v0.7.7, v0.7.8, v0.7.9, v0.7.10, v0.7.11, v0.7.12 , variantes Claude/Codex da v0.7.13 e v0.7.14/v0.7.15/v0.7.16 intactos serão arquivadas; alterações locais preservadas.\n'
  if ((!NO_MATT)); then printf 'Matt Pocock: %s (ref %s)\n' "${MATT[*]}" "$MATT_REF"; else printf 'Matt Pocock: ignorado por opção.\n'; fi
  if ((!NO_EGM)); then printf 'EGM: instalação nativa ou candidato experimental (conforme agente)\n'; else printf 'EGM: ignorado por opção.\n'; fi
  if ((DOCTOR)); then printf 'Doctor: seria executado após instalação (não executado em dry-run).\n'; else printf 'Doctor: desativado.\n'; fi
  exit 0
fi
need "$BIN"
if ((!NO_MATT || EXPERIMENTAL)); then need git; fi
if ((EXPERIMENTAL)); then
  [[ $AGENT == opencode && $CORE == 0 ]] || fail 'EGM experimental é apenas para OpenCode sem --core-only'
  [[ $EGM_REF =~ ^[0-9a-fA-F]{40}$ ]] || fail 'Informe --egm-ref com SHA Git completo de 40 caracteres'
  need python3
  [[ "$(opencode --version)" == 1.18.29 ]] || fail 'Adaptador EGM experimental requer OpenCode 1.18.29; nenhuma versão será substituída'
  python3 -c 'import sys; sys.exit(sys.version_info < (3,10))' || fail 'Python 3.10+ necessário'
fi
mkdir -p -- "$DEST"
PENDING=0
# Não substitui instalações existentes, mesmo se forem symlinks.
install_skill(){
  local src="$1" name="$2" target="$DEST/$2" stage
  [[ -f "$src/SKILL.md" ]] || fail "Skill sem SKILL.md: $src"
  if [[ -e "$target" || -L "$target" ]]; then
    if [[ -f "$target/SKILL.md" ]] && diff -qr "$src" "$target" >/dev/null 2>&1; then
      printf 'Já instalado: %s\n' "$name"
    else
      warn "Conflito preservado: $target (revise versão e compatibilidade)"
      PENDING=1
    fi
    return
  fi
  stage="$(mktemp -d "$DEST/.modular-stage.XXXXXXXX")"
  cp -R -- "$src/." "$stage/" || { rm -rf -- "$stage"; fail "Falha ao copiar $name"; }
  # mkdir reserva o destino sem sobrescrever uma instalação concorrente.
  if ! mkdir -- "$target" 2>/dev/null; then rm -rf -- "$stage"; fail "Destino criado por outro processo: $target"; fi
  if ! cp -R -- "$stage/." "$target/"; then rm -rf -- "$stage"; warn "Cópia parcial em $target; revise manualmente"; exit 1; fi
  rm -rf -- "$stage"
  printf 'Instalado: %s\n' "$name"
}
# Migração apenas de cópias idênticas à distribuição v0.6.
# Backups fora do diretório skills, sem SKILL.md descoberto como módulo ativo.
archive_legacy(){
  local name="$1" target="$DEST/$1" snapshot="$ROOT/migration/v0.6/$1" backup
  [[ -e "$target" || -L "$target" ]] || return 0
  if [[ "$name" == sdd-workflow && ! -L "$target" ]] && diff -qr "$ROOT/skills/$name" "$target" >/dev/null 2>&1; then return 0; fi
  if [[ ! -L "$target" && -d "$target" && -d "$snapshot" ]] && [[ -z "$(find "$target" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
    mkdir -p -- "$BASE/modular-sdd-backups"
    backup="$(mktemp -d "$BASE/modular-sdd-backups/v0.6.XXXXXXXX")"
    mv -- "$target" "$backup/$name"
    printf 'Versão anterior arquivada: %s\n' "$backup/$name"
  else
    warn "Versão anterior modificada ou não reconhecida: $target; preservada. Revise manualmente."
    PENDING=1
  fi
}
# Arquiva somente módulos idênticos a uma versão distribuída.
upgrade_known(){
  local name="$1" ver="$2" target="$DEST/$1" snapshot="$ROOT/migration/$2/$1" backup
  [[ -e "$target" || -L "$target" ]] || return 0
  if [[ ! -L "$target" && -d "$target" && -d "$snapshot" ]] && [[ -z "$(find "$target" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
    mkdir -p -- "$BASE/modular-sdd-backups"
    backup="$(mktemp -d "$BASE/modular-sdd-backups/$ver.XXXXXXXX")"
    mv -- "$target" "$backup/$name"
    printf 'Módulo %s arquivado: %s\n' "$ver" "$backup/$name"
  fi
}
for name in "${OWN[@]:1}"; do
  upgrade_known "$name" v0.7.16
  upgrade_known "$name" v0.7.15
  upgrade_known "$name" v0.7.14
  upgrade_known "$name" v0.7.13-codex
  upgrade_known "$name" v0.7.13-claude
  upgrade_known "$name" v0.7.12
  upgrade_known "$name" v0.7.11
done
upgrade_known sdd-setup v0.7.10
upgrade_known sdd-doctor v0.7.10
upgrade_known sdd-implement v0.7.10
upgrade_known sdd-setup v0.7.9
upgrade_known sdd-plan-task v0.7.6
upgrade_known sdd-tasks v0.7.5
upgrade_known sdd-spec v0.7.4
upgrade_known sdd-prd v0.7.3
upgrade_known sdd-roadmap v0.7.2
upgrade_known sdd-hld v0.7.1
upgrade_known sdd-hld v0.7
upgrade_known sdd-lld v0.7
# Instale os novos módulos primeiro; só retire o módulo antigo se todos estiverem disponíveis.
for name in "${OWN[@]:1}"; do install_skill "$ROOT/skills/$name" "$name"; done
if ((PENDING == 0)); then
  upgrade_known sdd-workflow v0.7.16
  upgrade_known sdd-workflow v0.7.15
  upgrade_known sdd-workflow v0.7.14
  upgrade_known sdd-workflow v0.7.13-codex
  upgrade_known sdd-workflow v0.7.13-claude
  upgrade_known sdd-workflow v0.7.12
  upgrade_known sdd-workflow v0.7.11
  upgrade_known sdd-workflow v0.7.10
  upgrade_known sdd-workflow v0.7.9
  upgrade_known sdd-workflow v0.7.8
  upgrade_known sdd-workflow v0.7.7
  upgrade_known sdd-workflow v0.7.6
  upgrade_known sdd-workflow v0.7.5
  upgrade_known sdd-workflow v0.7.4
  upgrade_known sdd-workflow v0.7.3
  upgrade_known sdd-workflow v0.7.2
  upgrade_known sdd-workflow v0.7.1
  upgrade_known sdd-workflow v0.7
  archive_legacy sdd-workflow
fi
install_skill "$ROOT/skills/sdd-workflow" sdd-workflow
if ((PENDING == 0)); then archive_legacy sdd-design; fi
if ((!NO_MATT || EXPERIMENTAL)); then
  TMP="$(mktemp -d)"
  trap 'rm -rf -- "$TMP"' EXIT
fi
if ((!NO_MATT)); then
  if git clone --quiet https://github.com/mattpocock/skills.git "$TMP/matt" && git -C "$TMP/matt" checkout --quiet --detach "$MATT_REF"; then
    MATT_ACTUAL="$(git -C "$TMP/matt" rev-parse HEAD)"
    printf 'Matt Pocock commit: %s\n' "$MATT_ACTUAL"
    MATT_MATCHED=1
    for name in "${MATT[@]}"; do
      matches=()
      while IFS= read -r -d '' f; do matches+=("$f"); done < <(find "$TMP/matt/skills" -type f -path "*/$name/SKILL.md" -print0)
      if ((${#matches[@]} != 1)); then warn "Não foi possível resolver unicamente $name na ref Matt"; PENDING=1; MATT_MATCHED=0; continue; fi
      install_skill "$(dirname -- "${matches[0]}")" "$name"
      if ! diff -qr "$(dirname -- "${matches[0]}")" "$DEST/$name" >/dev/null 2>&1; then MATT_MATCHED=0; fi
    done
    # Store origin outside skill directories; never mutate upstream files.
    if ((MATT_MATCHED)); then
      receipt="$BASE/modular-sdd-matt-ref"
      if [[ ! -e "$receipt" && ! -L "$receipt" ]]; then
        (set -o noclobber; printf '%s\n' "$MATT_ACTUAL" > "$receipt") || { warn 'Não foi possível registrar origem Matt'; PENDING=1; }
      elif [[ -f "$receipt" && ! -L "$receipt" && "$(cat "$receipt")" == "$MATT_ACTUAL" ]]; then :
      else warn 'Registro Matt existente preservado; confira origem manualmente'; PENDING=1; fi
    fi
    printf 'Por projeto, execute sdd-setup; invoque setup-matt-pocock-skills explicitamente quando solicitado.\n'
  else
    warn 'Matt Pocock: download ou checkout falhou; núcleo preservado.'; PENDING=1
  fi
else printf 'Matt Pocock: instalação ignorada por opção.\n'; fi
if ((!NO_EGM)); then
  if [[ $AGENT == claude-code ]]; then
    if [[ $SCOPE == project ]]; then
      warn 'EGM local: configure o marketplace e instale o plugin pelo /plugin no projeto, escolhendo escopo local/projeto. Não será alterado o marketplace global automaticamente.'
      PENDING=1
    else
      if (claude plugin marketplace add google/elephant-goldfish-model || claude plugin marketplace list | grep -F 'egm') && claude plugin install egm@egm && claude plugin enable egm@egm; then
        printf 'EGM: instalação solicitada ao CLI. Verifique a versão do Claude (>= 2.1.271) e os revisores na sessão.\n'
      else warn 'EGM: instalação ou ativação não confirmada; confira /plugin'; PENDING=1; fi
    fi
  elif ((EXPERIMENTAL)); then
    git clone --quiet https://github.com/google/elephant-goldfish-model.git "$TMP/egm"
    git -C "$TMP/egm" checkout --quiet --detach "$EGM_REF"
    BUNDLE="$STATE/egm-opencode/$EGM_REF"
    mkdir -p -- "$(dirname -- "$BUNDLE")"
    if [[ -e "$BUNDLE" || -L "$BUNDLE" ]]; then
      warn "Candidato já existente: $BUNDLE; não será substituído"
    else
      python3 "$TMP/egm/adapters/opencode/install.py" "$BUNDLE"
    fi
    [[ -f "$BUNDLE/opencode.json" && -f "$BUNDLE/installation.json" ]] || fail 'Candidato EGM sem arquivos esperados'
    printf 'Inspecione os manifests e inicie no projeto com:\nOPENCODE_CONFIG=%q opencode --agent egm\n' "$BUNDLE/opencode.json"
    warn 'EGM experimental: workflow e isolamento não verificados; bootstrap delegado não suportado. Configuração separada, não integrada automaticamente ao orquestrador.'
    PENDING=1
  else
    warn 'EGM não instalado: integração OpenCode experimental requer versão e commit selecionados. Consulte README.'
    PENDING=1
  fi
else printf 'EGM: instalação ignorada por opção.\n'; fi
printf 'Módulos próprios: %s\n' "$DEST"
RESULT=0
if ((PENDING)); then warn 'Instalação parcial ou validação pendente (código 2).'; RESULT=2; fi
if ((DOCTOR)); then
  args=(--agent "$AGENT")
  if [[ "$SCOPE" == project ]]; then args+=(--project "$PROJECT"); else args+=(--global); fi
  if ((NO_MATT)); then args+=(--no-matt); fi
  if ((NO_EGM)); then args+=(--no-egm); fi
  DIAG=0
  bash "$ROOT/skills/sdd-doctor/scripts/doctor.sh" "${args[@]}" || DIAG=$?
  case "$DIAG" in
    0) ;;
    2) if ((RESULT == 0)); then RESULT=2; fi;;
    *) RESULT=1;;
  esac
else
  printf 'Doctor: desativado por --no-doctor.\n'
fi
printf 'Instalação de arquivos encerrada (código %s). Valide a descoberta de skills no agente.\n' "$RESULT"
exit "$RESULT"
