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
    """One message per line; collected so a single run lists every deviation."""


def read(path):
    """Drop comments and code blocks, keeping line numbers."""
    blank = lambda m: "\n" * m[0].count("\n")
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    return re.sub(r"(?ms)^ *(\x60{3,}|~{3,})[^\n]*\n.*?^ *\1 *$", blank, text)


def section(text, title, level):
    """Section body, padded with blank lines so its line numbers match the file."""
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
    return "\n" * (matches[0] + 1) + "\n".join(body)


def table(path, text, header):
    """Rows as (line number, cells)."""
    lines = [(n, line.strip()) for n, line in enumerate(text.splitlines(), 1) if line.strip()]
    def cells(line):
        if not line.startswith("|") or not line.endswith("|") or r"\|" in line:
            return None
        return [part.strip() for part in line[1:-1].split("|")]
    if not lines or cells(lines[0][1]) != header:
        n, found = lines[0] if lines else (len(text.splitlines()), "seção vazia")
        reason = "tabela não canônica" if lines and cells(found) is None else "cabeçalho/tabela ausente: " + header[0]
        raise Unsupported(f"{path}:{n}: {reason}; "
                          f"esperado | {' | '.join(header)} |; encontrado {found}")
    sep = cells(lines[1][1]) if len(lines) > 1 else None
    if len(lines) < 3 or sep is None or len(sep) != len(header) or not all(re.fullmatch(r":?-{3,}:?", x) for x in sep):
        raise Unsupported(f"{path}:{lines[min(1, len(lines) - 1)][0]}: separador inválido ou tabela sem linhas")
    rows = [(n, cells(line)) for n, line in lines[2:]]
    bad = [f"{path}:{n}: linha incompleta ou formato não suportado; esperado {len(header)} células preenchidas, "
           "sem pipe interno nem texto fora da tabela" for n, row in rows
           if row is None or len(row) != len(header) or not all(row)]
    if bad:
        raise Unsupported("\n".join(bad))
    return rows


def ids(value, pattern):
    values = [v.strip() for v in value.split(",")]
    if not all(re.fullmatch(pattern, v) for v in values):
        raise Unsupported("lista de IDs não canônica; esperado IDs separados por vírgula; encontrado " + value)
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


def task_data(path, text, task_id, level, raw):
    problems, deps, local, origins = [], [], [], []
    def attempt(n, action, *args):
        try:
            return action(*args)
        except Unsupported as exc:
            problems.append(f"{path}:{n}: {task_id}: {exc}")
            return None
    fields = [(n, m[1]) for n, line in enumerate(text.splitlines(), 1)
              if (m := re.match(r"- Bloqueada por: (.+)$", line))]
    top = next((n for n, line in enumerate(text.splitlines(), 1) if line.strip()), 1)
    if len(fields) != 1:
        problems.append(f"{path}:{top}: {task_id}: dependências ausentes/ambíguas; "
                        "esperado uma linha - Bloqueada por: <IDs ou Nenhuma>")
    elif fields[0][1].strip().lower() != "nenhuma":
        deps = attempt(fields[0][0], ids, fields[0][1], TASK) or []
    criteria = attempt(top, section, text, "Critérios de aceite", level)
    attempt(top, evidence_heading, raw, task_id, level)  # close --task requires it
    for n, line in enumerate((criteria or "").splitlines(), 1):
        if not line.strip():
            continue
        m = re.fullmatch(r"- \[[ xX]\] (" + LOCAL + r") — (.+) \(Origem: (.+)\)", line.strip())
        if not m:
            problems.append(f"{path}:{n}: {task_id}: critério fora do formato canônico; "
                            f"esperado - [ ] {task_id}-CA01 — <texto> (Origem: CA-001); encontrado {line.strip()}")
            continue
        local.append(m[1])
        if m[3] != "técnica":
            origins.extend(attempt(n, ids, m[3], CA) or [])
    if criteria is not None and not local and not problems:
        problems.append(f"{path}:{top}: {task_id}: sem critérios locais")
    if problems:
        raise Unsupported("\n".join(problems))
    return deps, local, origins


