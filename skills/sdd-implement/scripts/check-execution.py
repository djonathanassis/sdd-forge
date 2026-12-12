#!/usr/bin/env python3
"""Check execution journal and captured commands, not agent compliance or authorization."""
import argparse
from datetime import datetime, timezone
import stat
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
    reds, greens, changed, ever_green = {}, {}, set(), set()
    allowed = {"plan", "scaffold", "tdd", "tdd-manual", "red", "change",
               "green", "regression", "prepare", "manual", "review", "review-manual", "bootstrap", "verify", "handoff"}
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
                require(cid not in ever_green, f"{cid}: use regressão após o primeiro Green")
                greens[cid] = n
                ever_green.add(cid)
            else:
                require(kinds[cid] == "manual", f"{cid}: evidência manual incompatível")
                greens[cid] = n
        if k == "regression":
            ids = e["ids"]
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or any(cid not in kinds for cid in ids):
                raise ValueError("ids de regressão inválidos")
            require(tdd >= 0 and type(e.get("exit")) is int and e["exit"] == 0, "regressão sem teste bem-sucedido")
            for cid in ids:
                require(kinds[cid] == "regression" or cid in ever_green,
                        f"{cid}: regressão não substitui primeiro Red/Green ou evidência manual")
                greens[cid] = n
                ever_green.add(cid)
        if k == "prepare":
            require(not changed and not greens and review < 0 and type(e.get("exit")) is int and e["exit"] == 0,
                    "preparação inicial fora de ordem ou sem sucesso")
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
COMMAND_EVENTS = {"red", "green", "regression", "prepare", "bootstrap", "verify"}
TARGET_EVENTS = {"review-start", "review", "review-manual", "bootstrap", "verify", "handoff"}
REFERENCES = {"scaffolds", "revisao", "verificacao"}


class JournalError(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise JournalError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_root(cwd=None):
    result = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True)
    need(result.returncode == 0, "fingerprint exige worktree Git; alternativa manual autorizada se indisponível")
    return Path(os.fsdecode(result.stdout.rstrip(b"\n"))).resolve()


def fingerprint(root):
    """Hash tracked and nonignored untracked working files, not index blobs."""
    need(git_root(root) == root, "raiz Git original mudou")
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
                            capture_output=True)
    need(result.returncode == 0, "não foi possível inventariar o worktree")
    h = hashlib.sha256()
    for raw in sorted(set(result.stdout.split(b"\0")) - {b""}):
        path = root / os.fsdecode(raw)
        need(path.is_relative_to(root) and path.resolve().is_relative_to(root),
             "caminho fora do worktree; use alternativa autorizada")
        h.update(len(raw).to_bytes(8, "big") + raw)
        try:
            info = path.lstat()
        except FileNotFoundError:
            h.update(b"missing\0")
            continue
        need(stat.S_ISREG(info.st_mode) and not any(parent.is_symlink() for parent in path.parents if parent != root and parent.is_relative_to(root)),
             "fingerprint não suporta symlink, submódulo ou arquivo especial; use alternativa autorizada")
        h.update(b"file\0" + bytes([bool(info.st_mode & 0o111)]) + bytes.fromhex(digest(path)))
        after = path.lstat()
        need((info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode) ==
             (after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode),
             "arquivo mudou durante fingerprint; repita com worktree estável")
    return h.hexdigest()


