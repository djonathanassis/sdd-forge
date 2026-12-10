# SDD Forge: discovery of older distribution snapshots (Bash 3.2+).
# Sourced by install.sh. ROOT, RELEASE, DEST and upgrade_known are supplied there.
# v0.6 is handled separately by archive_legacy, after other modules are installed.
migration_candidates() {
  local snapshot label major minor patch suffix current_major current_minor current_patch
  IFS=. read -r current_major current_minor current_patch <<< "$RELEASE"
  for snapshot in "$ROOT"/migration/v*; do
    [[ -d "$snapshot" && ! -L "$snapshot" ]] || continue
    label="${snapshot##*/}"
    [[ "$label" != v0.6 ]] || continue
    [[ "$label" =~ ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*))?(-[a-zA-Z0-9_-]+)?$ ]] || continue
    major="${BASH_REMATCH[1]}"; minor="${BASH_REMATCH[2]}"
    patch="${BASH_REMATCH[4]:-0}"; suffix="${BASH_REMATCH[5]:-}"
    # Numeric comparison and ordering; never migrate from the current or a future version.
    if (( major > current_major || (major == current_major && minor > current_minor) || (major == current_major && minor == current_minor && patch >= current_patch) )); then
      continue
    fi
    printf '%s %s %s %s %s\n' "$major" "$minor" "$patch" "${suffix:--}" "$label"
  done | LC_ALL=C sort -k1,1nr -k2,2nr -k3,3nr -k4,4r -k5,5r | awk '{print $5}'
}

migrate_skill() {
  local name="$1" ver target="$DEST/$1"
  [[ -d "$target" && ! -L "$target" ]] || return 0
  [[ -z "$(find "$target" -type l -print -quit)" ]] || return 0
  if diff -qr "$ROOT/skills/$name" "$target" >/dev/null 2>&1; then return 0; fi
  while IFS= read -r ver; do
    [[ -n "$ver" ]] || continue
    [[ -d "$target" ]] || break
    upgrade_known "$name" "$ver"
  done < <(migration_candidates)
  return 0
}
