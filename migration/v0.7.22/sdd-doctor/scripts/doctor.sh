#!/usr/bin/env bash
# Read-only inventory. Bash 3.2+ (macOS, Linux, WSL).
set -u
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
RELEASE="$(cat "$HERE/VERSION" 2>/dev/null || printf UNKNOWN)"
CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
AGENT=opencode; SCOPE=global; PROJECT=''; CORE=0; NO_MATT=0; NO_EGM=0; NO_UNTANGLE=0; NO_PONYTAIL=0; ERR=0; WARN=0; INSTALL_CHECK=0; PREP_WARN=0
usage(){ printf '%s\n' 'doctor.sh [--agent opencode|claude-code] [--global|--project PATH] [--core-only] [--no-matt] [--no-egm] [--no-untangle] [--no-ponytail] [--install-check]' '0: sem bloqueios/avisos detectados; 1: erro impeditivo; 2: diagnóstico parcial/aviso. UNKNOWN não comprova funcionamento.'; }
report(){ local level="$1"; shift; printf '[%s] %s\n' "$level" "$*"; case "$level" in ERROR) ERR=$((ERR+1));; WARN) WARN=$((WARN+1));; esac; }
prep_warn(){ report WARN "$*"; PREP_WARN=$((PREP_WARN+1)); }
bad(){ report ERROR "$*"; exit 1; }
while (($#)); do
 case "$1" in
 --agent) (($#>=2)) || bad 'Falta agente'; AGENT="$2"; shift 2;;
 --global) SCOPE=global; PROJECT=''; shift;;
 --project) (($#>=2)) || bad 'Falta projeto'; SCOPE=project; PROJECT="$2"; shift 2;;
 --core-only) CORE=1; shift;;
 --no-matt) NO_MATT=1; shift;;
 --no-egm) NO_EGM=1; shift;;
 --no-untangle) NO_UNTANGLE=1; shift;;
 --no-ponytail) NO_PONYTAIL=1; shift;;
 --install-check) INSTALL_CHECK=1; shift;;
 -h|--help) usage; exit 0;;
 *) bad "Argumento inválido: $1";;
 esac
done
if ((CORE)); then NO_MATT=1; NO_EGM=1; NO_UNTANGLE=1; NO_PONYTAIL=1; fi
case "$AGENT" in
 opencode) BIN=opencode; GLOBAL="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"; LOCAL=.opencode;;
 claude-code) BIN=claude; GLOBAL="$CLAUDE_HOME/skills"; LOCAL=.claude;;
 *) bad 'Use opencode ou claude-code';;
esac
DEST="$GLOBAL"
if [[ "$SCOPE" == project ]]; then
 [[ -d "$PROJECT" ]] || bad "Projeto inexistente: $PROJECT"
 PROJECT="$(cd -- "$PROJECT" && pwd -P)" || bad 'Projeto inacessível'
 DEST="$PROJECT/$LOCAL/skills"
fi
printf '\nModular SDD Doctor v%s | %s | %s\n' "$RELEASE" "$AGENT" "$SCOPE"
[[ "$RELEASE" != UNKNOWN ]] || report WARN 'VERSION da distribuição não encontrado'
report INFO "Destino esperado: $DEST"
if command -v "$BIN" >/dev/null 2>&1; then
 if VERSION="$("$BIN" --version 2>/dev/null)" && [[ -n "$VERSION" ]]; then report OK "$BIN: $VERSION"; else VERSION=''; report UNKNOWN "Versão de $BIN não confirmada"; fi