def valid_target(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def append(path, entry, create=False):
    entry = dict(entry, at=datetime.now(timezone.utc).isoformat())
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_WRONLY | os.O_APPEND
    with os.fdopen(os.open(path, flags, 0o600), "w", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def reject(path, action, reason, error_type):
    """Best-effort private diagnostic, never a receipt."""
    try:
        if path.is_file() and not path.is_symlink() and not (path.parent.stat().st_mode & 0o077):
            rejected = path.parent / "rejections.jsonl"
            if not rejected.is_symlink():
                append(rejected, {"type": "rejection", "action": action, "reason": reason,
                                  "error_type": error_type}, create=not rejected.exists())
    except OSError:
        pass


def replay(path, extra=None):
    need(path.is_file() and not path.is_symlink(), "journal ausente ou inválido")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if extra is not None:
        rows.append(extra)
    need(rows and rows[0]["type"] == "init", "init ausente")
    header = rows[0]
    need(header.get("schema") == 2 and nonempty(header.get("root")),
         "journal anterior sem fingerprint; preserve-o, não reconstrua evidências")
    review_start = reviewed = verified = None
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
                 and nonempty(row.get("ref")) and row.get("target") == verified, "encerramento sem handoff consistente")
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
            if "verificacao" in refs:
                need(valid_target(active.get("target")) and valid_target(row.get("target")),
                     "comando final sem fingerprint")
            pending.append(dict(row, before=active.get("target")))
            active = None
        elif typ == "discard":
            need(active is None and pending and nonempty(row.get("ref")), "descarte exige tentativa capturada e motivo")
            pending.clear()
        elif typ == "event":
            need(active is None, "comando interrompido; não reconstrua resultado")
            e = dict(row["event"])
            k = e["kind"]
            target = e.get("target")
            if k in TARGET_EVENTS:
                need(valid_target(target), "evento sem fingerprint")
            need(nonempty(e.get("ref")) and k != "plan" and "exit" not in e and "receipts" not in e,
                 "evento inválido; exit/receipts são coletados pelo journal")
            if k in COMMAND_EVENTS:
                if k == "green":
                    need(not any((item["kind"] == "green" and item.get("id") == e.get("id")) or
                                 (item["kind"] == "regression" and e.get("id") in item.get("ids", []))
                                 for item in record["events"]), "Green já registrado; use regression")
                if k == "regression":
                    ids = e.get("ids")
                    need(isinstance(ids, list) and bool(ids) and all(isinstance(cid, str) for cid in ids),
                         "regression exige ids")
                    kinds = {c["id"]: c["kind"] for c in record["criteria"]}
                    prior = {item["id"] for item in record["events"] if item["kind"] == "green"}
                    prior.update(cid for item in record["events"] if item["kind"] == "regression" for cid in item["ids"])
                    need(len(set(ids)) == len(ids) and all(kinds.get(cid) == "regression" or
                         (kinds.get(cid) == "new" and cid in prior) for cid in ids),
                         "regression não substitui primeiro Green nem evidência manual")
                need(bool(pending), "evento sem comandos capturados")
                if k in ("red", "green"):
                    need(len(pending) == 1, "Red/Green exige um comando focalizado")
                    if k == "red":
                        need(0 < pending[0]["exit"] < 126, "Red não pode ser erro de lançamento ou interrupção")
                if k in ("bootstrap", "verify"):
                    need("verificacao" in refs, "leia verificacao antes dos comandos")
                    need(target == reviewed and all(r.get("before") == target == r.get("target") for r in pending),
                         "alvo mudou desde revisão ou durante comandos finais; revise e verifique novamente")
                e["exit"] = next((r["exit"] for r in pending if r["exit"] != 0), 0)
                need((e["exit"] != 0) if k == "red" else (e["exit"] == 0),
                     "resultado incompatível; registre tentativa falha e corrija")
                e["receipts"] = [r["seq"] for r in pending]
                pending.clear()
            else:
                need(not pending, "associe comandos ao evento antes de prosseguir")
            if k == "review-start":
                need("revisao" in refs, "leia revisao antes de iniciar revisão")
                events = record["events"]
                covered = set()
                for item in events:
                    if item["kind"] == "change":
                        covered.difference_update(item["ids"])
                    elif item["kind"] == "green":
                        covered.add(item["id"])
                    elif item["kind"] == "regression":
                        covered.update(item["ids"])
                need(all(c["id"] in covered for c in record["criteria"] if c["kind"] != "manual"),
                     "revisão exige evidência automatizada dos critérios afetados")
                review_start = target
                reviewed = verified = None
                refs.discard("verificacao")
                continue
            if k == "read":
                name = e["name"]
                need(name in REFERENCES, "referência desconhecida")
                if name == "verificacao":
                    need(reviewed is not None,
                         "leia verificacao após revisão")
                refs.add(name)
                continue
            if k == "scaffold":
                need("scaffolds" in refs, "leia scaffolds antes de importar")
                if e.get("environment"):
                    need(any(item["kind"] == "prepare" for item in record["events"]),
                         "scaffold de ambiente exige preparação capturada")
            if k in ("review", "review-manual"):
                need("revisao" in refs, "leia revisao antes de revisar")
                need(review_start is not None and target == review_start,
                     "alvo alterado durante revisão ou review-start ausente; reinvoque revisão")
                reviewed = target
                review_start = None
                if k == "review":
                    reports = e.get("reports", {})
                    need(isinstance(reports, dict) and set(reports) == {"Standards", "Spec"}
                         and all(nonempty(v) for v in reports.values())
                         and len(set(reports.values())) == 2 and e.get("blocking") is False,
                         "pareceres distintos dos dois eixos e ausência de bloqueio exigidos")
            if k == "verify":
                verified = target
            if k == "handoff":
                need(target == reviewed == verified, "alvo atual não corresponde à revisão/verificação")
                errors = check({"criteria": record["criteria"], "events": record["events"] + [e]})
                need(not errors, "handoff inconsistente: " + "; ".join(errors))
            record["events"].append(e)
            check(record)  # schema validation; incomplete sequence is checked at handoff.
        else:
            raise ValueError("entrada desconhecida")
    return record, pending, active, closed, count, refs, reviewed, verified


def journal_errors(state, root):
    record, pending, active, _, _, _, reviewed, verified = state
    errors = check(record)
    if pending or active is not None:
        errors.append("comando sem associação ou interrompido")
    if record["events"][-1]["kind"] == "handoff" and not (fingerprint(root) == reviewed == verified):
        errors.append("worktree mudou após revisão/verificação; reabra e revalide")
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
            root = git_root()
            need(Path.cwd().resolve() == root, "inicie journal na raiz Git do projeto")
            need(not path.parent.resolve().is_relative_to(root), "journal deve ficar fora do worktree")
            append(path, {"type": "init", "schema": 2, "root": str(root), "criteria": data["criteria"], "ref": data["ref"]}, create=True)
            print(f"JOURNAL INICIADO: {path}")
            return 0
        state = replay(path)
        record, pending, active, closed, count, refs, reviewed, verified = state
        root = Path(json.loads(path.read_text(encoding="utf-8").splitlines()[0])["root"])
        need(root.is_dir(), "worktree original indisponível")
        if args.action == "check":
            errors = journal_errors(state, root)
            if errors:
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            print(f"JOURNAL CONSISTENTE — alvo={verified}; confirme evidências reais; não é aprovação de G4.")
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
            if "verificacao" in refs:
                start["target"] = fingerprint(root)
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
            result = {"type": "result", "seq": seq, "exit": code, "sha256": digest(log)}
            if "target" in start:
                result["target"] = fingerprint(root)
            append(path, result)
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 16384))
                print(stream.read().decode("utf-8", errors="replace"))
            print(f"COMANDO {seq}: exit={code}; log={log}")
            return code
        if args.action == "event":
            event = json.load(sys.stdin)
            need("target" not in event, "fingerprint é coletado pelo journal, não declarado")
            if event["kind"] in TARGET_EVENTS:
                event["target"] = fingerprint(root)
            entry = {"type": "event", "event": event}
        elif args.action in ("discard", "reopen"):
            entry = {"type": args.action, "ref": args.ref}
        elif args.action == "close":
            need(nonempty(args.ref), "fundamente a decisão do workflow")
            if args.state != "ATENDIDO":
                print(f"G4 {args.state}: {args.ref}")
                return 1
            errors = journal_errors(state, root)
            if errors:
                reject(path, "close", "; ".join(errors), "PendingEvidence")
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            entry = {"type": "close", "ref": args.ref, "target": fingerprint(root)}
        replay(path, entry)
        append(path, entry)
        print("G4 ATENDIDO — decisão registrada pelo workflow; não autoriza Git." if args.action == "close"
              else "EVENTO REGISTRADO")
        if args.action == "event" and "target" in entry["event"]:
            print(f"ALVO SHA-256: {entry['event']['target']}")
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, RuntimeError) as exc:
        # Rejections are diagnostic, not accepted evidence; do not copy input or argv.
        if args.action not in ("init", "check"):
            reject(path, args.action, str(exc) if isinstance(exc, JournalError) else "entrada ou operação inválida",
                   type(exc).__name__)
        print(f"ENTRADA INVÁLIDA: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(journal_main() if len(sys.argv) > 1 else legacy_main())
