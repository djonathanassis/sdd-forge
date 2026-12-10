#!/usr/bin/env bash
# Read-only inventory. Bash 3.2+ (macOS, Linux, WSL).
set -u
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
AGENT=opencode; SCOPE=global; PROJECT=''; CORE=0; NO_MATT=0; NO_EGM=0; ERR=0; WARN=0
usage(){ printf '%s\n' 'doctor.sh [--agent opencode|claude-code] [--global|--project PATH] [--core-only] [--no-matt] [--no-egm]' '0: sem bloqueios/avisos detectados; 1: erro impeditivo; 2: diagnóstico parcial/aviso. UNKNOWN não comprova funcionamento.'; }
report(){ local level="$1"; shift; printf '[%s] %s\n' "$level" "$*"; case "$level" in ERROR) ERR=$((ERR+1));; WARN) WARN=$((WARN+1));; esac; }
bad(){ report ERROR "$*"; exit 1; }
while (($#)); do
 case "$1" in
 --agent) (($#>=2)) || bad 'Falta agente'; AGENT="$2"; shift 2;;
 --global) SCOPE=global; PROJECT=''; shift;;
 --project) (($#>=2)) || bad 'Falta projeto'; SCOPE=project; PROJECT="$2"; shift 2;;
 --core-only) CORE=1; shift;;
 --no-matt) NO_MATT=1; shift;;
 --no-egm) NO_EGM=1; shift;;
 -h|--help) usage; exit 0;;
 *) bad "Argumento inválido: $1";;
 esac
done
if ((CORE)); then NO_MATT=1; NO_EGM=1; fi
case "$AGENT" in
 opencode) BIN=opencode; GLOBAL="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"; LOCAL=.opencode;;
 claude-code) BIN=claude; GLOBAL="$HOME/.claude/skills"; LOCAL=.claude;;
 *) bad 'Use opencode ou claude-code';;
esac
DEST="$GLOBAL"
if [[ "$SCOPE" == project ]]; then
 [[ -d "$PROJECT" ]] || bad "Projeto inexistente: $PROJECT"
 PROJECT="$(cd -- "$PROJECT" && pwd -P)" || bad 'Projeto inacessível'
 DEST="$PROJECT/$LOCAL/skills"
fi
# Versão do pacote: cabeçalho desta skill (conferido contra VERSION por scripts/verify.sh na distribuição).
skill_version(){ grep -oE 'Modular SDD v[0-9]+\.[0-9]+\.[0-9]+' "$1" 2>/dev/null | head -n 1 | sed 's/.* v//'; }
PKG="$(skill_version "$HERE/SKILL.md")"
printf '\nModular SDD Doctor v%s | %s | %s\n' "${PKG:-desconhecida}" "$AGENT" "$SCOPE"
[[ -n "$PKG" ]] || report WARN 'Versão do pacote não identificada no SKILL.md do doctor'

report INFO "Destino esperado: $DEST"
if command -v "$BIN" >/dev/null 2>&1; then
 if VERSION="$("$BIN" --version 2>/dev/null)" && [[ -n "$VERSION" ]]; then report OK "$BIN: $VERSION"; else VERSION=''; report UNKNOWN "Versão de $BIN não confirmada"; fi
else VERSION=''; report ERROR "$BIN não encontrado no PATH"; fi
if command -v git >/dev/null 2>&1; then report OK "$(git --version)"; else report WARN 'Git ausente; revisão por diff e instalação externa podem falhar'; fi
# Somente caminhos que o agente diagnosticado carrega.
# OpenCode (https://opencode.ai/docs/skills/): ~/.config/opencode/skills, ~/.claude/skills, ~/.agents/skills e, no projeto, .opencode/.claude/.agents.
# Claude Code: ~/.claude/skills, .claude/skills do projeto e plugins ativos (tratados à parte).
if [[ "$AGENT" == opencode ]]; then
 ROOTS=("$DEST" "$GLOBAL" "$HOME/.claude/skills" "$HOME/.agents/skills")
 if [[ "$SCOPE" == project ]]; then ROOTS+=("$PROJECT/.opencode/skills" "$PROJECT/.claude/skills" "$PROJECT/.agents/skills"); fi