else VERSION=''; report ERROR "$BIN não encontrado no PATH"; fi
if command -v git >/dev/null 2>&1; then report OK "$(git --version)"; else report WARN 'Git ausente; revisão por diff e instalação externa podem falhar'; fi
# Scope-specific candidate roots. Never mix OpenCode-only roots into Claude.
ROOTS=("$DEST" "$GLOBAL")
if [[ "$SCOPE" == project ]]; then ROOTS+=("$PROJECT/$LOCAL/skills"); fi
if [[ "$AGENT" == opencode ]]; then
 ROOTS+=("$HOME/.agents/skills" "$CLAUDE_HOME/skills")
 if [[ "$SCOPE" == project ]]; then
  ROOTS+=("$PROJECT/.agents/skills" "$PROJECT/.claude/skills")
  # Inventory potential ancestor roots, not the agent's actual resolution order.
  ancestor="$(dirname -- "$PROJECT")"
  while [[ "$ancestor" != / && "$ancestor" != . ]]; do
   ROOTS+=("$ancestor/.opencode/skills" "$ancestor/.agents/skills" "$ancestor/.claude/skills")
   ancestor="$(dirname -- "$ancestor")"
  done
 fi
fi
OWN=(sdd-workflow sdd-hld sdd-lld sdd-roadmap sdd-prd sdd-spec sdd-tasks sdd-plan-task sdd-implement sdd-setup sdd-doctor)
MATT=(grill-with-docs grilling domain-modeling tdd codebase-design setup-matt-pocock-skills code-review)
EGM=(egm-bootstrap egm-brainstorm egm-draft egm-drift-report egm-lite egm-resolve egm-review egm-review-loop)
PLUGIN_RECORDS=''; ACTIVE_EGM=0
if [[ "$AGENT" == claude-code ]]; then
 printf '\n--- Plugins Claude (configuração, não sessão) ---\n'
 if command -v python3 >/dev/null 2>&1 && [[ -f "$HERE/scripts/claude_plugins.py" ]]; then
  PLUGIN_RECORDS="$(python3 "$HERE/scripts/claude_plugins.py" "$CLAUDE_HOME" "$PROJECT" "${OWN[@]}" "${MATT[@]}" "${EGM[@]}" simplify untangle-codebase ponytail)" || report WARN 'Inventário JSON incompleto; confira /plugin'
  while IFS=$'\t' read -r tag name key ver scope state path; do
   if [[ "$tag" == NOTE ]]; then report UNKNOWN "$name"; fi
   if [[ "$tag" == SKILL ]]; then
    report INFO "$name: plugin $key v$ver ($scope, $state) em $path"
    if grep -Eq '^disable-model-invocation:[[:space:]]*true([[:space:]]|$)' "$path"; then report INFO "$name ($key): invocação manual exigida"; fi
    if [[ "$name" == egm-review && "$state" == enabled-config ]]; then ACTIVE_EGM=1; fi
   fi
  done <<< "$PLUGIN_RECORDS"
 else report UNKNOWN 'Python 3/auxiliar ausente: manifesto de plugins não inspecionado; confirme na sessão.'; fi
