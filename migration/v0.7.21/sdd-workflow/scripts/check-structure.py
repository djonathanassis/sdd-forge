#!/usr/bin/env python3
"""Read-only structural checks for the v0.7.19 canonical Markdown format."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

CA = r"CA-?\d+"
TASK = r"F\d+-T\d+"
LOCAL = r"(?:" + TASK + r"-)?" + CA


class Unsupported(ValueError):
    pass


def read(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"(?ms)^ *(\x60{3,}|~{3,})[^\n]*\n.*?^ *\1 *$", "", text)
    return text


def section(text, title, level):
    heading = "#" * level + " " + title
    lines = text.splitlines()
    matches = [i for i, line in enumerate(lines) if line.strip() == heading]
    if len(matches) != 1:
        raise Unsupported("seção ausente/ambígua: " + heading)
    body = []
    for line in lines[matches[0] + 1:]:
        if re.match(r"^#{1," + str(level) + r"} ", line):
            break
        body.append(line)
    return "\n".join(body)


def table(text, header):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    def cells(line):
        if not line.startswith("|") or not line.endswith("|") or r"\|" in line:
            raise Unsupported("tabela não canônica")
        return [part.strip() for part in line[1:-1].split("|")]
    if len(lines) < 3 or cells(lines[0]) != header:
        raise Unsupported("cabeçalho/tabela ausente: " + header[0])
    sep = cells(lines[1])
    if len(sep) != len(header) or not all(re.fullmatch(r":?-{3,}:?", x) for x in sep):
        raise Unsupported("separador inválido")
    rows = [cells(line) for line in lines[2:]]
    if any(len(row) != len(header) or not all(row) for row in rows):
        raise Unsupported("linha incompleta ou formato não suportado")
    return rows


def ids(value, pattern):
    values = [v.strip() for v in value.split(",")]
    if not all(re.fullmatch(pattern, v) for v in values):
        raise Unsupported("lista de IDs não canônica: " + value)
    return values


def duplicates(values):
    return sorted(v for v, n in Counter(values).items() if n > 1)


def evidence_heading(raw, task_id, level):
    """Same predicate as delivery_normalized (check-execution.py), on the unstripped file."""
    lines, top = raw.splitlines(keepends=True), level - 1
    start = [i for i, line in enumerate(lines)
             if re.match("^" + "#" * top + " " + re.escape(task_id) + r"(?:\s|$)", line)]
    heading = "#" * level + " Evidências e bloqueios"
    if len(start) == 1:
        end = next((i for i in range(start[0] + 1, len(lines))
                    if re.match(r"^ {0,3}#{1," + str(top) + r"}(?:\s|$)", lines[i])), len(lines))
        if sum(line.rstrip("\r\n") == heading for line in lines[start[0] + 1:end]) == 1:
            return
    raise Unsupported("seção ausente/ambígua: " + heading)


def task_data(text, task_id, level, raw):
    fields = re.findall(r"(?m)^- Bloqueada por: (.+)$", text)
    if len(fields) != 1:
        raise Unsupported(task_id + ": dependências ausentes/ambíguas")
    deps = [] if fields[0].strip().lower() == "nenhuma" else ids(fields[0], TASK)
    try:
        criteria = section(text, "Critérios de aceite", level)
        evidence_heading(raw, task_id, level)  # close --task requires it
    except Unsupported as exc:
        raise Unsupported(task_id + ": " + str(exc)) from exc
    local, origins = [], []
    for line in criteria.splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"- \[[ xX]\] (" + LOCAL + r") — (.+) \(Origem: (.+)\)", line.strip())
        if not m:
            raise Unsupported(task_id + ": critério fora do formato canônico")
        local.append(m[1])
        if m[3] != "técnica":
            origins.extend(ids(m[3], CA))
    if not local:
        raise Unsupported(task_id + ": sem critérios locais")
    return deps, local, origins


def check(requirements, index=None, plan=None):
    errors = []
    req = table(section(read(requirements), "Critérios de aceitação", 3),
                ["ID", "História/requisito/regra", "Condição e resultado esperado"])
    expected = [row[0] for row in req]
    if not all(re.fullmatch(CA, v) for v in expected):
        raise Unsupported("IDs de CA da feature não canônicos")
    errors += ["CA duplicado: " + v for v in duplicates(expected)]
    if index is None:
        if plan is not None:
            raise Unsupported("plano exige índice de tarefas")
        return errors, []
    source = read(index)
    rows = table(section(source, "Índice e ordem", 2),
                 ["ID", "Título", "Link (quando individualizada)", "Ordem / onda estrutural"])
    graph, locals_by_task, covered, paths = {}, {}, set(), set()
    root = index.parent.resolve()
    individual_ids = set()
    for task_id, title, link, wave in rows:
        if not re.fullmatch(TASK, task_id):
            raise Unsupported("ID de tarefa não canônico: " + task_id)
        if task_id in graph:
            errors.append("tarefa duplicada: " + task_id)
            continue
        if link == "—":
            heads = re.findall(r"(?m)^### (" + re.escape(task_id) + r" — .+)$", source)
            if len(heads) != 1:
                raise Unsupported(task_id + ": tarefa Standard não localizada")
            body = section(source, heads[0], 3)
            level = 4
            raw = index.read_text(encoding="utf-8")
        else:
            individual_ids.add(task_id)
            match = re.fullmatch(r"\[[^\]]+\]\((tasks/[^()\s]+/task\.md)\)", link)
            if not match:
                raise Unsupported(task_id + ": link individual não canônico")
            path = (root / match[1]).resolve()
            if not path.is_relative_to(root / "tasks") or path in paths:
                raise Unsupported(task_id + ": link fora da área ou repetido")
            paths.add(path)
            body = read(path)
            raw = path.read_text(encoding="utf-8")
            if not re.match(r"^# " + re.escape(task_id) + r" — .+", body):
                actual = re.match(r"^# (" + TASK + r") — .+", body)
                found = actual[1] if actual else "cabeçalho não canônico"
                errors.append(f"{task_id}: ID do documento diverge do índice: "
                              f"{path.relative_to(root)} (encontrado {found})")
                # Do not derive coverage/waves using the wrong task's evidence.
                return errors, []
            level = 2
        deps, local, origins = task_data(body, task_id, level, raw)
        errors += [task_id + ": critério local de outra tarefa " + v for v in local
                   if re.match(TASK + r"-", v) and not v.startswith(task_id + "-")]
        graph[task_id] = set(deps)
        locals_by_task[task_id] = set(local)
        covered.update(origins)
        errors += [task_id + ": critério local duplicado " + v for v in duplicates(local)]
        errors += [task_id + ": dependência duplicada " + v for v in duplicates(deps)]
        errors += [task_id + ": origem desconhecida " + v for v in sorted(set(origins) - set(expected))]
    inline = re.findall(r"(?m)^### (" + TASK + r") — ", source)
    errors += ["tarefa inline duplicada: " + v for v in duplicates(inline)]
    errors += ["tarefa inline sem índice: " + v for v in sorted(set(inline) - graph.keys())]
    errors += ["tarefa em duas fontes: " + v for v in sorted(set(inline) & individual_ids)]
    for task_id, deps in graph.items():
        errors += [task_id + ": dependência inexistente " + v for v in sorted(deps - graph.keys())]
    errors += ["CA sem cobertura: " + v for v in sorted(set(expected) - covered)]
    pending = {k: set(v) for k, v in graph.items()}
    waves = []
    while pending:
        wave = sorted(k for k, deps in pending.items() if not deps)
        if not wave:
            errors.append("ciclo ou dependência não resolvida: " + ", ".join(sorted(pending)))
            break
        waves.append(wave)
        pending = {k: deps - set(wave) for k, deps in pending.items() if k not in wave}
    if plan is not None:
        body = read(plan)
        m = re.match(r"^# Plano — (" + TASK + r"):", body)
        if not m or m[1] not in locals_by_task:
            raise Unsupported("plano sem tarefa canônica no índice")
        rows = table(section(body, "2. Critérios e verificação", 2),
                     ["Critério local", "Método e cenário (Dado/Quando/Então)", "Seam", "Teste / evidência prevista"])
        actual = [row[0] for row in rows]
        expected_local = locals_by_task[m[1]]
        errors += ["plano: critério duplicado " + v for v in duplicates(actual)]
        errors += ["plano: critério ausente " + v for v in sorted(expected_local - set(actual))]
        errors += ["plano: critério desconhecido " + v for v in sorted(set(actual) - expected_local)]
    return errors, waves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", type=Path, required=True, help="PRD ou spec dona dos CA")
    parser.add_argument("--tasks", type=Path, help="tasks.md canônico; omita para conferir apenas requisitos antes de G1")
    parser.add_argument("--plan", type=Path, help="plano da tarefa elegível, quando existente")
    args = parser.parse_args()
    try:
        errors, waves = check(args.requirements, args.tasks, args.plan)
    except (Unsupported, OSError, UnicodeError, RuntimeError) as exc:
        print("NÃO VERIFICADO:", exc, file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print("ERRO:", error, file=sys.stderr)
        return 1
    if args.tasks is None:
        print("Estrutura dos requisitos verificada: formato e IDs dos CA; não verifica cobertura por tarefa.")
    else:
        print("Estrutura verificada: IDs, cobertura referencial, dependências e plano quando fornecido.")
        print("Ondas estruturais (todos os nós, não elegibilidade):", waves)
    print("Não verifica semântica, decisões compartilhadas, aprovações, testes ou G0–G4.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