else
 ROOTS=("$DEST" "$GLOBAL")
 if [[ "$SCOPE" == project ]]; then ROOTS+=("$PROJECT/.claude/skills"); fi
fi
# Plugins ativos do Claude Code: linhas "skill|plugin|versão|caminho do SKILL.md".
PLUGIN_SKILLS=''
if [[ "$AGENT" == claude-code ]]; then
 if command -v python3 >/dev/null 2>&1 && [[ -f "$HOME/.claude/plugins/installed_plugins.json" ]]; then
  PLUGIN_SKILLS="$(python3 -I - "$HOME" "$PROJECT" <<'PY' 2>/dev/null
import json, os, sys
home, project = sys.argv[1], sys.argv[2]
def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}
enabled = {}
files = [os.path.join(home, ".claude", "settings.json")]
if project:
    files += [os.path.join(project, ".claude", n) for n in ("settings.json", "settings.local.json")]
for f in files:  # escopos mais próximos sobrescrevem os anteriores
    enabled.update(load(f).get("enabledPlugins", {}) or {})
plugins = load(os.path.join(home, ".claude", "plugins", "installed_plugins.json")).get("plugins", {})
for key, entries in plugins.items():
    if not enabled.get(key):
        continue
    for e in entries if isinstance(entries, list) else [entries]:
        root = e.get("installPath", "")
        declared = load(os.path.join(root, ".claude-plugin", "plugin.json")).get("skills")
        if isinstance(declared, list):  # o manifesto define quais skills o plugin expõe
            dirs = [os.path.normpath(os.path.join(root, d)) for d in declared if isinstance(d, str)]
        else:
            base = os.path.join(root, "skills")
            dirs = [os.path.join(base, n) for n in sorted(os.listdir(base))] if os.path.isdir(base) else []
        for d in dirs:
            skill = os.path.join(d, "SKILL.md")
            if os.path.isfile(skill):
                print("|".join([os.path.basename(d), key, str(e.get("version", "?")), skill]))
PY
)"
  [[ -n "$PLUGIN_SKILLS" ]] && report INFO 'Plugins ativos do Claude Code inspecionados (installed_plugins.json + enabledPlugins)'
 else
  report UNKNOWN 'Plugins do Claude Code não inspecionados (python3 ou installed_plugins.json ausente)'
 fi
fi
plugin_lines(){ [[ -n "$PLUGIN_SKILLS" ]] && printf '%s\n' "$PLUGIN_SKILLS" | awk -F'|' -v n="$1" '$1==n'; }
OWN=(sdd-workflow sdd-hld sdd-lld sdd-roadmap sdd-prd sdd-spec sdd-tasks sdd-plan-task sdd-implement sdd-setup sdd-doctor)
MATT=(grill-with-docs grilling domain-modeling tdd codebase-design setup-matt-pocock-skills code-review)
EGM=(egm-bootstrap egm-brainstorm egm-review egm-review-loop egm-resolve egm-drift-report)
# Candidate paths are not a claim that a given agent loads them.
inspect(){
 local name="$1" kind="$2" d path canon prev seen='|' count=0 first='' differs=0 present=0
 for d in "${ROOTS[@]}"; do
  path="$d/$name/SKILL.md"
  [[ -f "$path" ]] || continue
  canon="$(cd -- "$(dirname -- "$path")" && pwd -P)/SKILL.md" || continue
  case "$seen" in *"|$canon|"*) continue;; esac
  seen="$seen$canon|"; count=$((count+1))
  report INFO "$name encontrado: $path"
  if [[ -z "$first" ]]; then first="$canon"; elif ! cmp -s "$first" "$canon"; then differs=1; fi
  if ! grep -Eq "^name:[[:space:]]*$name[[:space:]]*$" "$path"; then report WARN "$name: metadado name não confirmado em $path"; fi
  if grep -Eq '^disable-model-invocation:[[:space:]]*true([[:space:]]|$)' "$path"; then report INFO "$name: invocação manual exigida pelo metadado em $path"; fi
 done
 local plugged=0 pname pver ppath pfirst=
 while IFS='|' read -r _ pname pver ppath; do
  [[ -n "$pname" ]] || continue
  plugged=$((plugged+1)); [[ -n "$pfirst" ]] || pfirst="${pname%%@*}"
  report OK "$name fornecido pelo plugin ativo ${pname} v${pver} (invocação: ${pname%%@*}:$name)"
  if grep -Eq '^disable-model-invocation:[[:space:]]*true([[:space:]]|$)' "$ppath"; then report INFO "$name (plugin ${pname%%@*}): invocação manual exigida pelo metadado; o usuário digita /${pname%%@*}:$name"; fi
 done <<EOF_PL