def check(requirements, index=None, plan=None):
    errors, problems = [], []
    def attempt(path, action, *args):
        try:
            return action(*args)
        except (Unsupported, OSError, UnicodeError) as exc:
            problems.append(str(exc) if str(exc).startswith(f"{path}:") else f"{path}: {exc}")
            return None
    req = attempt(requirements, lambda: table(requirements, section(read(requirements), "Critérios de aceitação", 3),
                  ["ID", "História/requisito/regra", "Condição e resultado esperado"]))
    problems += [f"{requirements}:{n}: IDs de CA da feature não canônicos; esperado CA-001; encontrado {row[0]}"
                 for n, row in req or [] if not re.fullmatch(CA, row[0])]
    expected = [row[0] for _, row in req or []]
    errors += ["CA duplicado: " + v for v in duplicates(expected)]
    if index is None:
        if plan is not None:
            problems.append("plano exige índice de tarefas")
        if problems:
            raise Unsupported("\n".join(problems))
        return errors, []
    source = attempt(index, read, index) or ""
    rows = attempt(index, lambda: table(index, section(source, "Índice e ordem", 2),
                   ["ID", "Título", "Link (quando individualizada)", "Ordem / onda estrutural"]))
    graph, locals_by_task, covered, paths = {}, {}, set(), set()
    root = index.parent.resolve()
    individual_ids = set()
    diverged = False
    for n, (task_id, title, link, wave) in rows or []:
        if not re.fullmatch(TASK, task_id):
            problems.append(f"{index}:{n}: ID de tarefa não canônico; esperado F001-T001; encontrado {task_id}")
            continue
        if task_id in graph:
            errors.append("tarefa duplicada: " + task_id)
            continue
        graph[task_id] = set()
        if link == "—":
            heads = re.findall(r"(?m)^### (" + re.escape(task_id) + r" — .+)$", source)
            if len(heads) != 1:
                problems.append(f"{index}:{n}: {task_id}: tarefa Standard não localizada; esperado ### {task_id} — <título>")
                continue
            path, body, level = index, section(source, heads[0], 3), 4
        else:
            individual_ids.add(task_id)
            match = re.fullmatch(r"\[[^\]]+\]\((tasks/[^()\s]+/task\.md)\)", link)
            if not match:
                problems.append(f"{index}:{n}: {task_id}: link individual não canônico; "
                                f"esperado [texto](tasks/<pasta>/task.md); encontrado {link}")
                continue
            path = (root / match[1]).resolve()
            if not path.is_relative_to(root / "tasks") or path in paths:
                problems.append(f"{index}:{n}: {task_id}: link fora da área ou repetido")
                continue
            paths.add(path)
            body, level = attempt(path, read, path), 2
            if body is None:
                continue
            if not re.match(r"^# " + re.escape(task_id) + r" — .+", body):
                actual = re.match(r"^# (" + TASK + r") — .+", body)
                found = actual[1] if actual else "cabeçalho não canônico"
                errors.append(f"{task_id}: ID do documento diverge do índice: "
                              f"{path.relative_to(root)} (encontrado {found})")
                # Do not derive coverage/waves using the wrong task's evidence.
                diverged = True
                continue
        data = attempt(path, task_data, path, body, task_id, level, path.read_text(encoding="utf-8"))
        if data is None:
            continue
        deps, local, origins = data
        errors += [task_id + ": critério local de outra tarefa " + v for v in local
                   if re.match(TASK + r"-", v) and not v.startswith(task_id + "-")]
        graph[task_id] = set(deps)
        locals_by_task[task_id] = set(local)
        covered.update(origins)
        errors += [task_id + ": critério local duplicado " + v for v in duplicates(local)]
        errors += [task_id + ": dependência duplicada " + v for v in duplicates(deps)]
        if req is not None:
            errors += [task_id + ": origem desconhecida " + v for v in sorted(set(origins) - set(expected))]
    plan_rows = None
    if plan is not None:
        body = attempt(plan, read, plan) or ""
        m = re.match(r"^# Plano — (" + TASK + r"):", body)
        if not m or rows is not None and m[1] not in graph:
            problems.append(f"{plan}:1: plano sem tarefa canônica no índice; esperado # Plano — F001-T001: <título>")
        plan_rows = attempt(plan, lambda: table(plan, section(body, "2. Critérios e verificação", 2),
                            ["Critério local", "Método e cenário (Dado/Quando/Então)", "Seam", "Teste / evidência prevista"]))
    if problems:  # coverage, waves and plan would be invented from unread parts
        raise Unsupported("\n".join(problems + errors))
    if diverged:
        return errors, []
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
    if plan_rows is not None:
        actual = []
        for n, row in plan_rows:
            annotated = re.match(r"(" + LOCAL + r")\s*[^\w\s-]", row[0])
            actual.append(annotated[1] if annotated else row[0])
            if annotated:
                errors.append(f"{plan}:{n}: plano: use somente o ID na primeira coluna; "
                              f"esperado {annotated[1]}; encontrado {row[0]}")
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
        for line in str(exc).splitlines() or [repr(exc)]:
            print("NÃO VERIFICADO:", line, file=sys.stderr)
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
