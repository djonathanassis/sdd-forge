#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
RELEASE="$(cat "$ROOT/VERSION")"
# Discover migration snapshots without editing this installer per release.
source "$ROOT/scripts/migrations.sh"
AGENT=opencode
SCOPE=global
PROJECT=""
CORE=0
NO_MATT=0
NO_EGM=0
NO_UNTANGLE=0
NO_PONYTAIL=0
EXPERIMENTAL=0
DRY=0
DOCTOR=1
GUARD=
ENV_RULE=
MATT_REF="$(sed -n 's/^MATT_DEFAULT_REF=//p' "$ROOT/DEPENDENCIES")"
EGM_REF=""
EGM_REPO=google/elephant-goldfish-model
EGM_DEFAULT_VERSION="$(sed -n 's/^EGM_DEFAULT_VERSION=//p' "$ROOT/DEPENDENCIES")"
EGM_DEFAULT_REF="$(sed -n 's/^EGM_DEFAULT_REF=//p' "$ROOT/DEPENDENCIES")"
UNTANGLE_REF="$(sed -n 's/^UNTANGLE_DEFAULT_REF=//p' "$ROOT/DEPENDENCIES")"
PONYTAIL_REF="$(sed -n 's/^PONYTAIL_DEFAULT_REF=//p' "$ROOT/DEPENDENCIES")"
usage() {
  printf 'SDD Forge v%s — instalador\n' "$RELEASE"
  cat <<'HELP'
  ./install.sh [--agent opencode|claude-code] [--global|--project PATH]
               [--core-only] [--no-egm] [--no-matt] [--no-untangle] [--no-ponytail] [--dry-run] [--no-doctor] [--matt-ref REF]
               [--experimental-egm --egm-ref COMMIT] [--with-guard|--without-guard]
  ./install.sh [--agent opencode|claude-code] --project PATH --remove-guard [--dry-run]
  ./install.sh --agent claude-code --project PATH --protect-env|--unprotect-env [--dry-run]
Padrão: OpenCode global. EGM OpenCode experimental exige versão 1.18.29
        e commit Git completo explicitamente selecionado.
EGM no Claude Code é instalado e atualizado por você; o script só mostra os comandos.
--core-only instala somente os módulos próprios, sem rede.
--no-egm / --no-matt / --no-untangle / --no-ponytail pulam a integração selecionada sem desinstalar cópias.
Untangle Codebase e Ponytail são instalados por padrão a partir de SHAs fixados; não são executados.
Ponytail: somente a skill, sem plugins, hooks ou alteração de configurações.
--no-ponytail pula a cópia (ex.: plugin existente); não dispensa uso onde obrigatório.
Matt usa SHA fixado por padrão; --matt-ref permite selecionar outro ref.
Diagnóstico automático após instalação (inclusive parcial); conflito no preflight não instala nem executa doctor. --no-doctor desativa.
Guard: bloqueio de edição de código sem journal aberto, só por projeto. Vem ligado na primeira instalação do projeto,
        salvo com --without-guard ou se o AGENTS.md fixa o perfil Light. Instalação existente: só com --with-guard.
--remove-guard só remove esse bloqueio, preservando as demais configurações; não instala nada.
--protect-env só acrescenta à configuração local do projeto a regra nativa do Claude Code contra leitura de .env; não instala nada.
--unprotect-env retira essa regra, preservando as demais configurações.
--dry-run informa ações por módulo próprio sem executar o diagnóstico.
Resíduos Python (__pycache__, *.pyc, *.pyo) na fonte do núcleo bloqueiam a instalação (2); use checkout limpo.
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
    --no-untangle) NO_UNTANGLE=1; shift;;
    --no-ponytail) NO_PONYTAIL=1; shift;;
    --dry-run) DRY=1; shift;;
    --no-doctor) DOCTOR=0; shift;;
    --experimental-egm) EXPERIMENTAL=1; shift;;
    --with-guard) GUARD=install; shift;;
    --without-guard) GUARD=skip; shift;;
    --remove-guard) GUARD=remove; shift;;
    --protect-env) ENV_RULE=install; shift;;
    --unprotect-env) ENV_RULE=remove; shift;;
    --matt-ref) (($# >= 2)) || fail 'Falta ref Matt'; MATT_REF="$2"; shift 2;;
    --egm-ref) (($# >= 2)) || fail 'Falta commit EGM'; EGM_REF="$2"; shift 2;;
    -h|--help) usage; exit 0;;
    *) fail "Argumento inválido: $1";;
  esac
done
if ((CORE)); then NO_MATT=1; NO_EGM=1; NO_UNTANGLE=1; NO_PONYTAIL=1; fi
if ((!NO_PONYTAIL)); then [[ $PONYTAIL_REF =~ ^[0-9a-fA-F]{40}$ ]] || fail 'PONYTAIL_DEFAULT_REF inválida'; fi
if ((!NO_UNTANGLE)); then [[ $UNTANGLE_REF =~ ^[0-9a-fA-F]{40}$ ]] || fail 'UNTANGLE_DEFAULT_REF inválida'; fi
if ((!NO_EGM)); then [[ $EGM_DEFAULT_REF =~ ^[0-9a-f]{40}$ && $EGM_DEFAULT_VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail 'Referência EGM inválida em DEPENDENCIES'; fi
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
# Remove trailing separators and dot components without resolving symlinks.
while [[ "$BASE" != / && ( "$BASE" == */ || "$BASE" == */. ) ]]; do
  case "$BASE" in */) BASE="${BASE%/}";; */.) BASE="${BASE%/.}";; esac
done
BASE="${BASE:-/}"
DEST="$BASE/skills"
if [[ -n "$ENV_RULE" ]]; then
  [[ $SCOPE == project ]] || fail 'A proteção de .env é só por projeto: use --project PATH'
  [[ $AGENT == claude-code ]] || fail 'O OpenCode já pede confirmação antes de ler .env por padrão; --protect-env é só para o Claude Code'
  [[ -z "$GUARD" ]] || fail 'Use --protect-env separado das opções do guard'
  need python3
  if ((DRY)); then
    python3 -B "$ROOT/scripts/protect_env.py" check "$PROJECT" || exit 2
    printf 'Proteção de .env: %s seria alterado. Nenhuma escrita neste dry-run.\n' "$BASE/settings.local.json"; exit 0
  fi
  python3 -B "$ROOT/scripts/protect_env.py" "$ENV_RULE" "$PROJECT"; exit
fi
if [[ $GUARD == install || $GUARD == remove ]]; then
  [[ $SCOPE == project ]] || fail 'O guard é só por projeto: use --project PATH'
  need python3
  # Before any copy: a conflict in the agent settings must not leave a partial installation.
  python3 -B "$ROOT/scripts/guard.py" check "$AGENT" "$PROJECT" || exit 2
  if [[ $GUARD == remove ]]; then
    if ((DRY)); then printf 'Guard: seria removido de %s. Nenhuma escrita neste dry-run.\n' "$BASE"; exit 0; fi
    python3 -B "$ROOT/scripts/guard.py" remove "$AGENT" "$PROJECT"; exit
  fi
fi
STATE="${XDG_DATA_HOME:-$HOME/.local/share}/modular-sdd"
OWN=(sdd-workflow sdd-hld sdd-lld sdd-roadmap sdd-prd sdd-spec sdd-tasks sdd-plan-task sdd-implement sdd-setup sdd-doctor)
MATT=(grill-with-docs grilling domain-modeling tdd codebase-design setup-matt-pocock-skills code-review)
printf 'SDD Forge v%s\nAgente: %s\nEscopo: %s\nSkills: %s\n' "$RELEASE" "$AGENT" "$SCOPE" "$DEST"
# Do not follow a redirected configuration or skills directory. Match the
# updater's conservative handling; a conflict must not change the destination.
if [[ -L "$BASE" || -L "$DEST" || -L "$BASE/modular-sdd-backups" ]]; then
  warn 'Destino é symlink; revisão manual necessária (código 2).'
  exit 2
fi
# Do not distribute Python build artifacts; do not silently delete or ignore
# them in comparisons. Works also for unpacked releases without .git.
for name in "${OWN[@]}"; do
  src="$ROOT/skills/$name"
  [[ -d "$src" && ! -L "$src" && -f "$src/SKILL.md" ]] || fail "Fonte de módulo inválida: $src"
  residue="$(find "$src" \( -name __pycache__ -o -name '*.pyc' -o -name '*.pyo' \) -print -quit)" || fail "Não foi possível inspecionar $src"
  if [[ -n "$residue" ]]; then
    warn "Resíduo Python na distribuição: $residue; use checkout limpo ou pacote íntegro. Nenhum arquivo será removido."
    exit 2
  fi
done
# Preflight the complete owned set before migrating/installing any module.
# This prevents known conflicts from producing a mixed core; it is not transactional
# against concurrent edits, I/O failures or interruption after preflight.
core_compatible(){
  local name="$1" target="$DEST/$1" ver snapshot
  CORE_FROM=""
  CORE_ACTION=install
  if [[ ! -e "$target" && ! -L "$target" ]]; then
    if [[ "$name" == sdd-design ]]; then CORE_ACTION=absent; fi
    return 0
  fi
  [[ ! -L "$target" && -d "$target" ]] || return 1
  [[ -z "$(find "$target" -type l -print -quit)" ]] || return 1
  if [[ -d "$ROOT/skills/$name" ]] && diff -qr "$ROOT/skills/$name" "$target" >/dev/null 2>&1; then
    CORE_ACTION=keep; CORE_FROM="v$RELEASE"; return 0
  fi
  while IFS= read -r ver; do
    [[ -n "$ver" ]] || continue
    snapshot="$ROOT/migration/$ver/$name"
    if [[ -d "$snapshot" && ! -L "$snapshot" ]] && [[ -z "$(find "$snapshot" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
      CORE_ACTION=migrate; CORE_FROM="$ver"; return 0
    fi
  done < <(migration_candidates)
  if [[ "$name" == sdd-workflow || "$name" == sdd-design ]]; then
    snapshot="$ROOT/migration/v0.6/$name"
    if [[ -d "$snapshot" && ! -L "$snapshot" ]] && [[ -z "$(find "$snapshot" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
      CORE_ACTION=migrate; CORE_FROM=v0.6
      if [[ "$name" == sdd-design ]]; then CORE_ACTION=archive; fi
      return 0
    fi
  fi
  return 1
}
CONFLICT=0
PLAN=()
for name in "${OWN[@]}" sdd-design; do
  if ! core_compatible "$name"; then
    warn "Conflito preservado: $DEST/$name (revise versão e compatibilidade)"
    CONFLICT=1
  elif ((DRY)); then
    case "$CORE_ACTION" in
      install) PLAN+=("Instalar: $name (v$RELEASE)");;
      keep) PLAN+=("Manter: $name ($CORE_FROM; conteúdo idêntico)");;
      migrate) PLAN+=("Arquivar e instalar: $name ($CORE_FROM -> v$RELEASE)");;
      archive) PLAN+=("Arquivar legado: $name ($CORE_FROM)");;
      absent) ;;
    esac
  fi
