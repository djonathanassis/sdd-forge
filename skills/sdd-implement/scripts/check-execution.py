#!/usr/bin/env python3
"""Check execution journal and captured commands, not agent compliance or authorization."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def check(record):
    if not isinstance(record, dict):
        raise ValueError("registro deve ser objeto")
    criteria, events = record["criteria"], record["events"]
    if not isinstance(criteria, list) or not criteria or not isinstance(events, list):
        raise ValueError("criteria/events inválidos")
    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())
    kinds = {}
    for c in criteria:
        cid, kind = c["id"], c["kind"]
        if not nonempty(cid) or cid in kinds or kind not in ("new", "regression", "manual"):
            raise ValueError("critério inválido/duplicado")
        kinds[cid] = kind
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)
    plan = tdd = review = bootstrap = verify = -1
    last_change = last_material = last_env = -1
    reds, greens, changed = {}, {}, set()
    allowed = {"plan", "scaffold", "tdd", "tdd-manual", "red", "change",
               "green", "manual", "review", "review-manual", "bootstrap", "verify", "handoff"}
    for n, e in enumerate(events):
        k = e["kind"]
        if k not in allowed or not nonempty(e.get("ref")):
            raise ValueError("evento sem tipo/referência válida")
        if k == "plan":
            require(n == 0, "plano deve preceder execução")
            plan = n
        else:
            require(plan == 0, "plano ausente")
        if k in ("tdd", "tdd-manual"):
            if k == "tdd-manual":
                require(nonempty(e.get("authorization")), "alternativa TDD sem autorização prévia")
            tdd = n
        if k in ("red", "green", "manual"):
            cid = e["id"]
            if cid not in kinds:
                raise ValueError("critério desconhecido")
            if k == "red":
                require(kinds[cid] == "new" and tdd >= 0 and cid not in changed,
                        f"{cid}: Red deve preceder implementação nova e seguir TDD")
                require(type(e.get("exit")) is int and e["exit"] != 0, f"{cid}: Red sem falha")
                reds[cid] = n
            elif k == "green":
                require(kinds[cid] != "manual" and tdd >= 0, f"{cid}: Green sem TDD")
                require(type(e.get("exit")) is int and e["exit"] == 0, f"{cid}: Green sem sucesso")
                if kinds[cid] == "new":
                    require(cid in changed and cid in reds, f"{cid}: novo sem Red/implementação")
                greens[cid] = n
            else:
                require(kinds[cid] == "manual", f"{cid}: evidência manual incompatível")
                greens[cid] = n
        if k in ("scaffold", "change"):
            if type(e.get("environment")) is not bool:
                raise ValueError("environment deve ser booleano")
            last_change = n
            if e["environment"]:
                last_env = n
            if k == "scaffold":
                require(not changed, "scaffold inicial deve preceder comportamento; use change para correções")
                last_material = n
            else:
                ids = e["ids"]
                if not isinstance(ids, list) or any(cid not in kinds for cid in ids) or type(e.get("material")) is not bool:
                    raise ValueError("change inválido")
                if e["material"] or e["environment"]:
                    last_material = n
                for cid in ids:
                    if kinds[cid] != "manual":
                        require(tdd >= 0, f"{cid}: alteração antes de TDD")
                    if kinds[cid] == "new" and cid not in changed:
                        require(cid in reds, f"{cid}: alteração antes de Red")
                    changed.add(cid)
                    greens.pop(cid, None)
        if k in ("review", "review-manual"):
            require(all(cid in greens for cid in kinds if kinds[cid] != "manual"),
                    "revisão antes de testes automatizados aplicáveis")
            if k == "review":
                require(isinstance(e.get("axes"), list) and set(e["axes"]) == {"Standards", "Spec"},
                        "revisão sem dois eixos")
            else:
                require(nonempty(e.get("authorization")), "revisão alternativa sem autorização")
            review = n
        if k in ("bootstrap", "verify"):
            require(type(e.get("exit")) is int and e["exit"] == 0, f"{k}: saída não comprova sucesso")
            if k == "bootstrap":
                bootstrap = n
            else:
                verify = n
        if k == "handoff":
            require(n == len(events) - 1, "handoff deve ser último")
    for cid in kinds:
        require(cid in greens, f"{cid}: evidência final ausente")
    require(review >= 0 and review > last_material, "revisão do delta final pendente")
    require(last_env < 0 or bootstrap > max(last_env, review), "bootstrap limpo final pendente")
    require(verify >= 0 and verify > max(last_change, review, bootstrap, *greens.values()),
            "verificação completa final pendente")
    require(bool(events) and events[-1]["kind"] == "handoff", "handoff ausente")
    return errors


def legacy_main():
    try:
        errors = check(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"ENTRADA INVÁLIDA: {exc}")
        return 2
    if errors:
        print("G4 PENDENTE: " + "; ".join(errors))
        return 1
    print("REGISTRO CONSISTENTE — confirme evidências reais; não é aprovação de G4.")
    return 0


# Journal mode: single writer, private temporary directory, no agent-specific hooks.
# The legacy stdin mode remains a diagnostic, never a G4 handoff.
COMMAND_EVENTS = {"red", "green", "bootstrap", "verify"}
REFERENCES = {"scaffolds", "revisao", "verificacao"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def append(path, entry, create=False):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_WRONLY | os.O_APPEND
    with os.fdopen(os.open(path, flags, 0o600), "w", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def replay(path, extra=None):
    need(path.is_file() and not path.is_symlink(), "journal ausente ou inválido")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if extra is not None:
        rows.append(extra)
    need(rows and rows[0]["type"] == "init", "init ausente")
    header = rows[0]
    record = {"criteria": header["criteria"], "events": [{"kind": "plan", "ref": header["ref"]}]}
    # Validate criterion schema immediately, even for an unfinished execution.
    check(record)
    refs, pending, active, closed, count = set(), [], None, False, 0
    for row in rows[1:]:
        typ = row["type"]
        need(not closed, "journal já encerrado")
        if typ == "reopen":
            need(active is None and not pending and record["events"][-1]["kind"] == "handoff"
                 and nonempty(row.get("ref")), "reabertura inválida")
            record["events"].pop()
            continue
        if typ == "close":
            need(active is None and not pending and not check(record)
                 and nonempty(row.get("ref")), "encerramento sem handoff consistente")
            closed = True
            continue
        need(record["events"][-1]["kind"] != "handoff", "handoff já emitido; reabra com motivo")
        if typ == "start":
            need(active is None and row["seq"] == count + 1, "comando interrompido ou fora de ordem")
            need(isinstance(row["argv"], list) and row["argv"] and nonempty(row["argv"][0]) and all(isinstance(x, str) for x in row["argv"])
                 and nonempty(row["cwd"]), "comando inválido")
            count += 1
            active = row
        elif typ == "result":
            need(active is not None and row["seq"] == active["seq"] and type(row["exit"]) is int,
                 "resultado sem comando correspondente")
            log = path.parent / f"command-{count:04}.log"
            need(log.is_file() and not log.is_symlink() and digest(log) == row["sha256"],
                 "log ausente ou alterado")
            pending.append(row)
            active = None
        elif typ == "discard":
            need(active is None and pending and any(r["exit"] != 0 for r in pending)
                 and nonempty(row.get("ref")), "descarte exige tentativa falha e motivo")
            pending.clear()
        elif typ == "event":
            need(active is None, "comando interrompido; não reconstrua resultado")
            e = dict(row["event"])
            k = e["kind"]
            need(nonempty(e.get("ref")) and k != "plan" and "exit" not in e and "receipts" not in e,
                 "evento inválido; exit/receipts são coletados pelo journal")
            if k in COMMAND_EVENTS:
                need(bool(pending), "evento sem comandos capturados")
                if k in ("red", "green"):
                    need(len(pending) == 1, "Red/Green exige um comando focalizado")
                    if k == "red":
                        need(0 < pending[0]["exit"] < 126, "Red não pode ser erro de lançamento ou interrupção")
                if k in ("bootstrap", "verify"):
                    need("verificacao" in refs, "leia verificacao antes dos comandos")
                e["exit"] = next((r["exit"] for r in pending if r["exit"] != 0), 0)
                need((e["exit"] != 0) if k == "red" else (e["exit"] == 0),
                     "resultado incompatível; registre tentativa falha e corrija")
                e["receipts"] = [r["seq"] for r in pending]
                pending.clear()
            else:
                need(not pending, "associe comandos ao evento antes de prosseguir")
            if k == "read":
                name = e["name"]
                need(name in REFERENCES, "referência desconhecida")
                if name == "verificacao":
                    need(any(item["kind"] in ("review", "review-manual") for item in record["events"]),
                         "leia verificacao após revisão")
                refs.add(name)
                continue
            if k == "scaffold":
                need("scaffolds" in refs, "leia scaffolds antes de importar")
            if k in ("review", "review-manual"):
                need("revisao" in refs, "leia revisao antes de revisar")
                if k == "review":
                    reports = e.get("reports", {})
                    need(isinstance(reports, dict) and set(reports) == {"Standards", "Spec"}
                         and all(nonempty(v) for v in reports.values())
                         and len(set(reports.values())) == 2 and e.get("blocking") is False,
                         "pareceres distintos dos dois eixos e ausência de bloqueio exigidos")
            if k == "handoff":
                errors = check({"criteria": record["criteria"], "events": record["events"] + [e]})
                need(not errors, "handoff inconsistente: " + "; ".join(errors))
            record["events"].append(e)
            check(record)  # schema validation; incomplete sequence is checked at handoff.
        else:
            raise ValueError("entrada desconhecida")
    return record, pending, active, closed, count, refs


def journal_errors(state):
    record, pending, active, _, _, _ = state
    errors = check(record)
    if pending or active is not None:
        errors.append("comando sem associação ou interrompido")
    return errors


def journal_main():
    parser = argparse.ArgumentParser(description="Registro incremental de execução SDD (Python 3.10+)")
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "event", "run", "discard", "check", "reopen", "close"):
        p = sub.add_parser(action)
        p.add_argument("journal", type=Path)
        if action == "run":
            p.add_argument("argv", nargs=argparse.REMAINDER)
        if action in ("discard", "reopen"):
            p.add_argument("ref")
        if action == "close":
            p.add_argument("state", choices=("ATENDIDO", "PENDENTE", "BLOQUEADO"))
            p.add_argument("ref")
    args = parser.parse_args()
    path = args.journal.absolute()
    try:
        need(path.parent.is_dir() and not (path.parent.stat().st_mode & 0o077)
             and not path.is_symlink(), "use journal em diretório temporário privado (mktemp -d)")
        if args.action == "init":
            data = json.load(sys.stdin)
            need(nonempty(data.get("ref")), "referência ao plano apresentada é obrigatória")
            check({"criteria": data["criteria"], "events": [{"kind": "plan", "ref": data["ref"]}]})
            append(path, {"type": "init", "criteria": data["criteria"], "ref": data["ref"]}, create=True)
            print(f"JOURNAL INICIADO: {path}")
            return 0
        state = replay(path)
        record, pending, active, closed, count, refs = state
        if args.action == "check":
            errors = journal_errors(state)
            if errors:
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            print("JOURNAL CONSISTENTE — confirme evidências reais; não é aprovação de G4.")
            return 0
        need(not closed, "journal já encerrado")
        if args.action == "run":
            argv = args.argv
            if argv and argv[0] == "--":
                argv = argv[1:]
            need(argv and active is None and record["events"][-1]["kind"] != "handoff",
                 "comando ausente, interrompido ou após handoff")
            seq = count + 1
            start = {"type": "start", "seq": seq, "argv": argv, "cwd": os.getcwd()}
            replay(path, start)
            append(path, start)
            log = path.parent / f"command-{seq:04}.log"
            with os.fdopen(os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
                try:
                    code = subprocess.run(argv, stdout=stream, stderr=subprocess.STDOUT).returncode
                    if code < 0:
                        code = 128 - code
                except OSError as exc:
                    stream.write(str(exc).encode("utf-8", errors="replace"))
                    code = 127
            append(path, {"type": "result", "seq": seq, "exit": code, "sha256": digest(log)})
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 16384))
                print(stream.read().decode("utf-8", errors="replace"))
            print(f"COMANDO {seq}: exit={code}; log={log}")
            return code
        if args.action == "event":
            entry = {"type": "event", "event": json.load(sys.stdin)}
        elif args.action in ("discard", "reopen"):
            entry = {"type": args.action, "ref": args.ref}
        elif args.action == "close":
            need(nonempty(args.ref), "fundamente a decisão do workflow")
            if args.state != "ATENDIDO":
                print(f"G4 {args.state}: {args.ref}")
                return 1
            if journal_errors(state):
                print("G4 PENDENTE: journal incompleto; não encerre")
                return 1
            entry = {"type": "close", "ref": args.ref}
        replay(path, entry)
        append(path, entry)
        print("G4 ATENDIDO — decisão registrada pelo workflow; não autoriza Git." if args.action == "close"
              else "EVENTO REGISTRADO")
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        print(f"ENTRADA INVÁLIDA: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(journal_main() if len(sys.argv) > 1 else legacy_main())
