#!/usr/bin/env python3
"""Read-only structural check of apps/ governance. Proves layout only, never that an agent loaded the files."""
import re
import sys
from pathlib import Path

out, errors = [], 0


def say(level, msg):
    global errors
    errors += level == "ERROR"
    out.append(f"[{level}] {msg}")


def declared(text):
    m = re.search(r"^## Aplicações\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return None, []
    body = m.group(1)
    mode = re.search(r"^Modo:\s*(Greenfield|Brownfield)\s*$", body, re.M)
    return (mode.group(1) if mode else None), re.findall(r"^- `([^`]+)`", body, re.M)


def main(root):
    root = Path(root)
    g = root / "AGENTS.md"
    if not g.is_file():
        say("ERROR", "AGENTS.md global ausente na raiz")
        return
    mode, apps = declared(g.read_text())
    if not apps:
        say("INFO", "Nenhuma aplicação declarada em '## Aplicações'; verificação de apps/ não aplicável")
    for a in apps:
        a = a.strip("/")
        if mode == "Greenfield" and not a.startswith("apps/"):
            say("ERROR", f"Aplicação Greenfield fora de apps/: {a}")
        if not (root / a / "AGENTS.md").is_file():
            level = "ERROR" if mode == "Greenfield" else "WARN"
            say(level, f"Aplicação declarada sem AGENTS.md: {a}")
    known = {a.strip("/") for a in apps}
    if apps:
        for f in sorted((root / "apps").glob("*/AGENTS.md")):
            rel = f.parent.relative_to(root).as_posix()
            if rel not in known:
                say("WARN", f"AGENTS.md em aplicação não declarada: {rel}")
    for f in [g, root / "CLAUDE.md", *root.glob("apps/*/AGENTS.md"), *root.glob("apps/*/CLAUDE.md")]:
        if f.is_file():
            for ref in re.findall(r"^@(\S+)\s*$", f.read_text(), re.M):
                if not (f.parent / ref).exists():
                    say("ERROR", f"Referência inválida em {f.relative_to(root)}: @{ref}")
    say("INFO", "Evidência estrutural apenas; carregamento efetivo pelo agente: NÃO VERIFICADO")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: check-apps.py PROJETO")
    main(sys.argv[1])
    print("\n".join(out))
    sys.exit(1 if errors else 0)