fi
# Read only explicit release markers or legacy module headers; never infer a package release from a module version.
skill_version(){
 local marker legacy
 marker="$(sed -nE 's/^<!-- Modular SDD release: ([0-9]+\.[0-9]+\.[0-9]+) -->$/\1/p' "$1")"
 if [[ -n "$marker" ]]; then
  if [[ "$marker" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then printf '%s' "$marker"; fi
  return 0
 fi
 legacy="$(sed -nE 's/^(Módulo.*Modular SDD |# Modular SDD (— )?)v([0-9]+\.[0-9]+\.[0-9]+)([^0-9].*)?$/\3/p' "$1" | head -n 1)"
 printf '%s' "$legacy"
}
# Hash the contract file; directory comparison below also covers its auxiliaries.
skill_hash(){
 local sum
 if command -v sha256sum >/dev/null 2>&1; then
  sum="$(sha256sum "$1" 2>/dev/null)" || { printf UNKNOWN; return; }
 elif command -v shasum >/dev/null 2>&1; then
  sum="$(shasum -a 256 "$1" 2>/dev/null)" || { printf UNKNOWN; return; }
 else printf UNKNOWN; return; fi
 printf '%s' "${sum%% *}"
}
core_candidate(){
 [[ -s "$1" ]] && grep -Eq "^name:[[:space:]]*$2[[:space:]]*$" "$1"
}
# Candidate paths are not a claim that a given agent loads them.
inspect(){
 local name="$1" kind="$2" msg d path canon seen='|' count=0 first='' differs=0 plugin_count=0 tag pn key ver scope state pp installed_release compatible=''
 for d in "${ROOTS[@]}"; do
  path="$d/$name/SKILL.md"
  [[ -f "$path" ]] || continue
  canon="$(cd -- "$(dirname -- "$path")" && pwd -P)/SKILL.md" || continue
  case "$seen" in *"|$canon|"*) continue;; esac
  seen="$seen$canon|"; count=$((count+1))
  report INFO "$name encontrado: $path (sha256: $(skill_hash "$path"))"
  if [[ "$kind" == core && -z "$compatible" ]] && core_candidate "$path" "$name"; then
   compatible="$path"
  fi
  if [[ -z "$first" ]]; then first="$canon"; elif ! diff -qr "$(dirname -- "$first")" "$(dirname -- "$canon")" >/dev/null 2>&1; then differs=1; fi
  if [[ "$kind" == core ]]; then
   local residue
   if residue="$(find "$(dirname -- "$canon")" \( -name __pycache__ -o -name '*.pyc' -o -name '*.pyo' \) -print -quit)"; then
    if [[ -n "$residue" ]]; then report WARN "$name: resíduo Python no módulo ($residue); preserve e reconcilie antes de atualizar"; fi
   else report WARN "$name: inventário de resíduos Python não verificado ($path)"; fi
   installed_release="$(skill_version "$path")"
   if [[ "$installed_release" != "$RELEASE" ]]; then report WARN "$name: versão ${installed_release:-UNKNOWN} diverge do pacote $RELEASE ($path)"; fi
  fi
  if ! grep -Eq "^name:[[:space:]]*$name[[:space:]]*$" "$path"; then report WARN "$name: metadado name não confirmado em $path"; fi
  if grep -Eq '^disable-model-invocation:[[:space:]]*true([[:space:]]|$)' "$path"; then report INFO "$name: invocação manual exigida pelo metadado em $path"; fi
 done
 while IFS=$'\t' read -r tag pn key ver scope state pp; do
  [[ "$tag" == SKILL && "$pn" == "$name" && "$state" == enabled-config ]] || continue
  plugin_count=$((plugin_count+1))
  if ((count>0)); then
   if diff -qr "$(dirname -- "$first")" "$(dirname -- "$pp")" >/dev/null 2>&1 && ((differs==0)); then report INFO "$name: cópia local e plugin $key equivalentes; comando do plugin: /${key%%@*}:$name; origem local: /$name (confirme precedência). Respeite a origem configurada no projeto."
   else
    msg="$name: cópia local e plugin $key diferentes; namespace distinto (/${key%%@*}:$name), confirme qual invocar (não é colisão de nome comprovada)"
    if [[ "$kind" != core && -s "$DEST/$name/SKILL.md" ]] && ((differs==0)); then prep_warn "$msg"; else report WARN "$msg"; fi
   fi
  fi
 done <<< "$PLUGIN_RECORDS"
 if [[ "$kind" == core ]]; then
  if [[ ! -s "$DEST/$name/SKILL.md" ]]; then
   if [[ "$AGENT" == opencode && "$INSTALL_CHECK" == 0 && -n "$compatible" ]]; then
    report INFO "$name: candidato de compatibilidade presente em $compatible; destino preferencial ausente; carregamento UNKNOWN"
   else report ERROR "$name ausente ou vazio no destino esperado"; fi
  else
   report OK "$name: arquivo presente no destino"
   if [[ -f "$HERE/../$name/SKILL.md" ]] && [[ "$HERE/../$name" != "$DEST/$name" ]]; then
    if ! diff -qr "$HERE/../$name" "$DEST/$name" >/dev/null 2>&1; then report WARN "$name difere da distribuição de referência; preserve e revise"; fi
   fi
  fi
 elif ((count==0 && plugin_count==0)); then
  if [[ "$kind" == optional ]]; then report INFO "$name não encontrado nos caminhos inspecionados (opcional neste diagnóstico)"; else report WARN "$name não encontrado nos caminhos inspecionados"; fi
 fi
 if ((count>1)); then
  if ((differs)); then report WARN "$name: $count cópias candidatas com conteúdo divergente nos caminhos do agente; confirme precedência na sessão"; else report INFO "$name: $count cópias candidatas equivalentes; precedência não comprovada"; fi
 fi
}
printf '\n--- Núcleo ---\n'
for n in "${OWN[@]}"; do inspect "$n" core; done
[[ ! -f "$DEST/sdd-design/SKILL.md" ]] || report WARN 'sdd-design legado ainda presente; reconcilie antes do workflow'
doctor_aux(){
 local p="$1/sdd-doctor"
 [[ -f "$p/scripts/doctor.sh" && -f "$p/scripts/claude_plugins.py" && -f "$p/VERSION" && -f "$p/references/compatibility.md" ]]
}
if doctor_aux "$DEST"; then report OK 'Arquivos auxiliares do doctor presentes'
else
 aux_candidate=''
 if [[ "$AGENT" == opencode && "$INSTALL_CHECK" == 0 ]]; then
  for d in "${ROOTS[@]}"; do
   if core_candidate "$d/sdd-doctor/SKILL.md" sdd-doctor && doctor_aux "$d"; then aux_candidate="$d"; break; fi
  done
 fi
 if [[ -n "$aux_candidate" ]]; then report INFO "Arquivos auxiliares do doctor presentes no candidato $aux_candidate; carregamento UNKNOWN"
 else report ERROR 'Arquivos auxiliares do doctor ausentes'; fi
fi
printf '\n--- Matt Pocock ---\n'
if [[ -f "$HERE/DEPENDENCIES" ]]; then sed -n 's/^MATT_DEFAULT_REF=/[INFO] Matt ref padrão (não comprova a instalada): /p' "$HERE/DEPENDENCIES"; fi
RECEIPT="$(dirname -- "$DEST")/modular-sdd-matt-ref"
if [[ -f "$RECEIPT" ]]; then
 ref="$(cat "$RECEIPT")"; if [[ "$ref" =~ ^[0-9a-fA-F]{40}$ ]]; then report INFO "Matt ref registrada na última instalação: $ref (não comprova integridade atual)"; fi
else report UNKNOWN 'Ref real das cópias Matt não registrada pelo instalador; confira origem na sessão.'; fi
kind=external; ((NO_MATT)) && kind=optional
for n in "${MATT[@]}"; do inspect "$n" "$kind"; done
inspect simplify optional
printf '\n--- Untangle Codebase ---\n'
if [[ -f "$HERE/DEPENDENCIES" ]]; then sed -n 's/^UNTANGLE_DEFAULT_REF=/[INFO] Untangle ref padrão (não comprova a instalada): /p' "$HERE/DEPENDENCIES"; fi
RECEIPT="$(dirname -- "$DEST")/modular-sdd-untangle-ref"
if [[ -f "$RECEIPT" && ! -L "$RECEIPT" ]]; then
 ref="$(cat "$RECEIPT")"; if [[ "$ref" =~ ^[0-9a-fA-F]{40}$ ]]; then report INFO "Untangle ref registrada na última instalação: $ref (não comprova integridade atual)"; fi
fi
kind=external; ((NO_UNTANGLE)) && kind=optional
inspect untangle-codebase "$kind"
report UNKNOWN 'Untangle: disponibilidade e modo seguro exigem confirmação na sessão; análise Brownfield nativa permanece disponível.'
printf '\n--- Ponytail ---\n'
if [[ -f "$HERE/DEPENDENCIES" ]]; then sed -n 's/^PONYTAIL_DEFAULT_REF=/[INFO] Ponytail ref padrão (não comprova a instalada): /p' "$HERE/DEPENDENCIES"; fi
RECEIPT="$(dirname -- "$DEST")/modular-sdd-ponytail-ref"
if [[ -f "$RECEIPT" && ! -L "$RECEIPT" ]]; then
 ref="$(cat "$RECEIPT")"; if [[ "$ref" =~ ^[0-9a-fA-F]{40}$ ]]; then report INFO "Ponytail ref registrada na última instalação: $ref (não comprova integridade atual)"; fi
fi
kind=external; ((NO_PONYTAIL)) && kind=optional
inspect ponytail "$kind"
report UNKNOWN 'Ponytail: invocação real, origem carregada e compatibilidade exigem confirmação na sessão; hook ou presença no disco não comprovam uso.'
printf '\n--- EGM ---\n'
EGM_VERSION=''; EGM_REF=''
if [[ -f "$HERE/DEPENDENCIES" ]]; then
 EGM_VERSION="$(sed -n 's/^EGM_DEFAULT_VERSION=//p' "$HERE/DEPENDENCIES")"; EGM_REF="$(sed -n 's/^EGM_DEFAULT_REF=//p' "$HERE/DEPENDENCIES")"
 report INFO "EGM referência de instalação: v$EGM_VERSION ($EGM_REF); não comprova a instalada"
 sed -n 's/^EGM_VALIDATED_VERSION=/[INFO] EGM versão exercitada anteriormente em sessão: /p' "$HERE/DEPENDENCIES"
fi
for n in "${EGM[@]}"; do inspect "$n" optional; done
egm_notice(){ if ((NO_EGM)); then report INFO "$*"; else report WARN "$*"; fi; }
while IFS=$'\t' read -r tag key ver scope state sha; do
 [[ "$tag" == PLUGIN && "$key" == egm@* ]] || continue
 if [[ -n "$EGM_REF" && "$ver" == "$EGM_VERSION" && "$sha" == "$EGM_REF" ]]; then report INFO "$key v$ver ($scope, $state): commit registrado igual à referência; não comprova integridade atual nem carregamento"
 elif [[ "$state" == disabled-config ]]; then report INFO "$key v$ver ($scope, $state, commit $sha) difere da referência"
 else egm_notice "$key v$ver ($scope, $state, commit $sha) difere da referência ou tem commit não registrado; a versão declarada não identifica o commit. Confira o contrato instalado antes de usar."; fi
done <<< "$PLUGIN_RECORDS"
# Minimum declared by EGM docs/claude.md for reviewer isolation (omitClaudeMd).
if [[ "$AGENT" == claude-code && "$VERSION" =~ ^([0-9]+)\.([0-9]+)\.([0-9]+) ]] && ((BASH_REMATCH[1]*1000000+BASH_REMATCH[2]*1000+BASH_REMATCH[3] < 2001271)); then
 egm_notice "Claude Code $VERSION é anterior a 2.1.271, mínimo declarado pelo EGM para isolamento (omitClaudeMd); não trate os revisores como isolados."
fi
STATE="${XDG_DATA_HOME:-$HOME/.local/share}/modular-sdd"
if [[ -d "$STATE/egm-opencode" ]]; then report INFO "Candidatos EGM encontrados em $STATE/egm-opencode; ativação não comprovada"
 for d in "$STATE/egm-opencode"/*; do
  [[ -f "$d/installation.json" ]] || continue
  if [[ "${d##*/}" == "$EGM_REF" ]]; then report INFO "Candidato EGM ${d##*/}: diretório igual à referência"; else report INFO "Candidato EGM ${d##*/}: difere da referência"; fi
 done
fi
if [[ "$AGENT" == claude-code && -d "$CLAUDE_HOME/plugins/cache" ]]; then report INFO 'Cache de plugins presente; somente manifesto/configuração foram usados para inventário, não cache como prova de ativação'; fi
if [[ "$AGENT" == opencode && "$VERSION" != 1.18.29 ]]; then
 report INFO 'Adaptador experimental do instalador exige 1.18.29; não há verificação de suporte de outras versões.'
fi
report UNKNOWN 'EGM efetivamente carregado, compatibilidade atual e isolamento de revisores exigem verificação na sessão; não foi executada revisão.'
if ((!NO_EGM)); then if ((ACTIVE_EGM)); then report WARN 'EGM consta habilitado na configuração; confirme invocação e isolamento na sessão.'; else report WARN 'EGM operacional não comprovado; confirme na sessão ou use alternativa humana documentada no Strict.'; fi; else report INFO 'EGM não exigido neste diagnóstico; G2 continua obrigatório no Strict.'; fi
printf '\n--- Projeto ---\n'
if [[ "$SCOPE" == project ]]; then
 if command -v git >/dev/null 2>&1 && git -C "$PROJECT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then report OK 'Repositório Git detectado'; if ! git -C "$PROJECT" rev-parse --verify HEAD >/dev/null 2>&1; then report INFO 'Sem commit base; code-review pode exigir baseline'; fi; else report INFO 'Repositório Git não confirmado'; fi
 configs=0
 for f in AGENTS.md CLAUDE.md; do
  if [[ -f "$PROJECT/$f" ]] && awk '/^## Modular SDD([[:space:]]|$)/{inside=1;next} /^## /{inside=0} inside && /sem commit base|nenhuma revisão executada|revisão executada para|commit base disponível|working tree limpo/{found=1} END{exit !found}' "$PROJECT/$f"; then report INFO "$f: afirmação de estado transitório no bloco Modular SDD; confira contra Git/artefatos e mantenha só regras duráveis"; fi
  if [[ -f "$PROJECT/$f" ]]; then report INFO "$f presente"; if grep -Eq '^##[[:space:]]+Modular SDD([[:space:]]|$)' "$PROJECT/$f"; then configs=$((configs+1)); fi; fi
 done
 if ((configs==0)); then prep_warn 'Bloco Modular SDD não encontrado em AGENTS.md/CLAUDE.md; execute sdd-setup se necessário (outros caminhos são possíveis).'; elif ((configs>1)); then report WARN 'Configuração Modular SDD em ambos os arquivos; verifique duplicação'; else report OK 'Bloco Modular SDD localizado'; fi
 # Docker is an application environment policy, not a prerequisite for installing skills.
 docker_policy=0
 for f in AGENTS.md CLAUDE.md; do
  if [[ -f "$PROJECT/$f" ]] && awk '/^## Modular SDD([[:space:]]|$)/{inside=1;next} /^## /{inside=0} inside && /^- Ambiente de desenvolvimento: Docker obrigatório\.[[:space:]]*$/{found=1} END{exit !found}' "$PROJECT/$f"; then docker_policy=1; fi
 done
 docker_pending(){ if ((docker_policy)); then report WARN "$* (execução dependente pendente; não use runtime no host)"; else report INFO "$* (pendência futura do ambiente Docker; confirme no setup)"; fi; }
 printf '\n--- Ambiente Docker (inventário, não execução) ---\n'
 compose_count=0
 for f in docker-compose.yml docker-compose.yaml compose.yaml compose.yml; do
  if [[ -f "$PROJECT/$f" ]]; then report INFO "Compose raiz encontrado: $f"; compose_count=$((compose_count+1)); fi
 done
 if ((compose_count>1)); then report WARN 'Múltiplos arquivos Compose na raiz; confirme a entrada canônica e a precedência antes de executar.'; fi
 if ((compose_count==0)); then report INFO 'Compose raiz ainda não encontrado; normal antes do bootstrap ou da migração aprovada.'; fi
 if command -v docker >/dev/null 2>&1; then
  if docker --version >/dev/null 2>&1; then report OK 'Docker CLI responde'; else docker_pending 'Docker CLI não respondeu'; fi
  if compose_ver="$(docker compose version --short 2>/dev/null)" && [[ "$compose_ver" =~ ^v?([0-9]+)\.([0-9]+) ]]; then
   if ((10#${BASH_REMATCH[1]}>=2)); then report OK "Docker Compose: $compose_ver (suporte a include e configuração ainda não validados)"; else docker_pending 'Docker Compose moderno não confirmado'; fi
  else docker_pending 'Docker Compose (docker compose) indisponível ou versão não confirmada'; fi
 else docker_pending 'Docker CLI não encontrado'; fi
 report UNKNOWN 'Daemon, contexto local autorizado, include e execução dentro de containers não verificados; confirme na sessão antes de executar a aplicação.'
 # Structural apps/ governance: only runs when '## Aplicações' is declared; layout evidence, not agent loading.
 if command -v python3 >/dev/null 2>&1 && [[ -f "$PROJECT/AGENTS.md" ]]; then
  while IFS= read -r line; do
   case "$line" in
    '[ERROR] '*) report ERROR "${line#\[ERROR\] }";;
    '[WARN] '*'CLAUDE.md sem linha @AGENTS.md'*) if [[ $AGENT == claude-code ]]; then report WARN "${line#\[WARN\] }"; else report INFO "${line#\[WARN\] } (só afeta Claude Code)"; fi;;
    '[WARN] '*) report WARN "${line#\[WARN\] }";;
    '[INFO] '*) report INFO "${line#\[INFO\] }";;
   esac
  done < <(python3 -I "$HERE/scripts/check-apps.py" "$PROJECT" 2>/dev/null || true)
 fi
 if command -v python3 >/dev/null 2>&1; then
  while IFS= read -r line; do
   case "$line" in
    '[ERROR] '*) report ERROR "MCPDoc: ${line#\[ERROR\] }";;
    '[WARN] '*) report WARN "MCPDoc: ${line#\[WARN\] }";;
    '[INFO] '*) report INFO "MCPDoc: ${line#\[INFO\] }";;
   esac
  done < <(python3 -I "$HERE/scripts/mcpdoc.py" check "$PROJECT" 2>/dev/null || true)
 fi
 line="$(python3 -I "$HERE/../sdd-implement/scripts/guard_status.py" "$PROJECT/$LOCAL" 2>/dev/null || true)"
 case "$line" in
  '[OK] '*) report OK "${line#\[OK\] }";;
  '[INFO] '*) report INFO "${line#\[INFO\] }";;
  '[WARN] '*) report WARN "${line#\[WARN\] }";;
  *) report UNKNOWN 'Guard: estado não conferido';;
 esac
 for f in docs/agents/issue-tracker.md docs/agents/domain.md; do if [[ -f "$PROJECT/$f" ]]; then report INFO "$f presente; conteúdo não validado"; else if ((NO_MATT)); then report INFO "$f ausente; Matt opcional neste diagnóstico"; else prep_warn "$f ausente; configuração Matt pode estar pendente"; fi; fi; done
 for f in CONTEXT.md GLOSSARY.md docs/concepts_brief.md docs/hld.md docs/lld.md docs/roadmap.md docs/adr docs/features; do if [[ -e "$PROJECT/$f" ]]; then report INFO "$f presente"; else report INFO "$f ainda não existe no caminho padrão (pode ser criado quando necessário)"; fi; done
else report INFO 'Escopo global: configuração de projeto não inspecionada; use --project PATH para isso.'; fi
report UNKNOWN 'Descoberta, precedência e invocação real das skills precisam ser confirmadas pelo agente. G1–G4 não são aprovados por este script.'
printf '\nResumo: %s erro(s), %s aviso(s). Diagnóstico de arquivos, não validação ponta a ponta.\n' "$ERR" "$WARN"
if ((ERR)); then exit 1; fi
if ((INSTALL_CHECK && WARN == PREP_WARN)); then
 if ((PREP_WARN)); then report INFO 'Arquivos instalados; avisos de preparação/origem permanecem para sdd-setup e sessão.'; fi
 exit 0
fi
if ((WARN)); then exit 2; else exit 0; fi
