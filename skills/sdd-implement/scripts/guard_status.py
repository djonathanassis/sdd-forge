#!/usr/bin/env python3
"""Read-only: is the edit guard of this project installed and switched on? Everything that depends on the agent is here.

It reads files and the environment; it does not prove that the running session loaded the guard.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HOOK = {"matcher": "Edit|Write|NotebookEdit",
        "hooks": [{"type": "command", "command": "python3",
                   "args": ["-B", "${CLAUDE_PROJECT_DIR}/.claude/hooks/sdd-guard.py"],
                   "timeout": 30, "onFailure": "block"}]}
# Agent folder: (agent, adapter, SHA-256 of the adapter); a test keeps them equal to adapters/.
ADAPTERS = {".claude": ("claude-code", "hooks/sdd-guard.py", "a241541515db8e4af7fc7fa2714e6508fe5c5bf5cd8bb31aebf64a5e8ef40691"),
            ".opencode": ("opencode", "plugins/sdd-guard.js", "f245d263da3edc6c15fff0fa7a667f234cbe90ee6de0007813df904f5878f187")}
ACTIVE = "ativo"


def settings(path):
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(data, dict):
        raise ValueError("formato inesperado")
    return data


def status(base):
    """(state, what to say); base is the agent folder of the project, such as PROJECT/.claude."""
    base = Path(base)
    if base.name not in ADAPTERS:
        return "sem adaptador", f"não há guard para {base.name or base}"
    agent, name, sha = ADAPTERS[base.name]
    command = f"./install.sh --agent {agent} --project {base.parent} --with-guard"
    wrong = f"revise {base} e repita, na cópia do SDD Forge: {command}"
    try:
        script = hashlib.sha256((base / name).read_bytes()).hexdigest() if (base / name).exists() else None
        hooks, off = agent != "claude-code", False
        if agent == "claude-code":
            user = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "settings.json"
            files = [settings(path) for path in (base / "settings.local.json", base / "settings.json")]
            for data in files:
                entries = data.get("hooks", {}).get("PreToolUse", [])
                if HOOK in entries:
                    hooks = True
                elif "sdd-guard" in json.dumps(entries):
                    return "incorreto", "o hook do guard foi alterado; " + wrong
            if script is None and not hooks:
                return "ausente", f"instale na cópia do SDD Forge: {command}"
            off = next((data["disableAllHooks"] for data in (*files, settings(user)) if "disableAllHooks" in data), False)
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):  # never quotes the file: it may hold secrets
        return "incorreto", "configuração do agente ilegível; " + wrong
    if script is None and agent != "claude-code":
        return "ausente", f"instale na cópia do SDD Forge: {command}"
    if script != sha or not hooks:
        return "incorreto", "falta o hook ou o script, ou o script é de outra versão; " + wrong
    if off or os.environ.get("SDD_GUARD") == "off":
        return "desligado", "retire disableAllHooks das configurações ou SDD_GUARD=off do ambiente e abra nova sessão"
    return ACTIVE, "pela configuração; a sessão em uso não foi conferida"


def fixed_profile(project):
    """Minimum profile that AGENTS.md fixes, read by the verifier's own rule; None when none or unclear."""
    sys.dont_write_bytecode = True  # a cache inside the skill would look like a changed installation
    spec = importlib.util.spec_from_file_location("check_execution", Path(__file__).with_name("check-execution.py"))
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    try:
        return verifier.project_policy(Path(project))[0]
    except (verifier.JournalError, OSError):
        return None


if __name__ == "__main__":
    state, detail = status(sys.argv[1])
    optional = state in ("ausente", "sem adaptador") and fixed_profile(Path(sys.argv[1]).parent) != "strict"
    print(f"[{'OK' if state == ACTIVE else 'INFO' if optional else 'WARN'}] Guard {state}: {detail}")
