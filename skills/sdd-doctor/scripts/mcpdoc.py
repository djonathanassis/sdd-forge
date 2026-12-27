#!/usr/bin/env python3
"""Optional MCPDoc integration: validate project sources and render agent MCP config. Never writes files.

check  [--probe] PROJECT                          validate docs/agents/mcpdoc.json and the server entry
render --agent claude-code|opencode PROJECT       print the merged .mcp.json / opencode.json to stdout
detect PROJECT                                    list each app's direct dependencies: declared and lockfile versions
Exit: 0 ok (INFO/WARN), 1 error, 2 name conflict on render.
"""
import argparse
import json
import re
import runpy
import sys
import urllib.request
from pathlib import Path

# Pins live in the DEPENDENCIES copy shipped with sdd-doctor (synced by scripts/sync-version.py).
_DEPS = dict(l.split("=", 1) for l in (Path(__file__).resolve().parents[1] / "DEPENDENCIES").read_text().split() if "=" in l)
VERSION = _DEPS["MCPDOC_DEFAULT_VERSION"]
IMAGE = _DEPS["MCPDOC_IMAGE"]  # shortcut: image tag, not digest; pin the digest once validated on CI
RELEASE = (Path(__file__).resolve().parents[1] / "VERSION").read_text().strip()
NAME = "sdd-mcpdoc"
SOURCES = "docs/agents/mcpdoc.json"
KEYS = {"name", "llms_txt", "description"}
# $VAR without braces: Claude Code expands ${...} in .mcp.json; sh must resolve these at launch.
# OpenCode sets no project variable and either agent may start in a subdirectory: walk up to the sources file.
# --mount (not -v) so a missing source is an error instead of a directory created on the host.
SCRIPT = (
    'd="$CLAUDE_PROJECT_DIR"; [ -n "$d" ] || d="$PWD"; '
    f'while [ "$d" != / ] && [ ! -f "$d/{SOURCES}" ]; do d=$(dirname "$d"); done; '
    f'[ -f "$d/{SOURCES}" ] || {{ echo "sdd-mcpdoc: {SOURCES} não encontrado" >&2; exit 1; }}; '
    f'exec docker run --rm -i --mount "type=bind,src=$d/{SOURCES},dst=/cfg/mcpdoc.json,readonly" '
    '-v sdd-mcpdoc-uv-cache:/root/.cache/uv '
    f"{IMAGE} uvx --from mcpdoc=={VERSION} --with 'mcp<2' mcpdoc --json /cfg/mcpdoc.json --transport stdio"
)
CMD = ["sh", "-c", SCRIPT]
errors = 0


def say(level, msg):
    global errors
    errors += level == "ERROR"
    print(f"[{level}] {msg}")


def load_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError) as e:
        say("ERROR", f"JSON inválido em {path.name}: {e}")
        return None


def agent_entries(root):
    """Return [(file, server dict)] for every configured sdd-mcpdoc entry."""
    found = []
    for f, keys in ((".mcp.json", ("mcpServers",)), ("opencode.json", ("mcp", "servers"))):
        p = root / f
        if p.is_file():
            d = load_json(p)
            for k in keys:
                d = d.get(k) if isinstance(d, dict) else None
            if isinstance(d, dict) and NAME in d:
                found.append((f, d[NAME]))
    return found


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):  # mcpdoc does not follow redirects by default; neither does the probe
        return None


