#!/usr/bin/env python3
"""Optional MCPDoc integration: validate project sources and render agent MCP config. Never writes files.

check  [--probe] PROJECT                          validate docs/agents/mcpdoc.json and the server entry
render --agent claude-code|opencode PROJECT       print the merged .mcp.json / opencode.json to stdout
Exit: 0 ok (INFO/WARN), 1 error, 2 name conflict on render.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

# Pins live in the DEPENDENCIES copy shipped with sdd-doctor (synced by scripts/sync-version.py).
_DEPS = dict(l.split("=", 1) for l in (Path(__file__).resolve().parents[1] / "DEPENDENCIES").read_text().split() if "=" in l)
VERSION = _DEPS["MCPDOC_DEFAULT_VERSION"]
IMAGE = _DEPS["MCPDOC_IMAGE"]  # shortcut: image tag, not digest; pin the digest once validated on CI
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
    try:
        with urllib.request.build_opener(_NoRedirect).open(url, timeout=10) as r:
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


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--probe", action="store_true")
    c.add_argument("project", type=Path)
    r = sub.add_parser("render")
    r.add_argument("--agent", required=True, choices=("claude-code", "opencode"))
    r.add_argument("project", type=Path)
    a = ap.parse_args(argv)
    if not a.project.is_dir():
        say("ERROR", f"Projeto inexistente: {a.project}")
        return 1
    if a.cmd == "check":
        check(a.project, a.probe)
        return 1 if errors else 0
    return render(a.project, a.agent)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