done
if ((CONFLICT)); then
  warn 'Núcleo bloqueado antes de qualquer instalação/migração (código 2); resolva conflitos antes de usar.'
  exit 2
fi
GUARD_DEFAULT=0
if [[ $SCOPE == project && -z "$GUARD" ]]; then
  FIRST=1
  for name in "${OWN[@]}"; do if [[ -e "$DEST/$name" ]]; then FIRST=0; fi; done
  if ((FIRST)) && python3 -B "$ROOT/scripts/guard.py" wanted "$AGENT" "$PROJECT"; then GUARD=install; GUARD_DEFAULT=1; fi
fi
if ((DRY)); then
  printf 'Módulos próprios: %s\n' "${OWN[*]}"
  printf 'Migração: snapshots anteriores reconhecidos automaticamente; alterações locais preservadas.\n'
  printf 'Plano do núcleo (estado atual; origem por igualdade com snapshot, não versão carregada):\n'
  printf '  %s\n' "${PLAN[@]}"
  printf 'Backups previstos: %s/modular-sdd-backups (nomes únicos definidos na execução). Nenhuma escrita neste dry-run.\n' "$BASE"
  if ((!NO_MATT)); then printf 'Matt Pocock: %s (ref %s)\n' "${MATT[*]}" "$MATT_REF"; else printf 'Matt Pocock: ignorado por opção.\n'; fi
  if ((!NO_EGM)); then printf 'EGM: comandos para instalação pelo usuário (Claude Code) ou candidato experimental (OpenCode); referência v%s (%s)\n' "$EGM_DEFAULT_VERSION" "$EGM_DEFAULT_REF"; else printf 'EGM: ignorado por opção.\n'; fi
  if ((!NO_UNTANGLE)); then printf 'Untangle Codebase: untangle-codebase (ref %s)\n' "$UNTANGLE_REF"; else printf 'Untangle Codebase: ignorado por opção.\n'; fi
  if ((!NO_PONYTAIL)); then printf 'Ponytail: skill (ref %s), sem hooks\n' "$PONYTAIL_REF"; else printf 'Ponytail: ignorado por opção.\n'; fi
  if [[ $GUARD == install ]]; then printf 'Guard: seria instalado em %s\n' "$BASE"; fi
  if ((DOCTOR)); then printf 'Doctor: seria executado após instalação (não executado em dry-run).\n'; else printf 'Doctor: desativado.\n'; fi
  exit 0