def probe(name, url):
    # Some sites refuse the default Python-urllib name; say who asks, never imitate a browser.
    request = urllib.request.Request(url, headers={"User-Agent": f"sdd-forge-mcpdoc/{RELEASE}"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(request, timeout=10) as r:
            if r.status != 200 or not r.read(1):
                raise OSError(f"HTTP {r.status}")
        say("OK", f"Fonte disponível: {name}")
    except Exception as ex:  # any network failure is availability, not structure
        say("WARN", f"Fonte indisponível: {name} ({ex})")


def check(root, do_probe):
    src = root / SOURCES
    entries = agent_entries(root)
    if not src.is_file():
        for f, _ in entries:
            say("ERROR", f"{f} declara {NAME}, mas {SOURCES} não existe")
        if not entries:
            say("INFO", "MCPDoc não configurado (opcional); use Context7 ou documentação oficial")
        return
    data = load_json(src)
    if data is None:
        return
    if not isinstance(data, list) or not all(isinstance(e, dict) for e in data):
        say("ERROR", f"{SOURCES} deve ser uma lista de objetos {{name, llms_txt}}")
        return
    names, urls = set(), set()
    for e in data:
        extra = set(e) - KEYS
        if extra:
            say("ERROR", f"Chaves não suportadas em {e.get('name', '?')}: {', '.join(sorted(extra))}")
        url, name = e.get("llms_txt"), e.get("name")
        before = errors
        if not isinstance(name, str) or not isinstance(url, str) or not name or not url:
            say("ERROR", "Fonte sem name ou llms_txt em texto")
            continue
        if not url.startswith("https://"):
            say("ERROR", f"Fonte deve usar https: {name}")
        if name in names or url in urls:
            say("ERROR", f"Fonte duplicada: {name} ({url})")
        names.add(name)
        urls.add(url)
        if do_probe and errors == before and not extra:
            probe(name, url)
    if not entries:
        say("WARN", f"{SOURCES} existe, mas nenhum agente declara o servidor {NAME}")
    for f, entry in entries:
        if f"mcpdoc=={VERSION}" not in json.dumps(entry):
            say("WARN", f"{NAME} em {f} não usa a versão fixada mcpdoc=={VERSION}; gere de novo com render")
    say("INFO", "Evidência estrutural; conexão do servidor e consulta pelo agente: NÃO VERIFICADO")


def render(root, agent):
    if agent == "claude-code":
        path, server = root / ".mcp.json", {"type": "stdio", "command": CMD[0], "args": CMD[1:]}
        servers = lambda d: d.setdefault("mcpServers", {})
    else:
        if (root / "opencode.jsonc").exists():
            say("ERROR", "opencode.jsonc não suportado para mesclagem automática; edite manualmente")
            return 1
        path, server = root / "opencode.json", {"type": "local", "command": CMD}
        servers = lambda d: d.setdefault("mcp", {}).setdefault("servers", {})
    if "," in str(root.resolve()):
        say("ERROR", "Caminho do projeto contém ',', incompatível com --mount do Docker")
        return 1
    data = load_json(path) if path.is_file() else {}
    if not isinstance(data, dict):
        if data is not None:
            say("ERROR", f"{path.name} deve ser um objeto JSON")
        return 1
    try:
        current = servers(data)
    except AttributeError:
        current = None
    if not isinstance(current, dict):
        say("ERROR", f"Estrutura inesperada em {path.name}; edite manualmente")
        return 1
    if NAME in current and current[NAME] != server and "sdd-mcpdoc-uv-cache" in json.dumps(current[NAME]):
        print(f"[WARN] {NAME} gerado por versão anterior será substituído; revise o diff", file=sys.stderr)
    elif NAME in current and current[NAME] != server:
        say("ERROR", f"Conflito: {NAME} já existe em {path.name} com outra configuração; nada alterado")
        return 2
    current[NAME] = server
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


def _toml(text):
    import tomllib  # Python 3.11+; ImportError becomes a WARN in _read
    return tomllib.loads(text)


def _pep503(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _mapping(data, key):
    d = data.get(key, {}) if isinstance(data, dict) else None
    if not isinstance(d, dict) or not all(isinstance(v, str) for v in d.values()):
        raise ValueError(f"'{key}' deve ser um objeto de textos")
    return d


def _pyproject(text):
    project = _toml(text).get("project", {})
    deps = project.get("dependencies", []) if isinstance(project, dict) else None
    if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
        raise ValueError("project.dependencies deve ser uma lista de textos")
    out = {}
    for x in deps:
        m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)(.*)", x)
        if not m:
            raise ValueError(f"dependência inválida: {x}")
        c = "".join(m.group(2).split()) or "*"
        out[m.group(1)] = f"{out[m.group(1)]}|{c}" if m.group(1) in out else c  # repeated name (markers): keep all
    return out


def _versions(items, key=lambda n: n):
    out = {}
    for p in items:
        if isinstance(p, dict) and isinstance(p.get("name"), str) and isinstance(p.get("version"), str):
            out.setdefault(key(p["name"]), set()).add(p["version"])
    return out


def _npm_lock(text):
    d = json.loads(text)
    if not isinstance(d, dict):
        raise ValueError("estrutura inesperada")
    pk = d.get("packages")
    if isinstance(pk, dict):  # lockfileVersion 2/3; nested node_modules are transitive
        return _versions({**v, "name": k[13:]} for k, v in pk.items()
                         if k.startswith("node_modules/") and "/node_modules/" not in k and isinstance(v, dict))
    dep = d.get("dependencies")  # lockfileVersion 1
    return _versions({**v, "name": k} for k, v in dep.items() if isinstance(v, dict)) if isinstance(dep, dict) else {}


def _composer_lock(text):
    d = json.loads(text)
    if not isinstance(d, dict):
        raise ValueError("estrutura inesperada")
    return _versions((p for k in ("packages", "packages-dev") if isinstance(d.get(k), list) for p in d[k]), str.lower)


def _toml_lock(text):
    pk = _toml(text).get("package", [])
    return _versions(pk if isinstance(pk, list) else [], _pep503)


# (manifest, declared deps, name key for lock lookup, lockfiles)
ECOSYSTEMS = (
    ("composer.json", lambda t: _mapping(json.loads(t), "require"), str.lower, (("composer.lock", _composer_lock),)),
    ("package.json", lambda t: _mapping(json.loads(t), "dependencies"), lambda n: n, (("package-lock.json", _npm_lock),)),
    ("pyproject.toml", _pyproject, _pep503, (("uv.lock", _toml_lock), ("poetry.lock", _toml_lock))),
)


def _unsafe(root, p):
    """Why p must not be read (outside the root or symlink loop), or None."""
    try:
        return None if p.resolve().is_relative_to(root) else "fora da raiz do projeto"
    except (OSError, RuntimeError):  # symlink loop: RuntimeError on Python < 3.13
        return "loop de links simbólicos"


def _read(root, app, name, parse):
    """Parsed file, or None when absent, outside the project root, unreadable or invalid (the last three warn)."""
    f = root / app / name
    label = name if app == "." else f"{app}/{name}"
    if not (f.exists() or f.is_symlink()):
        return None
    if why := _unsafe(root, f):
        say("WARN", f"{label}: {why}; não lido")
        return None
    try:
        return parse(f.read_text(encoding="utf-8"))
    except ImportError:
        say("WARN", f"{label}: tomllib indisponível (Python < 3.11); não lido")
    except (OSError, ValueError) as e:
        say("WARN", f"{label}: inválido ({e})")
    return None


def detect(root):
    root = root.resolve()
    declared = runpy.run_path(str(Path(__file__).with_name("check-apps.py")))["declared"]  # same '## Aplicações' parser
    apps = sorted({a.strip("/") or "." for a in declared(_read(root, ".", "AGENTS.md", str) or "")[1]}) or ["."]
    for app in apps:
        if why := _unsafe(root, root / app):
            say("WARN", f"{app}: {why}; não lido")
            continue
        found = False
        for manifest, parse, key, locks in ECOSYSTEMS:
            found |= (root / app / manifest).exists() or (root / app / manifest).is_symlink()
            deps = _read(root, app, manifest, parse)
            if deps is None:
                continue
            if not deps:  # e.g. only devDependencies or [tool.poetry.dependencies]: never omit silently
                say("INFO", f"{manifest if app == '.' else f'{app}/{manifest}'}: nenhuma dependência direta lida; leia o manifest manualmente")
                continue
            resolved = {}
            for lock, lparse in locks:
                for n, vs in (_read(root, app, lock, lparse) or {}).items():
                    resolved.setdefault(n, set()).update(vs)
            for name in sorted(deps, key=lambda n: (n.lower(), n)):
                vs = sorted(resolved.get(key(name), ()))
                lock = f" lock={vs[0]}" if len(vs) == 1 else f" lock=ambígua({'|'.join(vs)})" if vs else ""
                print(f"{app}: {name} {deps[name]}{lock} ({manifest})")
        if not found:
            say("INFO", f"{app}: nenhum manifest suportado; leia os manifests manualmente")
    say("INFO", "Versão declarada no manifest; lock= é a resolvida no lockfile, não prova instalação")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--probe", action="store_true")
    c.add_argument("project", type=Path)
    r = sub.add_parser("render")
    r.add_argument("--agent", required=True, choices=("claude-code", "opencode"))
    r.add_argument("project", type=Path)
    sub.add_parser("detect").add_argument("project", type=Path)
    a = ap.parse_args(argv)
    if not a.project.is_dir():
        say("ERROR", f"Projeto inexistente: {a.project}")
        return 1
    if a.cmd == "detect":
        detect(a.project)
        return 0
    if a.cmd == "check":
        check(a.project, a.probe)
        return 1 if errors else 0
    return render(a.project, a.agent)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
