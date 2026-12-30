#!/usr/bin/env python3
"""Read-only inventory for sdd-setup: what each app and the project already configure. Offline; never writes files.

Prints names only, never values, URLs, headers or hook commands: these files may hold secrets.
Not a secret scanner: a credential used as a name (an MCP server, for example) is printed, unless it looks like a URL.
"""
import json
import os
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_MCPDOC = runpy.run_path(str(HERE / "mcpdoc.py"))
unsafe, toml = _MCPDOC["_unsafe"], _MCPDOC["_toml"]
declared = runpy.run_path(str(HERE / "check-apps.py"))["declared"]

PARSED = ("composer.json", "package.json", "pyproject.toml")
# Only marks a folder as an application; other languages are listed for manual reading.
MANIFEST = re.compile(r"composer\.json|package\.json|deno\.jsonc?|pyproject\.toml|requirements.*\.txt|setup\.py|Pipfile|go\.mod|Cargo\.toml|pom\.xml"
                      r"|build\.gradle(\.kts)?|build\.sbt|Gemfile|mix\.exs|pubspec\.yaml|Package\.swift|CMakeLists\.txt|.+\.(cs|fs|vb)proj")
CONFIG = re.compile(r"\.[\w.-]+|.+\.(config\.\w+|neon|toml|ini|cfg|ya?ml|jsonc?|xml|dist|mod)|Makefile|Dockerfile|Gemfile|Rakefile|Justfile")
SKIP = {"node_modules", "vendor", "venv", "target", "dist", "build", "__pycache__"}
DEPTH = 4  # shortcut: deeper applications are only read when declared; raise if real monorepos need it
# (agent, folder, kind, extensions; None = subfolders with SKILL.md)
FOLDERS = (("Claude Code", ".claude/skills", "skills", None), ("Claude Code", ".claude/agents", "agentes", (".md",)),
           ("Claude Code", ".claude/commands", "comandos", (".md",)), ("OpenCode", ".opencode/skills", "skills", None),
           ("OpenCode", ".opencode/skill", "skills", None), ("OpenCode", ".opencode/agents", "agentes", (".md",)),
           ("OpenCode", ".opencode/agent", "agentes", (".md",)), ("OpenCode", ".opencode/plugins", "plugins", (".js", ".ts", "")),
           ("OpenCode", ".opencode/plugin", "plugins", (".js", ".ts", "")), ("Agentes", ".agents/skills", "skills", None))


def show(name):
    return name if re.fullmatch(r"[@\w.][\w@./+-]{0,79}", name) and "//" not in name else "<nome omitido>"


def emit(where, kind, names):
    if names:
        print(f"{where}: {kind}: {', '.join(sorted({show(str(n)) for n in names}))}")


def table(data, *keys):
    for key in keys:
        data = data.get(key) if isinstance(data, dict) else None
    return data if isinstance(data, dict) else {}


