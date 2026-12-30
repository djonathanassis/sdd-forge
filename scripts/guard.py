#!/usr/bin/env python3
"""Install or remove the edit guard of one project; called by install.sh. Never touches global settings."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

ADAPTERS = Path(__file__).resolve().parents[1] / "adapters"
sys.dont_write_bytecode = True  # a cache inside the skill would look like a changed installation
sys.path.insert(0, str(ADAPTERS.parent / "skills/sdd-implement/scripts"))
from guard_status import HOOK, fixed_profile  # noqa: E402


def need(ok, message):
    if not ok:
        raise ValueError(message)


def parsed(raw):
    data = json.loads(raw) if raw is not None else {}
    need(isinstance(data, dict) and isinstance(data.get("hooks", {}), dict)
         and isinstance(data.get("hooks", {}).get("PreToolUse", []), list), "hooks em formato inesperado")
    return data


def added(data):
    hooks = data.get("hooks", {})
    return {**data, "hooks": {**hooks, "PreToolUse": [*hooks.get("PreToolUse", []), HOOK]}}


def removed(data):
    hooks = dict(data["hooks"], PreToolUse=[h for h in data["hooks"]["PreToolUse"] if h != HOOK])
    hooks = {k: v for k, v in hooks.items() if v or k != "PreToolUse"}
    return {k: v for k, v in dict(data, hooks=hooks).items() if v or k != "hooks"}


def replace(path, raw):
    """Atomic, so an interruption never leaves half a settings file."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    with os.fdopen(handle, "wb") as stream:
        stream.write(raw)
    if path.exists():
        shutil.copymode(path, temporary)
    else:
        os.chmod(temporary, 0o644)
    os.replace(temporary, path)


def main(action, agent, project):
    if action == "wanted":  # default of a first installation: only a project fixed in Light goes without
        sys.exit(int(fixed_profile(project) == "light"))
    base = Path(project) / {"claude-code": ".claude", "opencode": ".opencode"}[agent]
    name = {"claude-code": "hooks/sdd-guard.py", "opencode": "plugins/sdd-guard.js"}[agent]
    source, target, settings = ADAPTERS / agent / Path(name).name, base / name, base / "settings.local.json"
    backups = base / "modular-sdd-backups"
    for path in (base, target.parent, target, backups, *([settings] if agent == "claude-code" else [])):
        need(not path.is_symlink(), f"{path} é link simbólico")
        need(not path.exists() or path.is_dir() == (path in (base, target.parent, backups)), f"{path} tem tipo inesperado")
    # shortcut: only the current adapter is recognized; keep earlier versions when the adapter first changes
    need(not target.exists() or target.read_bytes() == source.read_bytes(), f"{target} foi alterado; revise e remova você mesmo")
    raw = data = None
    if agent == "claude-code":
        raw = settings.read_bytes() if settings.exists() else None
        try:
            data = parsed(raw)
        except ValueError as exc:
            raise ValueError(f"{settings}: {exc}") from None
        ours = data.get("hooks", {}).get("PreToolUse", []).count(HOOK)
        need(json.dumps(data.get("hooks", {})).count("sdd-guard") == ours <= 1, f"{settings} tem um hook sdd-guard alterado ou outra menção a ele em hooks; revise e remova você mesmo")
    if action == "check":
        return
    if action == "install":
        merged = json.dumps(added(data), ensure_ascii=False, indent=2).encode() + b"\n" if data is not None else None
        if raw is not None and not ours:
            backups.mkdir(parents=True, exist_ok=True)
            folder = Path(tempfile.mkdtemp(dir=backups, prefix="guard."))
            (folder / ".gitignore").write_text("*\n")  # settings may hold secrets
            shutil.copy2(settings, folder / settings.name)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            replace(target, source.read_bytes())
        if agent == "claude-code" and not ours:  # last: the hook must find its script
            replace(settings, merged)
        print(f"Guard instalado: {target}. Vale em nova sessão; para desligar, inicie o agente com SDD_GUARD=off.")
        return
    if agent == "claude-code" and ours:
        # The untouched original comes back byte for byte; otherwise only our entry leaves.
        copies = sorted(backups.glob("guard.*"), key=lambda p: p.stat().st_mtime_ns, reverse=True)
        original = next(((c / settings.name).read_bytes() if (c / settings.name).exists() else None
                         for c in copies[:1]), b"{}")
        if copies and added(parsed(original)) == data:
            if original is None:
                settings.unlink()
            else:
                replace(settings, original)
        elif not removed(data):  # nothing was there before, or nothing is left
            settings.unlink()
        else:
            replace(settings, (json.dumps(removed(data), ensure_ascii=False, indent=2) + "\n").encode())
    existed = target.exists()
    target.unlink(missing_ok=True)
    if existed and not any(target.parent.iterdir()):
        target.parent.rmdir()
    print("Guard removido; demais configurações preservadas." if existed else "Guard não estava instalado.")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (ValueError, RecursionError) as exc:  # always raised before the first write
        print(f"AVISO: guard recusado sem alterar nada: {exc}", file=sys.stderr)
        sys.exit(2)
    except OSError as exc:
        print(f"AVISO: guard: falha de leitura ou escrita, talvez no meio: {exc}. Corrija e repita o comando.", file=sys.stderr)
        sys.exit(2)