$(plugin_lines "$name")
EOF_PL
 if ((count>0 && plugged>0)); then report WARN "$name existe como skill local e no plugin ativo ($pfirst:$name); confirme nas instruções do projeto qual nome invocar"; fi
 count=$((count+plugged))
 if [[ "$kind" == core ]]; then
  if [[ ! -s "$DEST/$name/SKILL.md" ]]; then report ERROR "$name ausente ou vazio no destino esperado"; else
   report OK "$name: arquivo presente no destino"
   local v; v="$(skill_version "$DEST/$name/SKILL.md")"
   if [[ -n "$PKG" && "$v" != "$PKG" ]]; then report WARN "$name declara versão ${v:-ausente}; pacote do doctor é v$PKG"; fi
   if [[ -f "$HERE/../$name/SKILL.md" ]] && [[ "$HERE/../$name" != "$DEST/$name" ]]; then
    if ! diff -qr "$HERE/../$name" "$DEST/$name" >/dev/null 2>&1; then report WARN "$name difere da distribuição de referência; preserve e revise"; fi
   fi
  fi
 elif ((count==0)); then
  if [[ "$kind" == optional ]]; then report INFO "$name não encontrado nos caminhos inspecionados (opcional neste diagnóstico)"; else report WARN "$name não encontrado nos caminhos inspecionados"; fi
 fi
 if ((count-plugged>1)); then
  if ((differs)); then report WARN "$name: $count cópias com SKILL.md divergente; precedência desconhecida"; else report WARN "$name: $count cópias detectadas; precedência desconhecida"; fi
 fi
}
printf '\n--- Núcleo ---\n'
for n in "${OWN[@]}"; do inspect "$n" core; done
[[ ! -f "$DEST/sdd-design/SKILL.md" ]] || report WARN 'sdd-design legado ainda presente; reconcilie antes do workflow'
if [[ -f "$DEST/sdd-doctor/scripts/doctor.sh" && -f "$DEST/sdd-doctor/references/compatibility.md" ]]; then report OK 'Arquivos auxiliares do doctor presentes'; else report ERROR 'Arquivos auxiliares do doctor ausentes'; fi
printf '\n--- Matt Pocock ---\n'
kind=external; ((NO_MATT)) && kind=optional
for n in "${MATT[@]}"; do inspect "$n" "$kind"; done
inspect simplify optional
printf '\n--- EGM ---\n'
for n in "${EGM[@]}"; do inspect "$n" optional; done
STATE="${XDG_DATA_HOME:-$HOME/.local/share}/modular-sdd"
if [[ -d "$STATE/egm-opencode" ]]; then report INFO "Candidatos EGM encontrados em $STATE/egm-opencode; ativação não comprovada"; fi
if [[ "$AGENT" == claude-code && -z "$(plugin_lines egm-review)" && -d "$HOME/.claude/plugins/cache/egm" ]]; then report INFO 'Cache de plugin EGM detectado, mas o plugin não está ativo em enabledPlugins'; fi
if [[ "$AGENT" == opencode && "$VERSION" != 1.18.29 ]]; then
 report INFO 'Adaptador experimental do instalador exige 1.18.29; não há verificação de suporte de outras versões.'