def read(root, path, parse):
    """Parsed object, or None; the reason never quotes the file."""
    label = path.relative_to(root)
    if not (path.exists() or path.is_symlink()):
        return None
    if why := unsafe(root, path):
        print(f"[WARN] {label}: {why}; não lido")
        return None
    try:
        if not path.is_file():  # a FIFO would block the read
            raise ValueError
        data = parse(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except ImportError:
        print(f"[WARN] {label}: exige Python 3.11+; leia manualmente")
        return None
    except (OSError, ValueError, RecursionError):
        pass
    print(f"[WARN] {label}: ilegível ou inválido")
    return None


def requirements(items):
    found = (re.match(r"\s*([A-Za-z0-9][\w.-]*)", x) for x in items if isinstance(x, str)) if isinstance(items, list) else ()
    return {m[1] for m in found if m}


def manifests(root, folder, where):
    names = sorted(p.name for p in folder.iterdir() if p.is_file() or p.is_symlink())
    for name in names:
        if MANIFEST.fullmatch(name) and name not in PARSED:
            print(f"[INFO] {where}: {show(name)} não interpretado; leia manualmente")
    for name, main, dev in (("composer.json", "require", "require-dev"), ("package.json", "dependencies", "devDependencies")):
        if data := read(root, folder / name, json.loads):
            emit(where, f"dependências ({name})", table(data, main))
            emit(where, f"desenvolvimento ({name})", table(data, dev))
            emit(where, f"comandos ({name})", table(data, "scripts"))
    name = "pyproject.toml"
    if data := read(root, folder / name, toml):
        poetry = table(data, "tool", "poetry")
        dev = set(table(poetry, "dev-dependencies"))
        for group in (*table(data, "dependency-groups").values(), *table(data, "project", "optional-dependencies").values()):
            dev |= requirements(group)
        for group in table(poetry, "group").values():
            dev |= set(table(group, "dependencies"))
        emit(where, f"dependências ({name})", requirements(table(data, "project").get("dependencies")) | set(table(poetry, "dependencies")))
        emit(where, f"desenvolvimento ({name})", dev)
        emit(where, f"ferramentas em [tool] ({name})", table(data, "tool"))
    emit(where, "arquivos", [n for n in names if CONFIG.fullmatch(n) or MANIFEST.fullmatch(n)])


def resources(root, base, where):
    for agent, folder, kind, extensions in FOLDERS:
        path = base / folder
        if not path.is_dir() or unsafe(root, path):
            continue
        emit(f"{where}: {agent}", f"{kind} ({folder})", [p.name if extensions is None else p.stem for p in path.iterdir()
             if ((p / "SKILL.md").is_file() if extensions is None else p.suffix in extensions)])
    for name in (".claude/settings.json", ".claude/settings.local.json"):
        if data := read(root, base / name, json.loads):
            hooks = []
            for event, entries in table(data, "hooks").items():
                matchers = [e.get("matcher") for e in entries if isinstance(e, dict)] if isinstance(entries, list) else []
                hooks += [f"{show(event)}[{m}]" if isinstance(m, str) and re.fullmatch(r"[\w|*.]{1,80}", m) else show(event) for m in matchers]
            if hooks:
                print(f"{where}: Claude Code: hooks ({name}): {', '.join(sorted(set(hooks)))}")
            emit(f"{where}: Claude Code", f"plugins ({name})", [k for k, on in table(data, "enabledPlugins").items() if on is True])
    if data := read(root, base / ".mcp.json", json.loads):
        emit(f"{where}: Claude Code", "MCPs (.mcp.json)", table(data, "mcpServers"))
    for name in ("opencode.json", "opencode.jsonc", ".opencode/opencode.json", ".opencode/opencode.jsonc"):
        if data := read(root, base / name, json.loads):
            servers = table(data, "mcp")
            emit(f"{where}: OpenCode", f"MCPs ({name})", {k for k in servers if k != "servers"} | set(table(servers, "servers")))
            emit(f"{where}: OpenCode", f"agentes ({name})", table(data, "agent"))
            plugins = data.get("plugin")
            emit(f"{where}: OpenCode", f"plugins ({name})", [p for p in plugins if isinstance(p, str)] if isinstance(plugins, list) else [])


def found_apps(root):
    for folder, subfolders, files in os.walk(root):
        path = Path(folder)
        deep = len(path.relative_to(root).parts) >= DEPTH
        subfolders[:] = [] if deep else sorted(d for d in subfolders if d not in SKIP and not d.startswith("."))
        if any(MANIFEST.fullmatch(f) for f in files):
            yield path.relative_to(root).as_posix()


def main(root):
    root = root.resolve()
    agents = root / "AGENTS.md"
    try:
        text = agents.read_text(encoding="utf-8") if agents.is_file() and not unsafe(root, agents) else ""
    except (OSError, ValueError):
        text = ""
        print("[WARN] AGENTS.md: ilegível; aplicações declaradas não conferidas")
    listed = sorted({a.strip("/") or "." for a in declared(text)[1]})
    found = list(found_apps(root))
    if not found:
        print("[INFO] nenhum manifest reconhecido; use a stack do HLD ou pergunte")
    for app in found:
        if app != "." and app not in listed:
            print(f"[INFO] {app}: manifest fora de '## Aplicações'; confirme se é uma aplicação")
    for app in sorted({".", *listed, *found}):
        folder = root / app
        if why := unsafe(root, folder):
            print(f"[WARN] {app}: {why}; não lido")
        elif not folder.is_dir():
            print(f"[WARN] {app}: pasta declarada não encontrada")
        else:
            try:
                manifests(root, folder, "raiz" if app == "." else app)
                resources(root, folder, "projeto" if app == "." else app)
            except OSError:
                print(f"[WARN] {app}: pasta sem permissão de leitura; inventário incompleto")
    workflows = root / ".github/workflows"
    if workflows.is_dir() and not unsafe(root, workflows):
        emit("projeto", "CI", [p.name for p in workflows.iterdir() if p.suffix in (".yml", ".yaml")])
    print("[INFO] Arquivos do projeto: configurado não prova uso nem disponibilidade; recursos pessoais e da sessão são conferidos pelo agente")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        print("[ERROR] uso: inventory.py PROJETO (pasta existente)")
        sys.exit(1)
    main(Path(sys.argv[1]))
