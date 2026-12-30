#!/usr/bin/env python3
"""Add or remove Claude Code's own rule against reading .env in one project; called by install.sh. Never touches global settings."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

from guard import need, replace

# Native rules: bare names match at any depth, and .env.example stays readable.
RULES = ["Read(.env)", "Read(.env.local)", "Read(.env.*.local)"]


def deny_list(data):
    need(isinstance(data, dict) and isinstance(data.get("permissions", {}), dict)
         and isinstance(data.get("permissions", {}).get("deny", []), list), "permissions em formato inesperado")
    return data.get("permissions", {}).get("deny", [])


def with_deny(data, rules):
    permissions = {k: v for k, v in {**data.get("permissions", {}), "deny": rules}.items() if v or k != "deny"}
    return {k: v for k, v in {**data, "permissions": permissions}.items() if v or k != "permissions"}


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def main(action, project):
    base = Path(project) / ".claude"
    settings, backups = base / "settings.local.json", base / "modular-sdd-backups"
    for path in (base, settings, backups):
        need(not path.is_symlink(), f"{path} é link simbólico")
        need(not path.exists() or path.is_dir() == (path != settings), f"{path} tem tipo inesperado")
    raw = settings.read_bytes() if settings.exists() else None
    try:
        data = json.loads(raw) if raw is not None else {}
        rules = deny_list(data)
        encoded(data)  # valid JSON may still hold text that cannot be written back
    except ValueError as exc:
        raise ValueError(f"{settings}: {exc}") from None
    record = next(iter(sorted(backups.glob("env.*/added.json"))), None)  # present only while installed
    if action == "check":
        return
    copy = record and record.with_name(settings.name)
    original = copy.read_bytes() if record and copy.exists() else None
    if record and raw == original:  # stopped before the settings changed: nothing was installed
        record.unlink()
        record = None
    if action == "install":
        missing = [rule for rule in RULES if rule not in rules]
        if not missing:
            print("Regras de .env já presentes; nada a fazer.")
            return
        need(record is None, f"regras de .env foram removidas à mão; rode --unprotect-env antes de instalar de novo ({record})")
        backups.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(dir=backups, prefix="env."))
        (folder / ".gitignore").write_text("*\n")  # settings may hold secrets
        if raw is not None:
            shutil.copy2(settings, folder / settings.name)
        (folder / "added.json").write_text(json.dumps(missing))
        replace(settings, encoded(with_deny(data, [*rules, *missing])))
        print(f"Leitura de .env bloqueada em {settings}. Confira com /permissions em nova sessão.")
        return
    if record is None:
        print("Proteção de .env não estava instalada."
              + (" As regras de .env presentes não têm registro de instalação e continuam ativas." if set(RULES) & set(rules) else ""))
        return
    ours = json.loads(record.read_text())
    before = json.loads(original) if original is not None else {}
    if data == with_deny(before, [*deny_list(before), *ours]):  # untouched since: the original comes back byte for byte
        if original is None:
            settings.unlink()
        else:
            replace(settings, original)
    elif raw is not None:
        replace(settings, encoded(with_deny(data, [rule for rule in rules if rule not in ours])))
    record.unlink()
    print("Proteção de .env removida; demais configurações preservadas.")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (ValueError, RecursionError) as exc:  # always raised before the first write
        print(f"AVISO: proteção de .env recusada sem alterar nada: {exc}", file=sys.stderr)
        sys.exit(2)
    except OSError as exc:
        print(f"AVISO: proteção de .env: falha de leitura ou escrita, talvez no meio: {exc}. Corrija e repita o comando.", file=sys.stderr)
        sys.exit(2)