fi
report UNKNOWN 'Isolamento efetivo dos revisores EGM exige verificação na sessão; não foi executada revisão.'
if ((NO_EGM)); then report INFO 'EGM não exigido neste diagnóstico; G2 continua obrigatório no Strict.'
elif [[ -n "$(plugin_lines egm-review)" ]]; then report OK 'EGM ativo como plugin; skills de invocação manual: o usuário digita o comando, o workflow fornece o texto completo.'
else report WARN 'EGM não encontrado ativo; confirme na sessão ou use revisão humana registrada no Strict.'; fi
printf '\n--- Dependências externas (versões) ---\n'
# Só plugins que fornecem skills usadas pelo Modular SDD.
if [[ -n "$PLUGIN_SKILLS" ]]; then printf '%s\n' "$PLUGIN_SKILLS" | awk -F'|' -v names=" ${MATT[*]} ${EGM[*]} simplify " 'index(names, " "$1" ") {print $2" v"$3}' | sort -u | while IFS= read -r dep; do report INFO "Plugin ativo usado pelo SDD: $dep"; done; fi
report INFO 'Skills Matt Pocock copiadas não registram versão nos arquivos; o instalador mostra o commit usado (ref padrão no README).' 
printf '\n--- Projeto ---\n'
if [[ "$SCOPE" == project ]]; then
 if command -v git >/dev/null 2>&1 && git -C "$PROJECT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then report OK 'Repositório Git detectado'; if ! git -C "$PROJECT" rev-parse --verify HEAD >/dev/null 2>&1; then report INFO 'Sem commit base; code-review pode exigir baseline'; fi; else report INFO 'Repositório Git não confirmado'; fi
 configs=0
 for f in AGENTS.md CLAUDE.md; do
  if [[ -f "$PROJECT/$f" ]]; then report INFO "$f presente"; if grep -Eq '^##[[:space:]]+Modular SDD([[:space:]]|$)' "$PROJECT/$f"; then configs=$((configs+1)); fi; fi
 done
 for f in AGENTS.md CLAUDE.md; do
  [[ -f "$PROJECT/$f" ]] || continue
  if grep -Eiq 'sem commit base|repositório sem commit' "$PROJECT/$f" && git -C "$PROJECT" rev-parse --verify HEAD >/dev/null 2>&1; then report WARN "$f afirma ausência de commit base, mas o repositório tem HEAD; atualize a instrução (estado não deve ser gravado nas instruções)"; fi
  if grep -Eiq 'nenhuma revisão executada|ainda não há comandos|até agora' "$PROJECT/$f"; then report INFO "$f contém afirmação de estado transitório; confira se continua verdadeira"; fi
 done
 if ((configs==0)); then report WARN 'Bloco Modular SDD não encontrado em AGENTS.md/CLAUDE.md; execute sdd-setup se necessário (outros caminhos são possíveis).'; elif ((configs>1)); then report WARN 'Configuração Modular SDD em ambos os arquivos; verifique duplicação'; else report OK 'Bloco Modular SDD localizado'; fi
 for f in docs/agents/issue-tracker.md docs/agents/domain.md; do if [[ -f "$PROJECT/$f" ]]; then report INFO "$f presente; conteúdo não validado"; else if ((NO_MATT)); then report INFO "$f ausente; Matt opcional neste diagnóstico"; else report WARN "$f ausente; configuração Matt pode estar pendente"; fi; fi; done
 for f in CONTEXT.md GLOSSARY.md docs/concepts_brief.md docs/hld.md docs/lld.md docs/roadmap.md docs/adr docs/features; do if [[ -e "$PROJECT/$f" ]]; then report INFO "$f presente"; else report INFO "$f ainda não existe no caminho padrão (pode ser criado quando necessário)"; fi; done
else report INFO 'Escopo global: configuração de projeto não inspecionada; use --project PATH para isso.'; fi
report UNKNOWN 'Descoberta, precedência e invocação real das skills precisam ser confirmadas pelo agente. G1–G4 não são aprovados por este script.'
printf '\nResumo: %s erro(s), %s aviso(s). Diagnóstico de arquivos, não validação ponta a ponta.\n' "$ERR" "$WARN"
if ((ERR)); then exit 1; elif ((WARN)); then exit 2; else exit 0; fi