fi
need "$BIN"
if ((!NO_MATT || !NO_UNTANGLE || !NO_PONYTAIL || EXPERIMENTAL)); then need git; fi
if ((EXPERIMENTAL)); then
  [[ $AGENT == opencode && $CORE == 0 ]] || fail 'EGM experimental é apenas para OpenCode sem --core-only'
  [[ $EGM_REF =~ ^[0-9a-fA-F]{40}$ ]] || fail "Informe --egm-ref com SHA Git completo de 40 caracteres (referência v$EGM_DEFAULT_VERSION: $EGM_DEFAULT_REF)"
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
    if [[ ! -L "$target" && -d "$target" && -f "$target/SKILL.md" ]] && [[ -z "$(find "$target" -type l -print -quit)" ]] && diff -qr "$src" "$target" >/dev/null 2>&1; then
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
  if [[ "$name" == sdd-workflow && ! -L "$target" && -d "$target" ]] && [[ -z "$(find "$target" -type l -print -quit)" ]] && diff -qr "$ROOT/skills/$name" "$target" >/dev/null 2>&1; then return 0; fi
  if [[ ! -L "$target" && -d "$target" && -d "$snapshot" && ! -L "$snapshot" ]] && [[ -z "$(find "$target" -type l -print -quit)" && -z "$(find "$snapshot" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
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
  if [[ ! -L "$target" && -d "$target" && -d "$snapshot" && ! -L "$snapshot" ]] && [[ -z "$(find "$target" -type l -print -quit)" && -z "$(find "$snapshot" -type l -print -quit)" ]] && diff -qr "$snapshot" "$target" >/dev/null 2>&1; then
    mkdir -p -- "$BASE/modular-sdd-backups"
    backup="$(mktemp -d "$BASE/modular-sdd-backups/$ver.XXXXXXXX")"
    mv -- "$target" "$backup/$name"
    printf 'Módulo %s arquivado: %s\n' "$ver" "$backup/$name"
  fi
}
for name in "${OWN[@]:1}"; do migrate_skill "$name"; done
# Instale os novos módulos primeiro; só retire o módulo antigo se todos estiverem disponíveis.
for name in "${OWN[@]:1}"; do install_skill "$ROOT/skills/$name" "$name"; done
if ((PENDING == 0)); then
  migrate_skill sdd-workflow
  archive_legacy sdd-workflow
fi
install_skill "$ROOT/skills/sdd-workflow" sdd-workflow
if ((PENDING == 0)); then archive_legacy sdd-design; fi
if ((!NO_MATT || !NO_UNTANGLE || !NO_PONYTAIL || EXPERIMENTAL)); then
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
    printf 'Por projeto, execute sdd-setup; o adaptador nativo configura Matt quando aplicável. Setup upstream manual é exceção.\n'
  else
    warn 'Matt Pocock: download ou checkout falhou; núcleo preservado.'; PENDING=1
  fi
else printf 'Matt Pocock: instalação ignorada por opção.\n'; fi
# Same conservative copy and receipt protocol, without activating upstream code.
install_pinned_skill(){
  local repo="$1" ref="$2" name="$3" label="$4" receipt_name="$5"
  local actual src target receipt
  if git clone --quiet --no-checkout "https://github.com/$repo.git" "$TMP/$name" &&
     git -C "$TMP/$name" checkout --quiet --detach "$ref" &&
     actual="$(git -C "$TMP/$name" rev-parse HEAD)" &&
     [[ "$actual" == "$ref" ]]; then
    src="$TMP/$name/skills/$name"
    if [[ -d "$src" && ! -L "$src" && -f "$src/SKILL.md" ]] &&
       [[ -z "$(find "$src" -type l -print -quit)" ]] &&
       grep -Eq "^name:[[:space:]]*$name[[:space:]]*$" "$src/SKILL.md" &&
       { [[ "$name" != untangle-codebase ]] || grep -Eq '^disable-model-invocation:[[:space:]]*true[[:space:]]*$' "$src/SKILL.md"; }; then
      printf '%s commit: %s\n' "$label" "$actual"
      install_skill "$src" "$name"
      target="$DEST/$name"
      if [[ -d "$target" && ! -L "$target" ]] &&
         [[ -z "$(find "$target" -type l -print -quit)" ]] &&
         diff -qr "$src" "$target" >/dev/null 2>&1; then
        receipt="$BASE/modular-sdd-$receipt_name-ref"
        if [[ ! -e "$receipt" && ! -L "$receipt" ]]; then
          (set -o noclobber; printf '%s\n' "$actual" > "$receipt") || { warn "Não foi possível registrar origem $label"; PENDING=1; }
        elif [[ -f "$receipt" && ! -L "$receipt" && "$(cat "$receipt")" == "$actual" ]]; then :
        else warn "Registro $label existente preservado; confira origem manualmente"; PENDING=1; fi
      fi
    else
      warn "$label: diretório ou metadado inválido; núcleo preservado."; PENDING=1
    fi
  else
    warn "$label: download, checkout ou verificação de SHA falhou; núcleo preservado."; PENDING=1
  fi
}
if ((!NO_UNTANGLE)); then
  install_pinned_skill caldoai/skills "$UNTANGLE_REF" untangle-codebase 'Untangle Codebase' untangle
else printf 'Untangle Codebase: instalação ignorada por opção.\n'; fi
if ((!NO_PONYTAIL)); then
  install_pinned_skill DietrichGebert/ponytail "$PONYTAIL_REF" ponytail Ponytail ponytail
else printf 'Ponytail: instalação ignorada por opção.\n'; fi
if ((!NO_EGM)); then
  if [[ $AGENT == claude-code ]]; then
    # Plugins belong to Claude Code: the installer never calls the CLI to change them.
    warn "EGM v$EGM_DEFAULT_VERSION não é instalado nem alterado por este script. Se ainda não tiver o plugin, instale você mesmo (Claude Code 2.1.324+):"
    if [[ $SCOPE == project ]]; then printf '  (no projeto, com --scope project ou --scope local em cada comando)\n'; fi
    printf '  claude plugin marketplace add %s@%s\n  claude plugin install egm@egm\n' "$EGM_REPO" "$EGM_DEFAULT_REF"
    printf 'Plugin ou marketplace egm existente, atualização e conferência: seção EGM do README. Já instalado ou sem interesse: use --no-egm.\n'
    PENDING=1
  elif ((EXPERIMENTAL)); then
    git clone --quiet "https://github.com/$EGM_REPO.git" "$TMP/egm"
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
else printf 'EGM: instalação ignorada por opção; plugins existentes não são desativados.\n'; fi
printf 'Módulos próprios: %s\n' "$DEST"
if [[ $GUARD == install ]]; then
  if ! python3 -B "$ROOT/scripts/guard.py" install "$AGENT" "$PROJECT"; then
    ((GUARD_DEFAULT)) || exit 2
    PENDING=1  # nobody asked for it by name, so the skills stay installed
    warn 'Skills instaladas sem o guard. Depois de corrigir a configuração, repita com --with-guard.'
  fi
elif [[ $SCOPE == project ]]; then
  python3 -B "$ROOT/skills/sdd-implement/scripts/guard_status.py" "$BASE" 2>/dev/null || true
fi
RESULT=0
if ((PENDING)); then warn 'Instalação parcial ou validação pendente (código 2).'; RESULT=2; fi
if ((DOCTOR)); then
  args=(--agent "$AGENT" --install-check)
  if [[ "$SCOPE" == project ]]; then args+=(--project "$PROJECT"); else args+=(--global); fi
  if ((NO_MATT)); then args+=(--no-matt); fi
  if ((NO_EGM)); then args+=(--no-egm); fi
  if ((NO_UNTANGLE)); then args+=(--no-untangle); fi
  if ((NO_PONYTAIL)); then args+=(--no-ponytail); fi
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
