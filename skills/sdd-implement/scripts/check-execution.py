#!/usr/bin/env python3
"""Check execution journal and captured commands, not agent compliance or authorization."""
import argparse
from datetime import datetime, timezone
import fcntl
import stat
import hashlib
import json
import os
import re
import shlex
from pathlib import Path
import subprocess
import sys
import time
import unicodedata


def check(record, final=True, coverage=None):
    if not isinstance(record, dict):
        raise JournalError("registro deve ser objeto")
    criteria, events = record["criteria"], record["events"]
    if not isinstance(criteria, list) or not criteria or not isinstance(events, list):
        raise JournalError("criteria/events inválidos")
    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())
    kinds = {}
    for c in criteria:
        cid, kind = c["id"], c["kind"]
        if not nonempty(cid) or cid in kinds or kind not in ("new", "regression", "manual", "environment"):
            raise JournalError("critério inválido/duplicado")
        kinds[cid] = kind
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)
    plan = tdd = review = bootstrap = verify = -1
    last_change = last_material = last_env = -1
    reds, greens, changed, ever_green = {}, {}, set(), set()
    # Successive slices: fresh = Green not followed by any change; armed = test written while fresh;
    # cycle = reopened and not yet Green. reds = accepted Red refs per criterion, newest last.
    # implemented never reopens: it guards preparation/scaffold. used = refs of completed cycles.
    armed, cycle, implemented, used, red_refs, fresh = set(), set(), False, set(), {}, set()
    born_rejected = set()  # new criteria whose typed Red passed and was rejected: reclassification candidates
    ever_red, reclassified = set(), set()
    # Green proven in the abandoned journal this one continues: a fresh regression run is enough.
    ever_green.update(record.get("inherited", ()))
    changed.update(ever_green)
    fresh.update(ever_green)  # so a new slice may start with its own Red
    # New environment journals distinguish initial preparation from product writes.
    # Keep the original scaffold guard and historical preparation ordering.
    environment_prepare = record.get("environment_prepare", False)
    preparation_closed = False
    late_environment = False  # environment files changed and nothing was proven since: another application may be prepared
    allowed = {"plan", "scaffold", "tdd", "tdd-manual", "red", "change",
               "green", "regression", "prepare", "test-write", "red-reject", "red-reject-receipt", "preflight", "environment-check", "manual", "review", "review-blocked", "review-manual", "bootstrap", "verify", "handoff", "reclassify"}
    for n, e in enumerate(events):
        k = e["kind"]
        if k not in allowed or not nonempty(e.get("ref")):
            raise JournalError("evento sem tipo/referência válida")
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
                raise JournalError("critério desconhecido")
            if k == "red":
                require(kinds[cid] == "new" and tdd >= 0 and (cid not in changed or cid in armed),
                        f"{cid}: Red deve preceder implementação nova e seguir TDD; " + (
                            f"{cid} é {kinds[cid]} e Red só existe para CA new: use a prova desse tipo ou, se há comportamento "
                            "novo, abandon e novo init com o CA como new" if kinds[cid] != "new" else
                            "falta o evento tdd: invoque a skill e registre tdd" if tdd < 0 else
                            f"o código de {cid} já foi alterado neste journal: conclua com "
                            + ("regression" if cid in ever_green and cid not in cycle else "Green")
                            + " e, para a próxima fatia, registre test-write e o Red antes do código"))
                require(type(e.get("exit")) is int and e["exit"] != 0, f"{cid}: Red sem falha")
                if cid in armed:
                    armed.discard(cid)
                    changed.discard(cid)
                    if cid in ever_green:
                        cycle.add(cid)
                if cid in cycle:
                    require((cid, k, e["ref"]) not in used, f"{cid}: novo ciclo exige referência distinta")
                reds.setdefault(cid, []).append(e["ref"])
                red_refs.setdefault(cid, set()).add(e["ref"])
                ever_red.add(cid)
            elif k == "green":
                require(kinds[cid] in ("new", "regression") and tdd >= 0, f"{cid}: Green sem TDD ou CA funcional")
                require(type(e.get("exit")) is int and e["exit"] == 0, f"{cid}: Green sem sucesso")
                require(cid not in reclassified, f"{cid}: reclassificado exige regressão tipada, não Green")
                if kinds[cid] == "new":
                    require(cid in changed and cid in reds, f"{cid}: novo sem Red/implementação")
                require(cid not in ever_green or cid in cycle, f"{cid}: use regressão após o primeiro Green")
                if cid in cycle:
                    require((cid, k, e["ref"]) not in used, f"{cid}: novo ciclo exige referência distinta")
                greens[cid] = n
                ever_green.add(cid)
                fresh.add(cid)
                reds.pop(cid, None)
                used.update((cid, "red", ref) for ref in red_refs.pop(cid, ()))
                used.add((cid, "green", e["ref"]))
                cycle.discard(cid)
                armed.discard(cid)
            else:
                if kinds[cid] == "manual":
                    greens[cid] = n
                else:  # adds to the automated evidence, never replaces it
                    require(cid in greens and nonempty(e.get("by")) and nonempty(e.get("how")),
                            f"{cid}: evidência manual incompatível; em CA automatizado ela só complementa: "
                            "registre depois da prova automatizada, com --by e --how")
        if k == "environment-check":
            ids = e["ids"]
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or any(kinds.get(cid) != "environment" for cid in ids):
                raise JournalError("environment-check exige CA de ambiente em --ca, sem repetição; recebido: " + ", ".join(
                    f"{cid} ({kinds.get(cid, 'desconhecido')})" for cid in ids or ())
                    + ". CA new usa red e green; regression, regression; manual, manual")
            require(type(e.get("exit")) is int and e["exit"] == 0, "verificação de ambiente sem sucesso")
            for cid in ids:
                greens[cid] = n
        if k == "regression":
            ids = e["ids"]
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or any(cid not in kinds for cid in ids):
                raise JournalError("ids de regressão inválidos")
            require(tdd >= 0 and type(e.get("exit")) is int and e["exit"] == 0, "regressão sem teste bem-sucedido")
            for cid in ids:
                require(kinds[cid] == "regression" or cid in ever_green,
                        f"{cid}: regressão não substitui primeiro Red/Green ou evidência manual")
                require(cid not in cycle, f"{cid}: ciclo aberto exige Red/Green; regressão não substitui")
                armed.discard(cid)
                greens[cid] = n
                ever_green.add(cid)
                fresh.add(cid)
        if k == "prepare":
            if environment_prepare:
                require((late_environment and not reds) or (not preparation_closed and not greens and review < 0),
                        "preparação inicial encerrada; confira a ordem e revalide alterações posteriores (outra aplicação: "
                        "sem Red em aberto, registre antes change --environment yes com os arquivos dela)")
                require(type(e.get("exit")) is int and e["exit"] == 0,
                        "preparação inicial sem sucesso")
            else:
                require(not implemented and not greens and review < 0 and type(e.get("exit")) is int and e["exit"] == 0,
                        "preparação inicial fora de ordem ou sem sucesso")
        if k in ("red", "green", "regression", "environment-check", "manual",
                 "review", "review-blocked", "review-manual", "bootstrap", "verify", "handoff"):
            preparation_closed = True
            late_environment = False
        if k in ("red-reject", "red-reject-receipt"):
            ids = e["ids"]
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or any(cid not in kinds for cid in ids):
                raise JournalError("red-reject exige critérios conhecidos")
            if e.get("unproven"):
                pass  # superseded failed attempt: only its retry obligation goes, cycle state unchanged
            elif e.get("born_green"):
                armed.difference_update(ids)  # only the pending attempt goes; accepted Reds stay
                born_rejected.update(e["born_green"])
            else:
                for cid in ids:
                    require(cid not in changed and (cid in cycle or cid in reds),
                            f"{cid}: rejeite Red antes de implementar")
                    accepted = reds.get(cid)
                    if accepted:  # drop only the newest accepted Red
                        ref = accepted.pop()
                        if accepted:
                            if ref not in accepted:
                                red_refs.get(cid, set()).discard(ref)
                            continue
                    reds.pop(cid, None)
                    red_refs.pop(cid, None)  # rejected attempts may be repeated
                    if cid in cycle:
                        cycle.discard(cid)
                        changed.add(cid)
        if k == "reclassify":
            # Only escape from a first cycle whose behavior already exists: new -> regression,
            # authorized, before any accepted Red, change or Green. Gates stay those of regression.
            cid = e.get("id")
            if cid not in kinds:
                raise JournalError("critério desconhecido")
            ok = (kinds[cid] == "new" and cid in born_rejected and nonempty(e.get("authorization"))
                  and not cycle and not ({cid} & (changed | ever_green | ever_red)))
            require(ok, f"{cid}: reclassificação exige CA new nascido verde e rejeitado, sem Red aceito,"
                        " alteração, Green ou ciclo aberto, com autorização")
            if ok:
                kinds[cid] = "regression"
                reclassified.add(cid)
        if k == "test-write":
            ids = e["ids"]
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or any(kinds.get(cid) not in ("new", "regression") for cid in ids):
                raise JournalError("test-write exige critérios automatizáveis")
            require(tdd >= 0, "escrita de teste antes de TDD")
            last_change = last_material = n
            born_rejected.difference_update(ids)  # a rewritten test needs a new attempt
            for cid in ids:
                greens.pop(cid, None)
                if cid not in changed:
                    reds.pop(cid, None)
                if cid in fresh and cid not in cycle:
                    armed.add(cid)
        if k == "preflight":
            require(type(e.get("exit")) is int and e["exit"] == 0, "preflight sem sucesso")
        if k in ("scaffold", "change"):
            if type(e.get("environment")) is not bool:
                raise JournalError("environment deve ser booleano")
            last_change = n
            if e["environment"]:
                last_env = n
                late_environment = True
                for cid, criterion_kind in kinds.items():
                    if criterion_kind == "environment":
                        greens.pop(cid, None)
            if k == "scaffold":
                require(not implemented, "scaffold inicial deve preceder comportamento; use change para correções")
                last_material = n
            else:
                ids = e["ids"]
                if not isinstance(ids, list) or any(cid not in kinds for cid in ids) or type(e.get("material")) is not bool:
                    raise JournalError("change inválido")
                if e["material"] or e["environment"]:
                    last_material = n
                structural = e.get("structural", False)
                if structural is not False and (structural is not True or ids or not e["material"] or e["environment"]):
                    raise JournalError("change --structural é material, sem CA e sem ambiente")
                # Only explicit changes of environment criteria leave initial
                # preparation open. This is a declaration, not code classification.
                if (ids or e["material"] or e["environment"]) and not structural and not (
                        e["environment"] and ids and all(kinds[cid] == "environment" for cid in ids)):
                    preparation_closed = True
                for cid in ids:
                    if kinds[cid] in ("new", "regression"):
                        require(tdd >= 0, f"{cid}: alteração antes de TDD")
                    if kinds[cid] == "new" and cid not in changed:
                        require(cid in reds, f"{cid}: alteração antes de Red; esqueleto que não atende ao critério: change --structural")
                    if e["material"]:
                        armed.discard(cid)
                    elif cid in reds and cid not in changed:
                        armed.add(cid)  # a dependency, not the implementation: the slice may still need another Red
                    changed.add(cid)
                    implemented = True
                    greens.pop(cid, None)
                # An undeclared material delta may be the implementation of any criterion.
                if ids:
                    fresh.difference_update(ids)
                elif e["material"] or e["environment"]:
                    born_rejected.clear()  # may implement any criterion
                    for cid, criterion_kind in kinds.items():
                        if criterion_kind == "environment":
                            greens.pop(cid, None)
                    require(structural or not cycle, "change material sem ids com ciclo reaberto; identifique os CA")
                    if not structural:  # the next Red itself proves that a skeleton brought no behavior
                        fresh.clear()
                        if e["material"]:
                            armed.clear()
        if k in ("review", "review-blocked", "review-manual"):
            require(all(cid in greens for cid in kinds if kinds[cid] != "manual"),
                    "revisão antes de testes automatizados aplicáveis")
            if k in ("review", "review-blocked"):
                require(isinstance(e.get("axes"), list) and set(e["axes"]) == {"Standards", "Spec"},
                        "revisão sem dois eixos")
            else:
                require(nonempty(e.get("authorization")), "revisão alternativa sem autorização")
            review = -1 if k == "review-blocked" else n
        if k in ("bootstrap", "verify"):
            require(type(e.get("exit")) is int and e["exit"] == 0, f"{k}: saída não comprova sucesso")
            if k == "bootstrap":
                bootstrap = n
            else:
                verify = n
        if k == "handoff":
            require(n == len(events) - 1, "handoff deve ser último")
    if coverage is not None:
        coverage.update({cid: events[index] for cid, index in greens.items()})
    if not final:
        return errors
    require(not record.get("failed_steps"), "tentativa tipada sem repetição bem-sucedida")
    if record.get("copy_sequence_evidence"):
        require(len(record["copy_sequence"]) >= len(record["copy_retry_prefix"]),
                "bootstrap interrompido: repita toda a sequência conhecida")
    require(not record.get("manual_close"), "encerramento manual registrado; não é G4 automático")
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


# Journal mode: single writer, private directory outside worktree, no agent-specific hooks.
# The legacy stdin mode remains a diagnostic, never a G4 handoff.
COMMAND_EVENTS = {"red", "green", "regression", "prepare", "preflight", "environment-check", "bootstrap", "verify"}
TARGET_EVENTS = {"waiver-decision", "review-start", "review", "review-blocked", "review-manual", "bootstrap", "verify", "handoff"}
REFERENCES = {"scaffolds", "revisao", "verificacao"}
# Fixed, portable manifest of the installed implementation skill, not Git inventory.
TOOL_FILES = frozenset({"SKILL.md", "scripts/check-execution.py", "references/evidencias.md",
                        "templates/pull-request.md"} | {"references/" + name + ".md" for name in REFERENCES})
EARLIER_TOOL_FILES = TOOL_FILES
TOOL_FILES |= {"references/evidencias-casos.md"}
# Enabled for new journals that request both observed writes and reviewer verdicts.
CHAIN_COMMANDS = {"red", "green", "regression", "environment-check"}
CHAIN_TARGETS = CHAIN_COMMANDS | {"manual", "test-write", "change"}


def needs_target(kind, record):
    return kind in TARGET_EVENTS or (record.get("review_chain") and kind in CHAIN_TARGETS)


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


MAX_REPORT_BYTES = 2 * 1024 * 1024
REVIEW_AXES = {"Standards", "Spec"}
REVIEW_INTERRUPTION_REASONS = ("provider-limit", "provider-error", "cancelled",
                               "unsupported-mode", "invalid-return", "other")


def read_report(path):
    # Caller selects a real, non-secret report. Refuse devices, symlinks and huge inputs.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        need(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "parecer deve ser arquivo regular")
        data = stream.read(MAX_REPORT_BYTES + 1)
    need(len(data) <= MAX_REPORT_BYTES and bool(data.decode("utf-8").strip()),
         "parecer vazio, inválido ou acima de 2 MiB")
    return data


def report_path(journal, sha):
    need(valid_target(sha), "hash de parecer inválido")
    return journal.parent / f"review-{sha}.txt"


REVIEW_ORIGINS = ("subagent", "session", "human")
PROVEN = "igual ao da transcrição"


def verify_report_files(journal, files, partial=False):
    need(isinstance(files, dict) and
         (set(files) <= REVIEW_AXES if partial else set(files) == REVIEW_AXES),
         "eixos de parecer inválidos" if partial else "arquivos dos dois eixos exigidos")
    for sha in files.values():
        path = report_path(journal, sha)
        need(path.is_file() and not path.is_symlink() and not (path.stat().st_mode & 0o077)
             and digest(path) == sha, "parecer ausente ou alterado (ou sem permissão privada)")


RESEND = ("; peça ao mesmo revisor que reenvie o parecer inteiro com SDD-TARGET na penúltima linha e SDD-REVIEW na última, "
          "sem editar o texto por ele, e repita review-result")


def review_verdicts(contents, target=None):
    # Read the reviewer-supplied verdict, never infer it from prose.
    verdicts = {}
    for axis, data in contents.items():
        lines = data.decode("utf-8").strip().splitlines()
        markers = [line.strip() for line in lines if line.strip().startswith("SDD-REVIEW:")]
        need(len(markers) == 1 and markers[0] in ("SDD-REVIEW: PASS", "SDD-REVIEW: BLOCKED")
             and lines[-1].strip() == markers[0],
             f"{axis}: exija um único veredito final do revisor: SDD-REVIEW: PASS ou BLOCKED" + RESEND)
        if target is not None:
            filled = [line.strip() for line in lines if line.strip()]
            named = [line for line in filled if line.startswith("SDD-TARGET:")]
            expected = "SDD-TARGET: " + target
            found = ("nenhuma linha SDD-TARGET" if not named else f"{len(named)} linhas SDD-TARGET" if len(named) > 1
                     else "outro alvo, " + (named[0][12:] if valid_target(named[0][12:]) else "ilegível") if named[0] != expected else "a linha está fora da penúltima linha")
            need(named == [expected] and filled[-2] == expected,
                 f"{axis}: antes do veredito, o parecer deve ter uma única linha {expected}; encontrado: {found}" + (
                     "; confirme com o mesmo revisor que alvo ele leu: se foi outro, review-interrupted e nova rodada, senão reenvio "
                     "com SDD-TARGET na penúltima linha" if len(named) == 1 and named[0] != expected else RESEND))
        verdicts[axis] = markers[0].split()[-1]
    return verdicts


def transcripts_folder():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def transcript_file(value):
    """A subagent transcript where Claude Code keeps it, by path or agent ID; a copy elsewhere would prove nothing."""
    base = transcripts_folder()
    found = [Path(value)]
    if "/" not in value:
        need(re.fullmatch(r"[\w-]+", value), "ID de subagente inválido em --*-transcript")
        found = sorted(base.glob(f"*/*/subagents/agent-{value.removeprefix('agent-')}.jsonl"))
    need(len(found) == 1 and found[0].is_file() and found[0].resolve().is_relative_to(base.resolve()),
         f"transcrição de {value} não localizada em {base}; confira o ID ou registre sem --*-transcript (origem declarada)")
    return found[0]


def named_transcript(text):
    """The one transcript whose agent ID the executor wrote to identify the reviewer, or None."""
    names = {"agent-" + word.removeprefix("agent-") for word in re.findall(r"[\w-]+", text)}
    found = [path for path in transcripts_folder().glob("*/*/subagents/agent-*.jsonl") if path.stem in names]
    return found[0] if len(found) == 1 else None


def transcript_seen(root, started, proofs):
    """Whether a subagent of this project returned since the round was opened and was not compared with a report."""
    since, proven = datetime.fromisoformat(started).timestamp(), {proof["agent"] for proof in proofs.values()}
    for path in transcripts_folder().glob("*/*/subagents/agent-*.jsonl"):
        try:
            if path.stat().st_mtime < since or {path.stem, path.stem.removeprefix("agent-")} & proven:
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                cwd = json.loads(line).get("cwd")
                if cwd:
                    if below(Path(cwd), root) is not None:
                        return True
                    break
        except (OSError, ValueError, AttributeError, TypeError):
            continue
    return False


class UnusableTranscript(JournalError):
    """Nothing can be compared with it: unknown format or another project."""


TRANSCRIPT_FORMAT = "transcrição em formato não reconhecido; registre sem --*-transcript (origem declarada)"


def transcript_report(path, root, started):
    """(agent ID, return, SHA-256) of a Claude Code subagent transcript: its last hand-back call or, without one, its final message.

    The return must have been given in this project after the round was opened.
    """
    agent = message = handback = final = None
    texts = []
    content = path.read_bytes()  # read once: the transcript may still be growing
    try:
        for line in content.splitlines():
            try:
                row = json.loads(line)
            except ValueError as error:
                raise UnusableTranscript(f"transcrição ilegível: {path}") from error
            if row.get("type") != "assistant":
                continue
            if not (row.get("isSidechain") is True and nonempty(row.get("agentId")) and agent in (None, row["agentId"])):
                raise UnusableTranscript("a transcrição não é de um único subagente do Claude Code")
            agent = row["agentId"]
            if handback is None:
                final = row
            if row["message"].get("id") != message:  # one message may span several rows
                message, texts = row["message"].get("id"), []
            for block in row["message"]["content"]:
                if block.get("type") == "text":
                    texts.append(block["text"])
                elif block.get("type") == "tool_use" and block.get("name") == "SubagentHandback":
                    handback, final = block["input"].get("message"), row
    except (AttributeError, KeyError, TypeError) as error:
        raise UnusableTranscript(TRANSCRIPT_FORMAT) from error
    if final is None or not (nonempty(final.get("cwd")) and nonempty(final.get("timestamp"))):
        raise UnusableTranscript(TRANSCRIPT_FORMAT)
    if below(Path(final["cwd"]), root) is None:
        raise UnusableTranscript("a transcrição é de um subagente de outro projeto")
    report = handback or "\n".join(texts)
    need("SDD-REVIEW:" in report, "o retorno do revisor na transcrição não tem parecer: falta a linha SDD-REVIEW: PASS ou BLOCKED" + RESEND)
    try:
        late = datetime.fromisoformat(final["timestamp"].replace("Z", "+00:00")) >= datetime.fromisoformat(started)
    except (TypeError, ValueError) as error:  # no time zone or not a date
        raise UnusableTranscript(TRANSCRIPT_FORMAT) from error
    need(late, "o retorno na transcrição é anterior ao review-start desta rodada")
    return agent, report, hashlib.sha256(content).hexdigest()


def review_returns(args, record, root):
    """({axis: report bytes}, {axis: proof}): a transcript also dispenses with saving the report by hand."""
    contents, proofs = {}, {}
    for axis in ("Standards", "Spec"):
        name = axis.lower()
        source, transcript = getattr(args, name + "_file"), getattr(args, name + "_transcript")
        need(source or transcript, f"informe --{name}-transcript (Claude Code) ou --{name}-file")
        need(not transcript or record.get("reviewer_origin"), "journal anterior não confere transcrição; registre sem --*-transcript")
        named = None
        if not transcript and record.get("reviewer_origin"):
            named = named_transcript(getattr(args, name))
        if transcript or named:
            path = named or transcript_file(transcript)
            try:
                agent, original, sha256 = transcript_report(path, root, record["open_review_at"])
                contents[axis] = original.encode()
                proofs[axis] = {"text": PROVEN, "agent": agent, "transcript_sha256": sha256}
            except UnusableTranscript:  # found by us, not given: the report stays declared
                if transcript:
                    raise
        if source:
            data = read_report(source)
            need(axis not in proofs or data.strip() == contents[axis].strip(),
                 f"{axis}: o arquivo difere do retorno do revisor na transcrição; registre o texto original, não um resumo: "
                 f"troque --{name}-file por --{name}-transcript " + (transcript or (named.stem.removeprefix("agent-") if named else "ID")))
            contents[axis] = data
    return contents, proofs


def review_origin(args, proofs, seen=False):
    """Who reviewed each axis. Declared by the executor; a transcript only proves the text was not rewritten."""
    reviewers = {}
    for axis in ("Standards", "Spec"):
        name = axis.lower()
        origin = getattr(args, name + "_origin")
        need(origin, f"informe --{name}-origin e identifique o revisor em --{name}")
        need(axis not in proofs or origin == "subagent", f"{axis}: transcrição de subagente não combina com origem {origin}")
        reviewers[axis] = {"id": getattr(args, name), "origin": origin, "text": "origem declarada", **proofs.get(axis, {})}
        if seen and axis not in proofs and origin == "subagent":
            reviewers[axis]["transcript_seen"] = True
    return reviewers


def current_reviewers(record):
    """Who signed the review in force; a manual review has none."""
    last = next((e["kind"] for e in reversed(record["events"]) if e["kind"] in ("review", "review-blocked", "review-manual")), None)
    return record["review_rounds"][-1].get("reviewers", {}) if last == "review" and record.get("review_rounds") else {}


def proven_review(record):
    """Whether both reports of the review in force are the reviewers' own text."""
    reviewers = current_reviewers(record)
    return bool(reviewers) and all(r["text"] == PROVEN for r in reviewers.values())


def valid_reviewers(reviewers):
    if not (isinstance(reviewers, dict) and set(reviewers) == REVIEW_AXES
            and all(isinstance(r, dict) and nonempty(r.get("id")) and r.get("origin") in REVIEW_ORIGINS
                    and (set(r) - {"transcript_seen"} == {"id", "origin", "text"} and r["text"] == "origem declarada"
                         and r.get("transcript_seen", True) is True
                         or set(r) - {"transcript_sha256"} == {"id", "origin", "text", "agent"} and r["text"] == PROVEN
                         and valid_target(r.get("transcript_sha256", "0" * 64))
                         and r["origin"] == "subagent" and nonempty(r["agent"])) for r in reviewers.values())):
        return False
    agents = [r["agent"] for r in reviewers.values() if "agent" in r]
    return len(agents) == len(set(agents))


def archive_reports(journal, sources):
    return archive_report_contents(journal, {axis: read_report(source) for axis, source in sources.items()})


def archive_report_contents(journal, contents, path_for=report_path):
    # Read all sources before writing. Existing content is never overwritten.
    files = {axis: hashlib.sha256(data).hexdigest() for axis, data in contents.items()}
    for axis, data in contents.items():
        path = path_for(journal, files[axis])
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            need(path.is_file() and not path.is_symlink() and not (path.stat().st_mode & 0o077)
                 and digest(path) == files[axis], "parecer existente inválido; não sobrescreva")
            continue
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    return files


def reference_path(journal, sha):
    need(valid_target(sha), "hash de referência inválido")
    return journal.parent / f"reference-{sha}.txt"


def read_reference(name):
    # Only bundled, known reference files; no arbitrary paths or user data.
    need(name in REFERENCES, "referência desconhecida")
    return read_report(Path(__file__).resolve().parents[1] / "references" / (name + ".md"))


def verify_reference_file(journal, sha):
    source = reference_path(journal, sha)
    need(source.is_file() and not source.is_symlink() and not (source.stat().st_mode & 0o077)
         and digest(source) == sha, "referência arquivada ausente, alterada ou sem permissão privada")


def reference_summary(record, refs):
    return {
        "mode": "captured-bytes" if record.get("reference_evidence") else "declared",
        "captures": [{"name": name, "sha256": sha, "available_for_phase": name in refs}
                     for name, sha in sorted(record.get("reference_captures", {}).items())],
        "declared_names": sorted(refs) if not record.get("reference_evidence") else [],
        "comprehension": "UNVERIFIED",
        "limit": "Bytes recuperados e arquivados ou referência declarada; não prova leitura, compreensão ou obediência pelo agente."
    }


def git_root(cwd=None):
    result = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True)
    need(result.returncode == 0, "fingerprint exige worktree Git; alternativa manual autorizada se indisponível")
    return Path(os.fsdecode(result.stdout.rstrip(b"\n"))).resolve()


def delivery_normalized(raw, task, name):
    """Conservative canonical Markdown metadata only; not a semantic review."""
    lines = raw.decode("utf-8").splitlines(keepends=True)
    feature = task.rsplit("-T", 1)[0]
    if name in ("roadmap.md", "backlog.md"):
        matches = []
        for i, line in enumerate(lines):
            parts = line.rstrip("\r\n").split("|")
            if len(parts) > 1 and parts[1].strip() == feature:
                need(len(parts) == 8 and not parts[0].strip() and not parts[-1].strip()
                     and parts[5].strip() in ("Planejada", "PRD pronto", "Spec pronta", "Em andamento", "Concluída"),
                     "linha de roadmap fora do formato canônico")
                parts[5] = " <status> "
                lines[i] = "|".join(parts) + line[len(line.rstrip("\r\n")):]
                matches.append(i)
        need(len(matches) == 1, "feature de entrega ausente ou duplicada no roadmap")
        return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()

    level = 3 if name == "tasks.md" else 1
    heading = re.compile(r"^" + "#" * level + r" " + re.escape(task) + r"(?:\s|$)")
    starts = [i for i, line in enumerate(lines) if heading.match(line)]
    need(len(starts) == 1, "tarefa de entrega ausente ou duplicada")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines))
                if re.match(r"^ {0,3}#{1," + str(level) + r"}(?:\s|$)", lines[i])), len(lines))
    status = [i for i in range(start + 1, end) if lines[i].startswith("- Status: ")]
    need(len(status) == 1 and lines[status[0]].strip()[10:] in
         ("A fazer", "Em andamento", "Bloqueada", "Concluída"), "status de tarefa fora do formato canônico: use uma única linha "
         "\"- Status: \" com A fazer, Em andamento, Bloqueada ou Concluída; o detalhe vai em Evidências e bloqueios")
    i = status[0]
    lines[i] = "- Status: <status>" + lines[i][len(lines[i].rstrip("\r\n")):]
    prefix = "#" * (4 if name == "tasks.md" else 2)
    def section(title):
        hits = [i for i in range(start + 1, end) if lines[i].rstrip("\r\n") == prefix + " " + title]
        need(len(hits) == 1, "seção canônica ausente ou duplicada: " + title)
        i = hits[0]
        return i + 1, next((j for j in range(i + 1, end) if re.match(r"^ {0,3}#{1,6}(?:\s|$)", lines[j])), end)
    first, last = section("Critérios de aceite")
    checkbox = re.compile(r"^- \[[ xX]\] (?=" + re.escape(task) + r"-CA[0-9]+\b)")
    for i in range(first, last):
        lines[i] = checkbox.sub("- [ ] ", lines[i])
    first, last = section("Evidências e bloqueios")
    # Only this existing evidence block is mutable. New headings or any
    # changes to scope, dependencies, criterion text or other tasks remain visible.
    lines[first:last] = ["<evidencias>\n"]
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def delivery_path(name):
    p = Path(name)
    return (not p.is_absolute() and p.as_posix() == name and ".." not in p.parts
            and (name in ("docs/roadmap.md", "docs/backlog.md")
                 or (len(p.parts) >= 4 and p.parts[:2] == ("docs", "features")
                     and p.name in ("tasks.md", "task.md"))))


def delivery_snapshot(root, task, files):
    need(re.fullmatch(r"F[0-9]+-T[0-9]+", task or "") and files and len(set(files)) == len(files),
         "entrega exige ID de tarefa canônico e arquivos distintos")
    need(sum(Path(name).name in ("tasks.md", "task.md") for name in files) == 1,
         "indique exatamente a fonte canônica da tarefa")
    result = {}
    for name in files:
        need(delivery_path(name), "arquivo não é registro canônico de entrega")
        p = root / name
        need(p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink()
             and not any(parent.is_symlink() for parent in p.parents if parent != root and parent.is_relative_to(root)),
             "registro de entrega ausente ou não regular")
        raw = p.read_bytes()
        result[name] = {"sha256": hashlib.sha256(raw).hexdigest(),
                        "normalized": delivery_normalized(raw, task, p.name),
                        "executable": bool(p.stat().st_mode & 0o111)}
    return {"task": task, "files": result}


PROFILES = ("light", "standard", "strict")


def project_policy(root):
    """(minimum profile, integration mode) fixed by AGENTS.md; None where it fixes nothing.

    A policy line that can be read two ways is refused: guessing could switch the Strict checks off.
    """
    path = root / "AGENTS.md"
    try:
        text = path.read_bytes().decode("utf-8-sig") if path.is_file() else ""
    except UnicodeDecodeError:
        raise JournalError("AGENTS.md não está em UTF-8; a política do projeto não pode ser conferida")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).lower()

    def fixed(label, names, example, by_risk=False):
        values = set()
        for line in re.findall(r"(?m)^(?:[^\w\n]|\d)*(" + label + r"\b[^.;\n]*)", text):
            named = re.findall(r"\b(" + "|".join(names) + ")", line)
            if by_risk and "risco" in line:  # may then list the profiles to choose from, once each
                clear = not named or (sorted(named) == sorted(names) and line.index("risco") < line.index(named[0]))
                value = None
            else:
                clear, value = len(set(named)) == 1, named[0] if named else None
            values.add(value)
            need(clear and len(values) == 1, f"política ambígua no AGENTS.md ({line.strip()}); "
                 f"use um só valor, como '{example}', e repita o init")
        return values.pop() if values else None

    profile = fixed(r"perfil\s+padrao", PROFILES,
                    "- Perfil padrão: strict.' ou '- Perfil padrão: seleção por risco.", by_risk=True)
    mode = fixed(r"modo\s+de\s+integracoes", ("complet", "core-only"), "- Modo de integrações: completo.")
    return profile, "complete" if mode == "complet" else mode


def require_policy(root, args):
    need(args.observe_writes and args.review_verdicts and args.target_evidence and args.integrations and args.profile,
         "init exige --observe-writes, --review-verdicts, --target-evidence (recusa escrita não declarada), "
         "--integrations complete|core-only e --profile light|standard|strict, conforme AGENTS.md e o risco do G0")
    return check_policy(root, args.profile, args.integrations)


def check_policy(root, chosen, integrations):
    profile, mode = project_policy(root)
    need(mode != "complete" or integrations == mode,
         "AGENTS.md fixa integrações completas; core-only exige decisão humana que altere essa política")
    need(profile is None or PROFILES.index(chosen) >= PROFILES.index(profile),
         f"AGENTS.md fixa o perfil {profile}; perfil menor exige decisão humana que altere essa política")
    return f"POLÍTICA DO AGENTS.md: perfil mínimo {profile or 'não fixado'}; integrações {mode or 'não fixadas'}"


def journal_tasks(record):
    """Tasks named by the criterion IDs; None stands for a short ID such as CA1."""
    return {match[1] if match else None for match in
            (re.match(r"(F[0-9]+-T[0-9]+)-", c["id"]) for c in record["criteria"])}


def canonical_task(root, record):
    """(task, its document, whether the project documents any task); absent parts are None."""
    documents = {}
    for name, level in (("task.md", 1), ("tasks.md", 3)):
        for path in sorted((root / "docs/features").glob("**/" + name)):
            if path.is_file():
                for task in set(re.findall(r"(?m)^#{" + str(level) + r"} (F[0-9]+-T[0-9]+)(?:\s|$)",
                                           path.read_text(encoding="utf-8", errors="replace"))):
                    documents.setdefault(task, []).append(path.relative_to(root).as_posix())
    tasks = journal_tasks(record) - {None}
    task = tasks.pop() if len(tasks) == 1 else None
    found = documents.get(task, [])
    need(len(found) < 2, "tarefa em mais de uma fonte canônica: " + ", ".join(found) + "; se uma é histórico, "
         "mova-a, sem apagar e com autorização da pessoa, para fora de docs/features; se são trabalhos diferentes, use outro ID")
    return task, found[0] if found else None, bool(documents)


# "Manual: ..." and "Ambiente: ..." with a capital are prose.
KIND_WORDS = {"novo": "new", "Novo": "new", "new": "new", "New": "new", "regressão": "regression", "regression": "regression",
              "ambiente": "environment", "environment": "environment", "manual": "manual"}


def require_ready(root, record):
    """Refuse a round the reviewers could only block: record format and one evidence entry per criterion."""
    task, name, documented = canonical_task(root, record)
    if name is None:
        if "no_task" in record or not (task or documented):
            return
        text = "journal sem vínculo com a tarefa canônica; status e evidências por CA não conferidos"
        need("integrations" not in record or regularized_mode(record),
             text + "; abra novo journal com IDs como F001-T001-CA01 ou --no-task")
        print("AVISO: " + text + " (journal aberto sem --integrations)")
        return
    raw = (root / name).read_bytes()
    delivery_normalized(raw, task, Path(name).name)
    text = "\n".join(raw.decode("utf-8").splitlines())
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"(?ms)^ *(`{3,}|~{3,})[^\n]*\n.*?^ *\1 *$", "", text)  # "# comment" is not a heading
    level = 4 if name.endswith("tasks.md") else 2
    for heading in (r"(?m)^#{1,3} " + re.escape(task) + r"(?:\s|$)",
                    r"(?m)^" + "#" * level + r" Evidências e bloqueios[ ]*$"):
        parts = re.split(heading, text, maxsplit=1)
        need(len(parts) == 2, f"tarefa ou seção Evidências e bloqueios só em comentário ou bloco de código: {name}")
        before, text = parts
    text = re.split(r"(?m)^ {0,3}#{1," + str(level) + r"}(?:\s|$)", text, maxsplit=1)[0]
    missing = [c["id"] for c in record["criteria"] if not re.search(
        r"(?<![\w-])(?:" + re.escape(c["id"]) + "|" + re.escape(c["id"].removeprefix(task + "-")) + r")(?!\w)", text)]
    need(not missing, f"sem evidência registrada em {name}, seção Evidências e bloqueios: "
         + ", ".join(missing) + "; registre cada CA pelo ID antes de abrir a revisão")
    if not record.get("disclosure"):
        return
    # Each correction of the record is a new target and a new receipt, so a cited number is born old.
    number = re.search(r"(?i)\bcomandos?[ \t]+(?:n[.º°]+[ \t]*|[#`][ \t]*)?[0-9]+\b(?![ \t]*(?:vez|de[ \t]+[0-9]|[/%]|[.,][0-9]))|command-[0-9]{4}", text)
    need(number is None, f"número de comando na evidência de {name}: {number and number[0]!r}; ele muda a cada correção. Cite o CA, o "
         "resultado e o journal; os números ficam no report")
    kinds = {c["id"]: "regression" if c["id"] in record.get("reclassified", ()) else c["kind"] for c in record["criteria"]}
    allowed = set(record.get("reclassified", ())) | set(record.get("changed_kind", {}).get("ids", ())) | red_debts(record.get("previous", []))[1]
    different = []
    for cid, kind in kinds.items():
        listed = re.search(r"(?m)^ *[-*+] \[[ xX]\] +\**(?:" + re.escape(cid) + "|" + re.escape(cid.removeprefix(task + "-"))
                           + r")\**[ \t—–:(\[`-]+\**(\w+)[*`]*(?:[)\]]|(?: *\([^()\n]*\))? *[:;—–])", before)
        written = KIND_WORDS.get(listed[1]) if listed else None
        if written not in (None, kind) and not (written == "new" and cid in allowed):
            different.append(f"{cid}: {written} na tarefa, {kind} no journal")
    need(not different, f"tipo de CA divergente em {name}: " + "; ".join(different) + ". Se a tarefa está errada, corrija nela o tipo "
         "conforme o plano aprovado; se é o journal, abandon e novo init")


def guard_state(root):
    """(state, what to say) of the edit guard beside these skills; what each agent needs is in guard_status.py."""
    sys.dont_write_bytecode = True  # a cache inside the skill would look like a changed installation
    sys.path.insert(0, str(Path(__file__).absolute().parent))  # absent under python3 -I
    from guard_status import status
    base = Path(__file__).absolute().parents[3]
    if root not in base.resolve().parents:
        return "ausente", "as skills em uso não são as do projeto, e o guard só existe por projeto: install.sh --project CAMINHO --with-guard"
    return status(base)


WAIVERS = ("no-task", "unlinked", "no-delivery", "no-ponytail", "unproven-review", "changed-kind", "independent", "no-guard")
DECLARED = "declarada pelo agente, autoria humana não verificada"


def waiver_items(record):
    """Checks this journal waived or never had, by stable name; a Strict decision refers to the name."""
    result = {}
    if "lowered" in record:
        item = record["lowered"]  # never in Strict: nothing is above it
        result["lowered-profile"] = (f"perfil reduzido de {item['from']} para {record['profile']} em relação a {', '.join(item['paths'])}; "
                                     f"decisão {DECLARED}: " + json.dumps(item["authorization"], ensure_ascii=False))
    if "changed_kind" in record:
        item = record["changed_kind"]
        result["changed-kind"] = (f"CA que era new deixa de exigir Red e Green: {', '.join(item['ids'])}; "
                                  f"decisão {DECLARED}: " + json.dumps(item["authorization"], ensure_ascii=False))
    guarded = record.get("guard", {})
    if "authorization" in guarded:
        result["no-guard"] = (f"Strict aberto com guard {guarded['state']}: edição de código sem journal não seria impedida; "
                              f"decisão {DECLARED}: " + json.dumps(guarded["authorization"], ensure_ascii=False))
    elif "at_review" in guarded:
        result["no-guard"] = f"guard {guarded['at_review']} na revisão, embora ativo no init: houve período sem proteção"
    if "independent" in record:
        item = record["independent"]
        result["independent"] = (f"trabalho declarado independente de {', '.join(item['paths'])}, com pendências; "
                                 f"decisão {DECLARED}: " + json.dumps(item["authorization"], ensure_ascii=False))
    if "no_task" in record:
        result["no-task"] = "sem tarefa canônica (--no-task): " + record["no_task"]
    elif None in journal_tasks(record) or len(journal_tasks(record)) > 1:
        result["unlinked"] = "critérios sem ID de uma única tarefa: vínculo e registro da tarefa não conferidos"
    if "no_delivery" in record:
        result["no-delivery"] = "sem snapshot de entrega (--no-delivery): " + record["no_delivery"]
    if "integrations" not in record:
        result["no-integrations"] = "integrações não declaradas no init: Ponytail não conferido"
    elif record["integrations"]["mode"] == "complete" and regularized_mode(record):
        result["no-ponytail"] = "Ponytail não conferido antes da regularização; o evento posterior não prova as escritas anteriores"
    elif record["integrations"]["mode"] == "complete" and record["integrations"]["ponytail"] != "declared":
        result["no-ponytail"] = "modo complete sem evento ponytail"
    if any(e["kind"] in ("review", "review-manual") for e in record["events"]) and not proven_review(record):
        result["unproven-review"] = "pareceres sem origem comprovada: o texto arquivado pode não ser o original do revisor"
        seen = [axis for axis, r in current_reviewers(record).items() if r.get("transcript_seen")]
        if seen:
            result["unproven-review"] += ("; havia transcrição de subagente posterior ao review-start neste projeto, talvez de um revisor, não conferida: "
                                          + ", ".join(sorted(seen)))
    return result


def waivers(record):
    """Always shown by check and report."""
    return list(waiver_items(record).values())


def decided(record):
    return list(record.get("waiver_decisions", {}).values())


def show_waivers(record):
    if "regularized" in record:
        print(f"JOURNAL ANTERIOR regularizado em {record['regularized']['at'][:10]}: perfil {record['profile']}, "
              f"integrações {record['integrations']['mode']}; não comprova o que faltou antes")
    for item in waivers(record):
        print("DISPENSA OU LIMITE: " + item)
    for item in kind_notices(record):
        print("AVISO: " + item)
    for item in decided(record):
        answer = json.dumps(item["answer"], ensure_ascii=False)  # a line break must not imitate checker output
        print(f"DECISÃO SOBRE DISPENSA {item['waiver']} ({DECLARED}), alvo={item['target']}: {answer}")


def unregularized(record):
    """Closing rules missing from a journal opened before init required them."""
    return [name for name in ("profile", "integrations") if name not in record]


def regularized_mode(record):
    """The integration mode was only declared later: what came before it was never checked."""
    return "integrations" in record.get("regularized", {}).get("missing", ())


def undecided(record, target, replaying=False):
    """Strict only: waivers without a recorded answer for exactly this target."""
    if record.get("profile") != "strict":
        return []
    decisions = record["waiver_decisions"]
    return [name for name in waiver_items(record) if decisions.get(name, {}).get("target") != target
            # rows accepted before this rule existed keep replaying
            and not (name == "unproven-review" and replaying and not record.get("disclosure"))]


def require_decided(record, target, replaying=False):
    names = undecided(record, target, replaying)
    need(not names, "perfil strict: dispensa sem decisão humana para o alvo atual: " + ", ".join(names)
         + "; apresente a dispensa, aguarde a resposta e registre waiver-decision --waiver NOME --answer \"resposta citada\"")


def valid_delivery(value):
    return (isinstance(value, dict) and isinstance(value.get("task"), str)
            and re.fullmatch(r"F[0-9]+-T[0-9]+", value["task"])
            and isinstance(value.get("files"), dict) and bool(value["files"])
            and sum(Path(name).name in ("tasks.md", "task.md") for name in value["files"]) == 1
            and all(delivery_path(name) and isinstance(item, dict)
                    and valid_target(item.get("sha256")) and valid_target(item.get("normalized"))
                    and type(item.get("executable")) is bool for name, item in value["files"].items()))


def target_paths(root, scoped=False):
    need(git_root(root) == root, "raiz Git original mudou")
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
                            capture_output=True)
    need(result.returncode == 0, "não foi possível inventariar o worktree")
    paths = set(result.stdout.split(b"\0")) - {b""}
    if scoped:
        tracked = subprocess.run(["git", "-C", str(root), "ls-files", "-c", "-z"], capture_output=True)
        need(tracked.returncode == 0, "inventário rastreado indisponível")
        for raw in paths - set(tracked.stdout.split(b"\0")):
            path = root / os.fsdecode(raw)
            if path.name != ".DS_Store":
                continue
            try:
                info = path.lstat()
            except FileNotFoundError:
                continue
            # Narrow exception: never exclude tracked, executable, special or redirected files.
            if (stat.S_ISREG(info.st_mode) and not (info.st_mode & 0o111)
                    and path.resolve().is_relative_to(root)
                    and not any(parent.is_symlink() for parent in path.parents
                                if parent != root and parent.is_relative_to(root))):
                paths.remove(raw)
    return paths


def target_fingerprint(root, record, restore=None):
    """Single resolution of the target: scope and inventory mode both come from the journal."""
    return fingerprint(root, restore=restore, scoped=bool(record.get("target_evidence")),
                       present=record.get("inventory") == "present")


def index_modes(root, name):
    """Modes of the index entries for exactly this path (several during a merge conflict)."""
    p = subprocess.run(["git", "--literal-pathspecs", "-C", str(root), "ls-files", "-s", "-z", "--", name],
                       capture_output=True)
    need(p.returncode == 0, "inventário rastreado indisponível")
    return {entry.split(b" ", 1)[0] for entry in p.stdout.split(b"\0")
            if b"\t" in entry and entry.split(b"\t", 1)[1] == name.encode()}


def replaced_by_directory(root, name):
    """Index entry of a regular file whose path is now a directory; never a submodule."""
    modes = index_modes(root, name)
    return bool(modes) and b"160000" not in modes


LINK_WAY = ("é link simbólico ou passa por um, o que esta versão não suporta. Mostre à pessoa e não altere sem autorização: com ela, "
            "troque o link pelo arquivo regular ou pela pasta real (um CLAUDE.md pode conter só @AGENTS.md)")


def irregular(name, mode):
    """Path, cause and way out for a refused symlink or submodule; the refusal itself is decided by the caller."""
    if stat.S_ISLNK(mode):
        way = LINK_WAY
    elif stat.S_ISDIR(mode):
        way = ("é submódulo ou repositório Git aninhado, que esta versão não suporta. Mostre à pessoa e não altere sem autorização: mudança só no código dele "
               "pode ser feita com o agente aberto dentro dele; o repositório que o contém fica fora do alcance do journal")
    else:
        way = "está ignorado, dentro de link simbólico ou não é arquivo comum; use alternativa autorizada"
    return f": {name} {way}"


def fingerprint(root, restore=None, scoped=False, present=False):
    """Hash tracked and nonignored untracked files, retaining instruction files.

    present=True (journals with "inventory": "present") hashes only files on disk:
    a deleted path adds nothing, so staging or committing a removal or rename keeps
    the target. Without it, index-only paths count as "missing" (original value).
    """
    h = hashlib.sha256()
    remaining = set(restore["files"]) if restore else set()
    for raw in sorted(target_paths(root, scoped)):
        path = root / os.fsdecode(raw)
        need(path.is_relative_to(root) and path.resolve().is_relative_to(root),
             f"caminho fora do worktree: {os.fsdecode(raw)} {LINK_WAY}")
        try:
            info = path.lstat()
        except (FileNotFoundError, NotADirectoryError) as error:
            if not present and isinstance(error, NotADirectoryError):
                raise
            need(os.fsdecode(raw) not in remaining, "registro de entrega removido")
            if not present:
                h.update(len(raw).to_bytes(8, "big") + raw + b"missing\0")
            continue
        if present and stat.S_ISDIR(info.st_mode) and replaced_by_directory(root, os.fsdecode(raw)):
            continue  # file -> directory: the new files are inventoried on their own
        need(stat.S_ISREG(info.st_mode) and not any(parent.is_symlink() for parent in path.parents if parent != root and parent.is_relative_to(root)),
             "fingerprint não suporta symlink, submódulo ou arquivo especial" + irregular(os.fsdecode(raw), info.st_mode))
        h.update(len(raw).to_bytes(8, "big") + raw)
        name = os.fsdecode(raw)
        executable = bool(info.st_mode & 0o111)
        if name in remaining:
            item = restore["files"][name]
            need(executable == item["executable"] and
                 delivery_normalized(path.read_bytes(), restore["task"], path.name) == item["normalized"],
                 "delta de entrega altera conteúdo não permitido: " + name)
            sha = item["sha256"]
            remaining.remove(name)
        else:
            sha = digest(path)
        h.update(b"file\0" + bytes([executable]) + bytes.fromhex(sha))
        after = path.lstat()
        need((info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode) ==
             (after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode),
             "arquivo mudou durante fingerprint; repita com worktree estável")
    need(not remaining, "registro de entrega fora do inventário Git")
    return h.hexdigest()


def valid_target(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


# Optional schema-3 observation metadata for new executions. These are
# content checkpoints, not an interceptor of edits or proof of their semantics.
WRITE_EVENTS = {"test-write", "change"}


def valid_write_path(name):
    return (isinstance(name, str) and bool(name) and "\0" not in name
            and not Path(name).is_absolute() and Path(name).as_posix() == name
            and all(part not in ("", ".", "..", ".git") for part in name.split("/")))


def write_inventory(root, scoped=False):
    return {os.fsdecode(raw) for raw in target_paths(root, scoped)}


def write_hash(root, name, inventory, scoped=False):
    need(valid_write_path(name), "caminho de escrita inválido; use caminho relativo à raiz")
    path = root / name
    need(path.resolve().is_relative_to(root)
         and not any(p.is_symlink() for p in path.parents
                     if p != root and p.is_relative_to(root)),
         f"caminho de escrita redirecionado: {name} {LINK_WAY}")
    try:
        before = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None  # removed, or a parent became a file (directory -> file)
    if stat.S_ISDIR(before.st_mode) and b"160000" not in index_modes(root, name):
        # file -> directory, staged or not, tracked or not: the file is gone and the new
        # files are written on their own. Only a submodule (gitlink) is still refused.
        return None
    need(name in inventory and stat.S_ISREG(before.st_mode),
         "escrita exige arquivo regular rastreado ou não ignorado" + irregular(name, before.st_mode))
    sha = digest(path)
    after = path.lstat()
    need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_mode) ==
         (after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode),
         "arquivo mudou durante conferência de escrita")
    if scoped:
        return hashlib.sha256(b"file\0" + bytes([bool(before.st_mode & 0o111)])
                              + bytes.fromhex(sha)).hexdigest()
    return sha


def write_snapshot(root, scoped=False):
    inventory = write_inventory(root, scoped)
    result = {}
    for name in sorted(inventory):
        sha = write_hash(root, name, inventory, scoped)
        if sha is not None:
            result[name] = sha
    return result


def tool_manifest():
    root = Path(__file__).resolve().parents[1]
    result = {}
    for name in sorted(TOOL_FILES):
        sha = write_hash(root, name, TOOL_FILES)
        need(valid_target(sha), "ferramental instalado ausente ou inválido: " + name)
        result[name] = sha
    return result


def changed_tools(before, after):
    return sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))


def valid_tool_manifest(value):
    return isinstance(value, dict) and set(value) in (TOOL_FILES, EARLIER_TOOL_FILES) and all(valid_target(sha) for sha in value.values())


def tool_summary(record, historical=False):
    baseline = record.get("tool_manifest")
    summary = {"status": "not-recorded", "manifest_sha256": None, "files": 0,
               "changed": [], "close_snapshot": record.get("tool_close"),
               "limit": "Igualdade de bytes da skill sdd-implement em checkpoints; não prova origem, todas as skills, código carregado, autorização ou alterações transitórias."}
    if baseline is None:
        return summary
    summary.update(status="historical-not-checked", manifest_sha256=manifest_hash(baseline), files=len(baseline),
                   updates=record.get("tool_updates", []))
    if historical:
        return summary
    try:
        current = tool_manifest()
    except (OSError, ValueError, RuntimeError):
        summary["status"] = "unavailable"
        return summary
    summary["changed"] = changed_tools(baseline, current)
    summary["status"] = "mismatch" if summary["changed"] else "match"
    return summary


def require_tool_match(record):
    need(tool_summary(record)["status"] in ("match", "not-recorded"),
         "ferramental divergiu do init ou está indisponível; preserve o journal e confira report")


def valid_write_snapshot(value):
    return (isinstance(value, dict)
            and all(valid_write_path(name) and valid_target(sha)
                    for name, sha in value.items()))


def write_delta(root, previous, paths, kind, scoped=False):
    need(paths and len(set(paths)) == len(paths),
         "informe --path para cada arquivo efetivamente alterado, sem duplicatas")
    inventory = write_inventory(root, scoped)
    changes = {}
    for name in paths:
        before = previous.get(name)
        after = write_hash(root, name, inventory, scoped)
        need(before != after, "nenhuma alteração de conteúdo observada: " + name)
        need(kind != "test-write" or after is not None,
             "test-write exige teste existente após a escrita: " + name)
        changes[name] = {"before": before, "after": after}
    return changes


def ignored_files(root, previous, paths):
    """Unchanged untracked files that Git now ignores; anything else keeps blocking the review."""
    need(paths and len(set(paths)) == len(paths), "informe --path para cada arquivo, sem duplicatas")
    inventory = write_inventory(root, True)
    result = {}
    for name in paths:
        need(valid_write_path(name) and name in previous, "arquivo fora do inventário deste journal: " + name)
        need(not index_modes(root, name), "arquivo ainda rastreado pelo Git: " + name)
        # ls-files also omits unreadable directories and nested repositories; only a rule proves the exclusion.
        rule = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "--", "./" + name], capture_output=True)
        need(name not in inventory and rule.returncode == 0, "arquivo não está ignorado pelo Git: " + name)
        sha = write_hash(root, name, {name}, True)
        need(sha is not None, "arquivo removido ou substituído por diretório; registre a remoção com change: " + name)
        need(sha == previous[name], "conteúdo ou permissão mudou desde o último registro: " + name
             + "; retire a regra do .gitignore, registre change dos dois, recoloque a regra com novo change e então ignore")
        result[name] = sha
    return result


def snapshot_gap(snapshot, expected):
    """Names only: the reader needs the path and the next command, never content or hash."""
    changed = sorted(n for n in snapshot if snapshot[n] != expected.get(n))
    missing = sorted(set(expected) - set(snapshot))
    parts = []
    if changed:
        parts.append("alterados sem registro (use change/test-write --path): " + ", ".join(changed[:10]))
    if missing:
        parts.append("fora do inventário (removido: change --path; agora ignorado e inalterado: ignored --path): "
                     + ", ".join(missing[:10]))
    if max(len(changed), len(missing)) > 10:
        parts.append(f"mostrando até 10 por grupo; total: {len(changed)} alterados, {len(missing)} fora do inventário")
    return "; ".join(parts)


def test_state(record):
    """({test file: its criteria}, criteria implemented without a Green, {changed test: {criterion: Reds since then}}).

    The first two continue from every journal this one replaces: an extra notice is better than a missing one.
    """
    if "test_files" not in record:
        tests, open_ids = {}, set()
        for item in record.get("previous", []):
            open_ids.update(item["implemented"])
            for name, ids in item["tests"].items():
                tests.setdefault(name, set()).update(ids)
        record.update(test_files=tests, implemented_without_green=open_ids, unseen_tests={})
    return record["test_files"], record["implemented_without_green"], record["unseen_tests"]


def note_tests(record, event):
    """Keep the state of the tests and warn where a weaker or missing one could pass unseen.

    Names only: whether it got weaker is for the reviewers.
    """
    kind, delta = event["kind"], event.get("write_delta") or {}
    ids = set(event.get("ids") or ([event["id"]] if "id" in event else []))
    tests, open_ids, unseen = test_state(record)
    found = []
    if kind == "test-write":
        late = [n for n in delta if delta[n]["before"] is not None and (ids | tests.get(n, set())) & open_ids]
        found.append(("teste alterado depois da implementação e antes do Green", late))
        for name in [n for n in delta if n in tests and n not in late]:
            unseen.setdefault(name, {}).update(dict.fromkeys(ids, 0))
        for name in delta:
            tests.setdefault(name, set()).update(ids)
    elif kind in ("change", "scaffold"):
        gone = {n for n in delta if delta[n]["after"] is None}
        found += [("teste excluído", gone & set(tests)), ("arquivo excluído", gone - set(tests)),
                  (f"teste alterado por {kind}, fora de test-write", (set(delta) & set(tests)) - gone)]
        open_ids |= {c["id"] for c in record["criteria"] if c["id"] in ids and c["kind"] in ("new", "regression")}
        if event.get("structural"):
            record.setdefault("structural_files", []).extend(sorted(delta))
    elif kind == "ignored":
        found.append(("teste que o Git passou a ignorar", set(event["write_ignored"]) & set(tests)))
    elif kind in ("green", "regression"):
        open_ids -= ids
        found.append(("teste alterado e aprovado sem novo Red",
                      [n for n, reds in unseen.items() if 0 in [reds.pop(cid, 1) for cid in ids]]))
    elif kind == "red" or kind.startswith("red-reject") and not event.get("unproven") and not event.get("born_green"):
        step = 1 if kind == "red" else -1  # a rejected Red, always the newest one, proves nothing
        for reds in unseen.values():
            reds.update({cid: max(0, reds[cid] + step) for cid in ids & set(reds)})
    record.setdefault("test_notices", []).extend(
        f"{label}: {', '.join(sorted(names))} (motivo: {json.dumps(event['ref'], ensure_ascii=False)})"
        for label, names in found if names)


def replay_write(record, event):
    kind = event["kind"]
    enabled = "write_files" in record
    delta = event.get("write_delta")
    checkpoint = event.get("write_checkpoint")
    if not enabled:
        need("write_delta" not in event and "write_checkpoint" not in event,
             "metadados de escrita sem observação no init")
        return
    if kind == "scaffold" and not record.get("target_evidence"):
        need("write_delta" not in event and valid_write_snapshot(checkpoint),
             "scaffold sem checkpoint de escrita")
        record["write_files"] = dict(checkpoint)
        return
    need("write_checkpoint" not in event, "checkpoint reservado ao scaffold legado")
    if kind not in WRITE_EVENTS and not (kind == "scaffold" and record.get("target_evidence")):
        need("write_delta" not in event, "delta reservado a test-write/change")
        return
    need(isinstance(delta, dict) and bool(delta), "evento de escrita sem delta observado")
    previous = record["write_files"]
    for name, item in delta.items():
        need(valid_write_path(name) and isinstance(item, dict)
             and set(item) == {"before", "after"},
             "delta de escrita inválido")
        before, after = item["before"], item["after"]
        need(before == previous.get(name) and before != after
             and (after is None or valid_target(after))
             and (kind != "test-write" or after is not None),
             "cadeia de escrita inválida ou sem alteração")
        if after is None:
            previous.pop(name, None)
        else:
            previous[name] = after
    record["observed_write_events"] += 1


def manifest_hash(manifest):
    return hashlib.sha256(json.dumps(manifest, sort_keys=True, ensure_ascii=True,
                                    separators=(",", ":")).encode("ascii")).hexdigest()


def selected_manifest(snapshot, paths):
    need(isinstance(paths, list) and paths and all(valid_write_path(n) for n in paths)
         and len(set(paths)) == len(paths) and all(n in snapshot for n in paths),
         "cópia exige caminhos distintos do alvo revisado")
    return {name: snapshot[name] for name in paths}


def copy_manifest(root, paths, initial=False):
    need(root.is_dir() and not root.is_symlink() and root == root.resolve(),
         "cópia limpa deve ser diretório físico")
    if initial:
        actual = set()
        def fail(exc):
            raise exc
        for directory, dirs, names in os.walk(root, onerror=fail, followlinks=False):
            for name in dirs:
                p = Path(directory) / name
                need(name != ".git" and not p.is_symlink(),
                     "cópia inicial contém Git ou diretório redirecionado")
            for name in names:
                p = Path(directory) / name
                need(stat.S_ISREG(p.lstat().st_mode),
                     "cópia inicial contém arquivo não regular")
                actual.add(p.relative_to(root).as_posix())
        need(actual == set(paths), "cópia inicial deve conter exatamente os arquivos selecionados, sem extras")
    snapshot = {name: write_hash(root, name, set(paths), scoped=True) for name in paths}
    need(valid_write_snapshot(snapshot), "arquivo da cópia ausente ou inválido")
    return manifest_hash(snapshot)


def valid_copy_root(copy, root, journal):
    private = journal.parent.resolve()
    need(copy.is_absolute() and not copy.is_relative_to(root) and not root.is_relative_to(copy)
         and not copy.is_relative_to(private) and not private.is_relative_to(copy),
         "cópia limpa deve estar isolada do worktree e journal")


def append(path, entry, create=False):
    entry = dict(entry, at=datetime.now(timezone.utc).isoformat())
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_WRONLY | os.O_APPEND
    with os.fdopen(os.open(path, flags, 0o600), "w", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def reject(path, action, reason, error_type, receipt=None):
    """Best-effort private diagnostic, never a receipt."""
    try:
        if path.is_file() and not path.is_symlink() and not (path.parent.stat().st_mode & 0o077):
            rejected = path.parent / "rejections.jsonl"
            if not rejected.is_symlink():
                entry = {"type": "rejection", "action": action, "reason": reason,
                         "error_type": error_type}
                if receipt is not None:
                    entry["receipt"] = receipt
                append(rejected, entry, create=not rejected.exists())
    except OSError:
        pass


def rejection_summary(path, record):
    """Read best-effort diagnostics without exposing free text or argv."""
    entries, snapshot, status = [], None, "not-recorded"
    try:
        try:
            fd = os.open(path.parent / "rejections.jsonl",
                         os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            data = b""
        else:
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                need(stat.S_ISREG(info.st_mode) and not (info.st_mode & 0o077),
                     "diagnóstico deve ser arquivo regular privado")
                data = stream.read(4 * MAX_REPORT_BYTES + 1)
            need(len(data) <= 4 * MAX_REPORT_BYTES, "diagnóstico acima do limite")
            status = "recorded"
        allowed = COMMAND_EVENTS | set(MARK_EVENTS) | {
            "event", "run", "discard", "close", "close-manual", "abandon", "reopen",
            "review-pass", "review-result", "review-interrupted", "record-delivery", "tool-update", "regularize"}
        for index, line in enumerate(data.splitlines(), 1):
            row = json.loads(line)
            need(isinstance(row, dict) and row.get("type") == "rejection", "diagnóstico inválido")
            action, seq = row.get("action"), row.get("receipt")
            entries.append({"index": index, "action": action if isinstance(action, str) and action in allowed else "other",
                            "receipt": seq if type(seq) is int and seq > 0 else None})
        snapshot = {"sha256": hashlib.sha256(data).hexdigest(), "count": len(entries)}
    except (OSError, ValueError, TypeError):
        entries, status = [], "unavailable"
    ack = record.get("rejection_ack")
    return {"status": status, "snapshot": snapshot, "entries": entries,
            "acknowledged": ack, "matches_ack": snapshot == ack if ack is not None else None,
            "limit": "Diagnóstico auxiliar best-effort, não recibo; ausência não prova ausência de rejeições. Confira o arquivo privado."}


def attempt_summary(record):
    return {"mode": "linked-retry" if record.get("attempt_evidence") else "historical-order",
            "discarded": record["discarded_attempts"], "retries": record.get("retry_history", []),
            "limit": "Tentativas tipadas descartadas; justificativa não prova equivalência semântica."}


def retry_signature(row):
    intent = row["intent"]
    return {"argv": hashlib.sha256(json.dumps(row["argv"], ensure_ascii=False).encode("utf-8")).hexdigest(),
            "marker": hashlib.sha256(json.dumps([intent.get("failure_kind"), intent.get("expected_failure")],
                                                ensure_ascii=False).encode("utf-8")).hexdigest()}


def retry_reason_valid(reason):
    return nonempty(reason) and len(reason) <= 1024 and not any(c in reason for c in "\r\n\x00")


def criterion_events(e, criteria):
    """One captured Red/Green may cover several explicit criteria."""
    if e["kind"] not in ("red", "green"):
        return [e]
    need(not ("id" in e and "ids" in e), "use id ou ids, não ambos")
    ids = e.get("ids", [e.get("id")])
    known = {c["id"] for c in criteria}
    need(isinstance(ids, list) and ids and all(isinstance(cid, str) and cid in known for cid in ids)
         and len(set(ids)) == len(ids), "critérios Red/Green inválidos")
    return [dict({k: v for k, v in e.items() if k != "ids"}, id=cid) for cid in ids]


def validate_prefix(record, events, append=False):
    prefix = {"criteria": record["criteria"], "events": record["events"] + events,
              "environment_prepare": record.get("environment_prepare", False), "inherited": record.get("inherited", ())}
    errors = check(prefix, final=False)
    need(not errors, "transição inválida: " + "; ".join(errors))
    if events[-1]["kind"] == "verify":
        # Validate ordering before executing/accepting final verification; failed
        # attempts remain a separate handoff condition so a retry can proceed.
        errors = check(dict(prefix, events=prefix["events"] + [{"kind": "handoff", "ref": "ordem de verificação"}]))
        need(not errors, "verificação fora de ordem: " + "; ".join(errors))
        # Append-time only: replayed history keeps its result; verify retries stay allowed.
        need(not append or not any(key[0] not in ("bootstrap", "verify") for key in record["failed_steps"]),
             "tentativa anterior à verificação ainda não repetida com sucesso")


def step_key(intent):
    return (intent["kind"], tuple(sorted(intent.get("ids", []))), intent["ref"])


def red_bootstrap_ids(criteria, ids):
    known = {c["id"] for c in criteria if c["kind"] == "new"}
    need(isinstance(ids, list) and all(isinstance(cid, str) and cid in known for cid in ids)
         and len(ids) == len(set(ids)),
         "bootstrap-ca exige IDs novos, conhecidos e sem duplicatas")
    return set(ids)


def validate_red_intent(record, intent):
    """Check a predeclared claim, not the semantic meaning of a test."""
    ids = intent.get("ids")
    kind = intent.get("failure_kind")
    marker = intent.get("expected_failure")
    need(isinstance(ids, list) and bool(ids) and all(isinstance(cid, str) for cid in ids),
         "Red exige CA explícitos")
    need(kind in ("functional", "bootstrap"),
         "Red exige --failure-kind functional ou bootstrap")
    need(isinstance(marker, str) and 8 <= len(marker.strip()) <= 512
         and marker == marker.strip() and not any(c in marker for c in "\r\n\x00"),
         "Red exige --expect-failure literal específico, de 8 a 512 caracteres em uma linha")
    if record.get("criterion_evidence"):
        need(len(ids) == 1, "Red focalizado exige um único CA; filtre o teste correspondente")
    bootstrap = record["red_bootstrap_ids"]
    need(all((cid in bootstrap) == (kind == "bootstrap") for cid in ids),
         "falha de bootstrap não comprova CA funcional; separe os critérios e o Red")


def log_contains_marker(path, marker):
    # Match literal UTF-8, never run a regex supplied by the executor.
    needle = marker.encode("utf-8")
    with path.open("rb") as stream:
        tail = b""
        while True:
            chunk = stream.read(65536)
            if not chunk:
                return False
            data = tail + chunk
            if needle in data:
                return True
            tail = data[-(len(needle) - 1):]


def integrations_mode(mode):
    return {"mode": mode, "ponytail": "not-declared",
            "limit": "Declaração do executor; não prova invocação nem ordem real. Confira check-skill-trace.py."}


def replay(path, extra=None, review_contents=None, reference_contents=None):
    need(path.is_file() and not path.is_symlink(), "journal ausente ou inválido")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if extra is not None:
        rows.append(extra)
    need(rows and rows[0]["type"] == "init", "init ausente")
    header = rows[0]
    need(header.get("schema") == 3 and nonempty(header.get("root")),
         "journal de schema anterior; preserve-o, não reconstrua evidências")
    review_start = reviewed = verified = None
    record = {"criteria": header["criteria"], "events": [{"kind": "plan", "ref": header["ref"]}], "failed_steps": set(),
              "command_exits": [], "command_durations": [], "last_decision": None,
              "discarded_attempts": [], "command_receipts": {}}
    if "write_baseline" in header:
        need(valid_write_snapshot(header["write_baseline"]), "baseline de escrita inválida")
        record["write_files"] = dict(header["write_baseline"])
        record["observed_write_events"] = 0
    record["opened_at"], record["write_baseline"] = header.get("at", ""), header.get("write_baseline")
    if "disclosure" in header:
        need(header["disclosure"] is True, "modo de avisos inválido")
        record["disclosure"] = True
    if "demand" in header:
        need(valid_demand(header["demand"]), "demanda inválida no init")
        record["demand"] = header["demand"]
    if "previous" in header:
        need(record.get("disclosure") and valid_previous(header["previous"]), "journals anteriores inválidos no init")
        record["previous"] = header["previous"]
        record["inherited"] = sorted({c["id"] for c in record["criteria"] if c["kind"] == "new"}
                                     & set(header["previous"][-1]["greens"]))
    if "inventory" in header:
        need(header["inventory"] == "present", "modo de inventário inválido")
        record["inventory"] = "present"
    if "profile" in header:
        need(header["profile"] in PROFILES, "perfil inválido no init")
        record["profile"] = header["profile"]
        record["waiver_decisions"] = {}
    if "lowered" in header:
        need(valid_lowered(header["lowered"], record.get("profile")), "redução de perfil inválida no init")
        record["lowered"] = header["lowered"]
    if "changed_kind" in header:
        item, kinds = header["changed_kind"], {c["id"]: c["kind"] for c in record["criteria"]}
        need(isinstance(item, dict) and set(item) == {"ids", "authorization"} and nonempty(item["authorization"])
             and isinstance(item["ids"], list) and bool(item["ids"])
             and all(kinds.get(cid) in ("environment", "manual") for cid in item["ids"]), "mudança de tipo inválida no init")
        record["changed_kind"] = item
    if "guard" in header:
        item = header["guard"]
        need(isinstance(item, dict) and nonempty(item.get("state"))
             and (set(item) == {"state"} if item["state"] == "ativo" else
                  set(item) == {"state", "authorization"} and nonempty(item["authorization"])), "estado do guard inválido no init")
        record["guard"] = dict(item)
    if "independent" in header:
        item = header["independent"]
        need(isinstance(item, dict) and set(item) == {"paths", "authorization"} and nonempty(item["authorization"])
             and isinstance(item["paths"], list) and bool(item["paths"]) and all(nonempty(path) for path in item["paths"]),
             "declaração de independência inválida no init")
        record["independent"] = item
    if "no_task" in header:
        need(nonempty(header["no_task"]), "--no-task exige motivo real")
        record["no_task"] = header["no_task"]
    if "integrations" in header:
        need(header["integrations"] in ("complete", "core-only"), "modo de integrações inválido")
        record["integrations"] = integrations_mode(header["integrations"])
    if "review_verdicts" in header:
        need(header["review_verdicts"] is True, "modo de veredito inválido")
        record["review_verdicts"] = True
        need(header.get("reviewer_origin", True) is True, "modo de origem inválido")
        record["reviewer_origin"] = "reviewer_origin" in header
        record["review_rounds"] = []
        record["review_interruptions"] = []
        record["open_review_target"] = None
    if "review_chain" in header:
        need(header["review_chain"] is True and "write_files" in record
             and record.get("review_verdicts"), "modo causal exige observação e vereditos")
        record["review_chain"] = True
    if "red_evidence" in header:
        need(header["red_evidence"] is True and record.get("review_chain"),
             "modo Red focalizado exige observação de escrita e vereditos")
        record["red_evidence"] = True
        record["red_bootstrap_ids"] = red_bootstrap_ids(record["criteria"], header.get("red_bootstrap_ids"))
    else:
        need("red_bootstrap_ids" not in header, "bootstrap-ca exige modo Red focalizado")
    if "criterion_evidence" in header:
        need(header["criterion_evidence"] is True and record.get("red_evidence"),
             "evidência por CA exige modo Red focalizado")
        record["criterion_evidence"] = True
    need(record.get("criterion_evidence") or all(c["kind"] != "environment" for c in record["criteria"]),
         "CA de ambiente exige --criterion-evidence")
    if "attempt_evidence" in header:
        need(header["attempt_evidence"] is True and record.get("criterion_evidence"),
             "rastreio de tentativas exige evidência por CA")
        record["attempt_evidence"] = True
        record["retry_history"] = []
        record["failed_signatures"] = {}
    if "environment_prepare" in header:
        need(header["environment_prepare"] is True and record.get("criterion_evidence")
             and any(c["kind"] == "environment" for c in record["criteria"]),
             "preparação de ambiente exige CA de ambiente e evidência por CA")
        record["environment_prepare"] = True
    if "target_evidence" in header:
        need(header["target_evidence"] is True and record.get("review_chain"),
             "modo de alvo exige observação e vereditos")
        record["target_evidence"] = True
        record["copy_sessions"] = {}
        record["copy_receipts"] = []
    if "copy_sequence_evidence" in header:
        need(header["copy_sequence_evidence"] is True and record.get("target_evidence"),
             "sequência de cópia exige modo de alvo")
        record["copy_sequence_evidence"] = True
        record["copy_sequence"] = []
        record["copy_retry_prefix"] = []
    if "reference_evidence" in header:
        need(header["reference_evidence"] is True, "modo de referência inválido")
        record["reference_evidence"] = True
        record["reference_captures"] = {}
    if "tool_manifest" in header:
        need(record.get("reference_evidence") and valid_tool_manifest(header["tool_manifest"]),
             "manifesto de ferramental inválido ou sem evidência de referência")
        record["tool_manifest"] = header["tool_manifest"]
    last_review_target = None
    review_cursor = 0
    # Typed Red receipt -> key, exit, stable target, events before it, pending/rejected.
    # Pending lives per receipt: acting on one attempt never clears another with the same key.
    attempts = {}
    record["reclassified"] = set()
    # Validate criterion schema immediately, even for an unfinished execution.
    check(record)
    refs, pending, active, closed, count = set(), [], None, False, 0
    for row in rows[1:]:
        typ = row["type"]
        if row is extra:  # appends see every pending attempt, also those a legacy red-reject left behind
            record["failed_steps"].update(a["key"] for a in attempts.values() if a["pending"])
        need("tool_close" not in row or (typ == "close" and "tool_manifest" in record),
             "snapshot de ferramental reservado ao close")
        if typ == "delivery":
            need(closed and not record.get("manual_close") and record.get("delivery")
                 and nonempty(row.get("ref")) and valid_target(row.get("target"))
                 and row.get("before") == record.get("delivery_target", verified),
                 "registro de entrega sem fechamento ou alvo anterior válido")
            record["delivery_target"] = row["target"]
            continue
        need(not closed, "journal já encerrado")
        if typ == "decision":
            need(row.get("state") in ("PENDENTE", "BLOQUEADO") and nonempty(row.get("ref")), "decisão inválida")
            record["last_decision"] = row["state"]
            continue
        if typ == "tool-update":
            # Authorized transition to the installed tool; the init manifest and earlier rows stay.
            baseline = record.get("tool_manifest")
            need(baseline is not None and active is None and not pending and review_start is None
                 and valid_tool_manifest(row.get("tool_manifest")) and row["tool_manifest"] != baseline
                 and row.get("before") == manifest_hash(baseline)
                 and nonempty(row.get("authorization")) and nonempty(row.get("ref")),
                 "tool-update exige manifesto do init, ferramental diferente, before correspondente, "
                 "autorização e nenhum comando ou revisão aberta")
            need(record["events"][-1]["kind"] != "handoff", "tool-update após handoff exige reopen")
            changed = changed_tools(baseline, row["tool_manifest"])
            refs.difference_update(name for name in REFERENCES if "references/" + name + ".md" in changed)
            record.setdefault("tool_updates", []).append(
                {"before": row["before"], "after": manifest_hash(row["tool_manifest"]), "changed": changed})
            record["tool_manifest"] = row["tool_manifest"]
            # Earlier review/verification ran under the previous tool: require them again before handoff.
            reviewed = verified = None
            refs.discard("verificacao")
            continue
        if typ == "regularize":  # from here on, today's closing rules; earlier rows prove nothing new
            missing = unregularized(record)
            need(missing, "perfil e integrações já constam deste journal")
            need(active is None and not pending and nonempty(row.get("authorization")) and nonempty(row.get("ref"))
                 and row.get("profile") in PROFILES and row.get("integrations") in ("complete", "core-only"),
                 "regularize exige --profile, --integrations, --authorization e --ref, sem comando pendente")
            need("profile" in missing or row["profile"] == record["profile"], "o journal já declara outro perfil")
            need("integrations" in missing or row["integrations"] == record["integrations"]["mode"],
                 "o journal já declara outro modo de integrações")
            if "profile" in missing:
                record["profile"] = row["profile"]
                record["waiver_decisions"] = {}
            if "integrations" in missing:
                record["integrations"] = integrations_mode(row["integrations"])
            record["regularized"] = {"at": row.get("at", ""), "missing": missing}  # authorization/ref stay in the journal
            continue
        if typ == "abandon":  # ends even an interrupted journal; it can never be an approval
            need(nonempty(row.get("ref")), "abandon exige motivo real")
            record["abandoned"] = row["ref"]
            record["manual_close"] = True
            record["last_decision"] = "ABANDONADO"
            closed = True
            continue
        if typ == "close-manual":
            need(active is None and not pending and nonempty(row.get("authorization"))
                 and nonempty(row.get("ref")), "encerramento manual sem autorização, fundamento ou com comando pendente")
            record["manual_close"] = True
            record["last_decision"] = "MANUAL"
            closed = True
            continue
        if typ == "reopen":
            need(active is None and not pending and record["events"][-1]["kind"] == "handoff"
                 and nonempty(row.get("ref")), "reabertura inválida")
            record["events"].pop()
            record.pop("rejection_ack", None)
            continue
        if typ == "close":
            need(active is None and not pending and not check(record)
                 and nonempty(row.get("ref")) and row.get("target") == verified, "encerramento sem handoff consistente")
            need("no_delivery" not in row or (nonempty(row["no_delivery"]) and "delivery" not in row),
                 "dispensa de snapshot exige motivo e exclui a entrega")
            if "no_delivery" in row:
                record["no_delivery"] = row["no_delivery"]
            require_decided(record, row["target"], replaying=row is not extra)
            need(row is not extra or not unregularized(record),  # closed journals keep the rules they closed by
                 "journal anterior sem " + " e ".join(unregularized(record)) + ": com autorização da pessoa, registre "
                 "regularize --profile ... --integrations ... --authorization ... --ref ..., ou use close-manual autorizado")
            if "delivery" in row:
                need(valid_delivery(row["delivery"]), "snapshot de entrega inválido")
                record["delivery"] = row["delivery"]
            if "tool_manifest" in record:
                need(row.get("tool_close") == manifest_hash(record["tool_manifest"]),
                     "close sem snapshot de ferramental correspondente ao init")
                record["tool_close"] = row["tool_close"]
            record["last_decision"] = "ATENDIDO"
            closed = True
            continue
        decision = typ == "event" and row["event"].get("kind") == "waiver-decision"  # --no-delivery is only known at close
        need(decision or record["events"][-1]["kind"] != "handoff", "handoff já emitido; reabra com motivo")
        if typ == "review-interrupted":
            need(record.get("review_verdicts") and review_start is not None
                 and active is None and not pending,
                 "interrupção exige rodada aberta no modo de vereditos, sem comando pendente")
            need(row.get("reason") in REVIEW_INTERRUPTION_REASONS and nonempty(row.get("ref"))
                 and row.get("target") == review_start and valid_target(row.get("observed_target")),
                 "interrupção sem motivo ou alvo válido")
            files = row.get("report_files")
            if row is extra and review_contents is not None:
                need(isinstance(files, dict) and set(files) <= REVIEW_AXES
                     and files == {axis: hashlib.sha256(data).hexdigest()
                                   for axis, data in review_contents.items()},
                     "hash de retorno parcial divergente")
            else:
                verify_report_files(path, files, partial=True)
            # No verdict from this row contributes to completion, even if bytes contain PASS.
            record["review_interruptions"].append({
                "reason": row["reason"], "target": review_start,
                "observed_target": row["observed_target"],
                "archived_axes": sorted(files), "missing_axes": sorted(REVIEW_AXES - set(files)),
                "after_completed_rounds": len(record["review_rounds"]),
            })
            record["open_review_target"] = None
            review_start = reviewed = verified = None
            refs.discard("verificacao")
            continue
        if typ == "start":
            need(active is None and row["seq"] == count + 1, "comando interrompido ou fora de ordem")
            need(isinstance(row["argv"], list) and row["argv"] and nonempty(row["argv"][0]) and all(isinstance(x, str) for x in row["argv"])
                 and nonempty(row["cwd"]), "comando inválido")
            if record.get("red_evidence") and isinstance(row.get("intent"), dict) and row["intent"].get("kind") == "red":
                validate_red_intent(record, row["intent"])
            if record.get("attempt_evidence") and isinstance(row.get("intent"), dict):
                key = step_key(row["intent"])
                previous = record["failed_signatures"].get(key)
                signature = retry_signature(row)
                changed = sorted(name for name in signature if previous and signature[name] != previous["signature"][name])
                if changed:
                    need(retry_reason_valid(row.get("changed_reason")),
                         "retentativa mudou argv ou marcador; informe --changed-reason antes de executar")
                else:
                    need("changed_reason" not in row, "--changed-reason somente em retentativa com alteração")
                if previous:
                    record["retry_history"].append({"previous_receipt": previous["receipt"], "receipt": row["seq"],
                                                    "changed": changed, "reason_recorded": bool(changed)})
            else:
                need("changed_reason" not in row, "--changed-reason exige modo de tentativas e comando tipado")
            if record.get("target_evidence") and isinstance(row.get("intent"), dict) and row["intent"].get("kind") == "bootstrap":
                copy = row.get("copy_evidence")
                need(isinstance(copy, dict) and set(copy) == {"paths", "target", "initial"},
                     "bootstrap exige evidência de cópia selecionada")
                valid_copy_root(Path(row["cwd"]), Path(header["root"]), path)
                expected = manifest_hash(selected_manifest(record["write_files"], copy["paths"]))
                previous = record["copy_sessions"].get(row["cwd"])
                if record.get("copy_sequence_evidence"):
                    need(not record["copy_sessions"] or previous is not None,
                         "bootstrap da mesma rodada exige a mesma cópia isolada")
                    index = len(record["copy_sequence"])
                    retry = record["copy_retry_prefix"]
                    need(index >= len(retry) or row["intent"]["ref"] == retry[index],
                         "repita a sequência limpa conhecida desde o primeiro passo com referências estáveis")
                need(copy["target"] == expected and row.get("target") == reviewed
                     and type(copy["initial"]) is bool and copy["initial"] == (previous is None)
                     and (previous is None or previous == expected),
                     "manifesto da cópia não corresponde ao alvo ou sessão")
            else:
                need("copy_evidence" not in row, "metadados da cópia reservados ao bootstrap")
            count += 1
            active = row
        elif typ == "result":
            need(active is not None and row["seq"] == active["seq"] and type(row["exit"]) is int,
                 "resultado sem comando correspondente")
            log = path.parent / f"command-{count:04}.log"
            need(log.is_file() and not log.is_symlink() and digest(log) == row["sha256"],
                 "log ausente ou alterado")
            if "verificacao" in refs or record.get("review_chain"):
                need(valid_target(active.get("target")) and valid_target(row.get("target")),
                     "comando sem fingerprint")
            record["command_exits"].append(row["exit"])
            intent = active.get("intent") or {}
            if intent.get("kind") == "red":
                attempts[row["seq"]] = {"key": step_key(intent), "exit": row["exit"], "events_at": len(record["events"]),
                                        "stable": valid_target(row.get("target")) and active.get("target") == row.get("target"),
                                        "pending": False, "rejected": False}
            record["command_receipts"][row["seq"]] = {
                "receipt": row["seq"], "exit": row["exit"], "kind": intent.get("kind"),
                "criteria": sorted(intent.get("ids", [])), "disposition": "unassociated"}
            duration = row.get("duration_ms")
            if type(duration) is int and duration >= 0:
                record["command_durations"].append(duration)
            if "copy_evidence" in active:
                need("copy_target" in row and (row["copy_target"] is None or valid_target(row["copy_target"])),
                     "resultado sem fingerprint da cópia")
            else:
                need("copy_target" not in row, "fingerprint de cópia sem início correspondente")
            pending.append(dict(row, before=active.get("target"), intent=active.get("intent"),
                                copy_evidence=active.get("copy_evidence"), cwd=active["cwd"],
                                signature=retry_signature(active) if record.get("attempt_evidence") and active.get("intent") else None))
            active = None
        elif typ == "discard":
            need(active is None and pending and nonempty(row.get("ref")), "descarte exige tentativa capturada e motivo")
            for receipt in pending:
                record["command_receipts"][receipt["seq"]]["disposition"] = "discarded"
                if receipt.get("intent"):
                    key = step_key(receipt["intent"])
                    record["failed_steps"].add(key)
                    record["discarded_attempts"].append({"receipt": receipt["seq"], "kind": key[0],
                                                         "criteria": list(key[1]), "exit": receipt["exit"]})
                    if record.get("attempt_evidence"):
                        record["failed_signatures"][key] = {"receipt": receipt["seq"], "signature": receipt["signature"]}
                    if record.get("target_evidence") and receipt["intent"]["kind"] == "bootstrap":
                        record["copy_sessions"].clear()
                        if record.get("copy_sequence_evidence"):
                            attempted = record["copy_sequence"] + [receipt["intent"]["ref"]]
                            if len(attempted) > len(record["copy_retry_prefix"]):
                                record["copy_retry_prefix"] = attempted
                            record["copy_sequence"] = []
                    if receipt["intent"]["kind"] == "red":
                        new = attempts[receipt["seq"]]
                        # A repeat of the same key supersedes earlier functional failures of it, and a born-green
                        # repeat supersedes earlier born-green ones; a later failure never hides a born green.
                        # An infrastructure failure (exit 126+) stays pending until a valid Red of its key.
                        for old in attempts.values():
                            if (old["key"] == new["key"] and old["pending"] and old["exit"] < 126
                                    and (old["exit"] or not new["exit"])):
                                old["pending"] = False
                        new["pending"] = True
            pending.clear()
        elif typ == "event":
            need(active is None, "comando interrompido; não reconstrua resultado")
            e = dict(row["event"])
            k = e["kind"]
            target = e.get("target")
            # Preserve historical replay, but do not silently replace an open
            # round or record corrections before documenting its interruption.
            if row is extra and record.get("review_chain") and review_start is not None:
                need(k not in WRITE_EVENTS | {"scaffold", "review-start", "ignored"},
                     "rodada de revisão aberta; registre review-interrupted antes de corrigir ou reiniciar")
            need("born_green" not in e, "born_green é coletado pelo journal, não declarado")
            if row is extra:  # replay ignores these fields, as earlier checkers did
                need("unproven" not in e, "unproven é coletado pelo journal, não declarado")
                need("receipt" not in e or k == "red-reject-receipt", "--receipt reservado ao red-reject --receipt")
            need("review_snapshot" not in e or (record.get("review_chain") and k == "review-start"),
                 "snapshot reservado ao início de revisão causal")
            if record.get("review_chain") and last_review_target is not None:
                need(k != "scaffold", "após iniciar revisão use change, não scaffold")
            complete = record.get("integrations", {}).get("mode") == "complete"
            if k == "ponytail":
                need(complete and nonempty(e.get("ref")), "ponytail exige init --integrations complete e referência real")
                record["integrations"]["ponytail"] = "declared"
                continue
            if decision:
                need("profile" in record, "waiver-decision exige journal aberto com --profile")
                need(e.get("waiver") in ("no-delivery", *waiver_items(record)),
                     "dispensa não se aplica a este journal")
                need(nonempty(e.get("answer")) and nonempty(e.get("ref")) and valid_target(target),
                     "waiver-decision exige a resposta humana citada, referência e alvo")
                record["waiver_decisions"][e["waiver"]] = {key: e.get(key) for key in ("waiver", "task", "target", "answer", "ref", "authorship")}
                continue
            if k == "ignored":
                files = e.get("write_ignored")
                need(record.get("target_evidence") and nonempty(e.get("ref"))
                     and isinstance(files, dict) and files
                     and all(record["write_files"].get(name) == sha for name, sha in files.items()),
                     "ignored exige --target-evidence, motivo e arquivo inalterado do inventário")
                for name in files:
                    del record["write_files"][name]
                note_tests(record, e)
                record.setdefault("ignored_files", []).extend(sorted(files))
                continue
            administrative = k == "change" and not (e.get("ids") or e.get("material") or e.get("environment"))
            if "integrations" in record and administrative:  # observed paths decide, not the declaration
                need(all(name.startswith("docs/") and name.endswith(".md") for name in e.get("write_delta") or [""]),
                     "change sem CA, material ou ambiente só para docs/**/*.md; nos demais arquivos declare --ca e a classificação real")
            if complete and record["integrations"]["ponytail"] != "declared":
                need(k not in ("scaffold", "test-write") and (k != "change" or administrative),
                     "invoque a skill ponytail e registre o evento ponytail antes da primeira escrita de implementação")
            replay_write(record, e)
            if "report_files" in e:
                need(k in ("review", "review-blocked"), "arquivos de parecer somente em revisão")
                if row is extra and review_contents is not None:
                    need(e["report_files"] == {axis: hashlib.sha256(data).hexdigest()
                                              for axis, data in review_contents.items()}, "hash de parecer divergente")
                else:
                    verify_report_files(path, e["report_files"])
            if record.get("review_verdicts") and k in ("review", "review-blocked"):
                need("report_files" in e, "vereditos exigem os dois pareceres originais via review-result")
                files = e["report_files"]
                need(len(set(files.values())) == 2, "pareceres de eixos distintos exigidos")
                contents = (review_contents if row is extra and review_contents is not None else
                            {axis: read_report(report_path(path, sha)) for axis, sha in files.items()})
                verdicts = review_verdicts(contents, target if record["reviewer_origin"] else None)
                blocked = "BLOCKED" in verdicts.values()
                need(e.get("verdicts") == verdicts and e.get("blocking") is blocked
                     and k == ("review-blocked" if blocked else "review"),
                     "evento diverge dos vereditos arquivados")
                record["review_rounds"].append({"verdicts": verdicts, "target": target})
                if record["reviewer_origin"]:
                    need(valid_reviewers(e.get("reviewers")),
                         "cada eixo exige origem e identidade do revisor, com subagentes distintos")
                    record["review_rounds"][-1].update(reviewers=e["reviewers"], report_files=files)
            else:
                need(k != "review-blocked" and "verdicts" not in e,
                     "vereditos exigem init --review-verdicts")
            if needs_target(k, record):
                need(valid_target(target), "evento sem fingerprint")
            if "failure_kind" in e or "expected_failure" in e:
                need(k == "red" and record.get("red_evidence"),
                     "metadados de falha reservados ao Red focalizado")
            need(nonempty(e.get("ref")) and k != "plan" and "exit" not in e and "receipts" not in e,
                 "evento inválido; exit/receipts são coletados pelo journal")
            if k in COMMAND_EVENTS:
                need(bool(pending), "evento sem comandos capturados")
                if k == "environment-check":
                    need(record.get("criterion_evidence") and len(pending) == 1
                         and pending[0].get("intent") is not None,
                         "environment-check exige modo por CA e comando tipado")
                intents = [r["intent"] for r in pending if r.get("intent")]
                if intents:
                    need(len(pending) == 1 and intents[0] == {key: value for key, value in e.items() if key != "target"},
                         "comando tipado só pode comprovar sua intenção original")
                if k == "regression" and set(e.get("ids") or ()) & record["reclassified"]:
                    need(len(pending) == 1 and len(intents) == 1 and valid_target(target)
                         and pending[0].get("before") == target == pending[0].get("target"),
                         "CA reclassificado exige regressão tipada com alvo estável")
                if k in ("red", "green"):
                    need(len(pending) == 1, "Red/Green exige um comando focalizado")
                    if k == "red":
                        need(0 < pending[0]["exit"] < 126, "Red não pode ser erro de lançamento ou interrupção")
                        if record.get("red_evidence"):
                            need(len(intents) == 1, "Red focalizado exige comando tipado; run/event não comprova Red")
                            validate_red_intent(record, intents[0])
                            log = path.parent / f'command-{pending[0]["seq"]:04}.log'
                            need(log_contains_marker(log, intents[0]["expected_failure"]),
                                 "falha esperada não encontrada no log; Red não comprovado")
                if record.get("review_chain") and k in CHAIN_COMMANDS:
                    need(all(r.get("before") == target == r.get("target") for r in pending),
                         "evidência de CA exige alvo estável antes/depois do comando")
                if k == "bootstrap" and record.get("target_evidence"):
                    need(len(pending) == 1 and isinstance(pending[0].get("copy_evidence"), dict),
                         "bootstrap exige cópia limpa vinculada ao comando tipado")
                    receipt = pending[0]
                    copy = receipt["copy_evidence"]
                    need(receipt.get("copy_target") == copy["target"],
                         "arquivos selecionados da cópia mudaram durante bootstrap")
                    record["copy_sessions"][receipt["cwd"]] = copy["target"]
                    if record.get("copy_sequence_evidence"):
                        record["copy_sequence"].append(e["ref"])
                    record["copy_receipts"].append({"receipt": receipt["seq"], "original_target": target,
                                                    "copy_target": copy["target"], "files": len(copy["paths"]),
                                                    "initial": copy["initial"]})
                if k == "verify" and record.get("copy_sequence_evidence"):
                    need(len(record["copy_sequence"]) >= len(record["copy_retry_prefix"]),
                         "bootstrap interrompido: repita toda a sequência conhecida")
                if k in ("bootstrap", "verify"):
                    need("verificacao" in refs, "leia verificacao antes dos comandos")
                    need(target == reviewed and all(r.get("before") == target == r.get("target") for r in pending),
                         "alvo mudou desde revisão ou durante comandos finais; revise e verifique novamente")
                e["exit"] = next((r["exit"] for r in pending if r["exit"] != 0), 0)
                need((e["exit"] != 0) if k == "red" else (e["exit"] == 0),
                     "resultado incompatível; registre tentativa falha e corrija")
                e["receipts"] = [r["seq"] for r in pending]
                for receipt in pending:
                    record["command_receipts"][receipt["seq"]].update(
                        kind=k, criteria=sorted(e.get("ids", [e["id"]] if "id" in e else [])),
                        disposition="associated")
                for intent in intents:
                    record["failed_steps"].discard(step_key(intent))
                    if record.get("attempt_evidence"):
                        record["failed_signatures"].pop(step_key(intent), None)
                    for attempt in attempts.values():
                        if attempt["key"] == step_key(intent):
                            attempt["pending"] = False
                pending.clear()
            else:
                need(not pending, "associe comandos ao evento antes de prosseguir")
            if k == "review-start":
                need("guard" not in e or nonempty(e["guard"]), "estado do guard inválido em review-start")
                if e.get("guard", "ativo") != "ativo" and "guard" in record:
                    record["guard"]["at_review"] = e["guard"]
                need("revisao" in refs, "leia revisao antes de iniciar revisão: read JOURNAL --name revisao")
                events = record["events"]
                if record.get("review_chain"):
                    snapshot = e.get("review_snapshot")
                    need(valid_write_snapshot(snapshot), "review-start sem snapshot observado")
                    if last_review_target is None:
                        if record.get("target_evidence"):
                            need(snapshot == record["write_files"],
                                 "alterações não registradas desde init; confira baseline e deltas reais: "
                                 + snapshot_gap(snapshot, record["write_files"]))
                        else:
                            # Preserve the historical first-review baseline.
                            record["write_files"] = dict(snapshot)
                    else:
                        need(snapshot == record["write_files"],
                             "alterações não registradas desde revisão anterior; registre delta real: "
                             + snapshot_gap(snapshot, record["write_files"]))
                        if target != last_review_target:
                            delta = events[review_cursor:]
                            writes = [i for i, item in enumerate(delta) if item["kind"] in WRITE_EVENTS]
                            need(writes and delta[writes[-1]].get("target") == target,
                                 "novo alvo de revisão exige change/test-write observado no alvo atual")
                            affected = set()
                            all_ids = {c["id"] for c in record["criteria"]}
                            for i in writes:
                                affected.update(delta[i]["ids"] or all_ids)
                            # All affected evidence must be collected after the final recorded write,
                            # at exactly the target to be reviewed. No old Green or external log suffices.
                            proven = set()
                            manual = {c["id"] for c in record["criteria"] if c["kind"] == "manual"}
                            for item in delta[writes[-1] + 1:]:
                                if item.get("target") != target:
                                    continue
                                if item["kind"] == "green" or (item["kind"] == "manual" and item["id"] in manual):
                                    proven.add(item["id"])
                                elif item["kind"] in ("regression", "environment-check"):
                                    proven.update(item["ids"])
                            need(affected <= proven,
                                 "novo alvo de revisão exige regressão/evidência dos CA afetados no alvo atual: "
                                 + ", ".join(sorted(affected - proven)))
                    last_review_target = target
                    review_cursor = len(events)
                covered = {}
                check(record, final=False, coverage=covered)
                need(not any(key[0] not in ("bootstrap", "verify") for key in record["failed_steps"]),
                     "tentativa anterior à revisão ainda não repetida com sucesso")
                need(all(c["id"] in covered for c in record["criteria"] if c["kind"] != "manual"),
                     "revisão exige evidência automatizada dos critérios afetados")
                if record.get("target_evidence"):
                    record["copy_sessions"].clear()
                if record.get("copy_sequence_evidence"):
                    # Preserve the known retry obligation across a new review.
                    # Successful sequences from an earlier target are not reused.
                    record["copy_sequence"] = []
                review_start = target
                record["open_review_at"] = row.get("at")
                record["last_started_review_target"] = target
                if record.get("review_verdicts"):
                    record["open_review_target"] = target
                reviewed = verified = None
                refs.discard("verificacao")
                continue
            need("reference_sha256" not in e or (k == "read" and record.get("reference_evidence")),
                 "hash de referência reservado à recuperação tipada")
            if k == "read":
                name = e["name"]
                need(name in REFERENCES, "referência desconhecida")
                if record.get("reference_evidence"):
                    sha = e.get("reference_sha256")
                    need(valid_target(sha), "read exige referência efetivamente recuperada pelo comando tipado")
                    if "tool_manifest" in record:
                        need(sha == record["tool_manifest"]["references/" + name + ".md"],
                             "referência diverge dos bytes registrados no init")
                    if row is extra and reference_contents is not None:
                        need(hashlib.sha256(reference_contents).hexdigest() == sha,
                             "hash de referência divergente")
                    else:
                        verify_reference_file(path, sha)
                    record["reference_captures"][name] = sha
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
            if k in ("review", "review-blocked", "review-manual"):
                need("revisao" in refs, "leia revisao antes de revisar: read JOURNAL --name revisao")
                need(review_start is not None and target == review_start,
                     "alvo alterado durante revisão ou review-start ausente; reinvoque revisão")
                reviewed = None if k == "review-blocked" else target
                verified = None
                review_start = None
                if record.get("review_verdicts"):
                    record["open_review_target"] = None
                if k in ("review", "review-blocked"):
                    reports = e.get("reports", {})
                    need(isinstance(reports, dict) and set(reports) == {"Standards", "Spec"}
                         and all(nonempty(v) for v in reports.values())
                         and len(set(reports.values())) == 2 and e.get("blocking") is (k == "review-blocked"),
                         "pareceres distintos dos dois eixos e resultado coerente exigidos")
            if k == "verify":
                verified = target
            need("rejection_ack" not in e or (k == "handoff" and record.get("attempt_evidence")),
                 "reconhecimento reservado ao handoff no modo de tentativas")
            need("notices_ack" not in e or (k == "handoff" and record.get("disclosure")), "reconhecimento de avisos reservado ao handoff")
            if k == "handoff":
                need(not record.get("disclosure") or e.get("notices_ack") == notice_snapshot(record),
                     "handoff exige reconhecer os avisos atuais")
                if record.get("attempt_evidence"):
                    ack = e.get("rejection_ack")
                    need(isinstance(ack, dict) and set(ack) == {"sha256", "count"}
                         and valid_target(ack["sha256"]) and type(ack["count"]) is int and ack["count"] >= 0,
                         "handoff exige snapshot das rejeições observadas")
                    record["rejection_ack"] = ack
                need(target == reviewed == verified, "alvo atual não corresponde à revisão/verificação")
                require_decided(record, target, replaying=row is not extra)
                errors = check(dict(record, events=record["events"] + [e]))
                need(not errors, "handoff inconsistente: " + "; ".join(errors))
            rejected = None  # receipt rejected by this red-reject
            e.pop("unproven", None)
            if k != "red-reject-receipt":
                e.pop("receipt", None)  # legacy red-reject: earlier checkers ignored this field
            if k == "red-reject-receipt":  # append and replay alike: a valid receipt, no fallback
                seq = e.get("receipt")
                attempt = attempts.get(seq) if type(seq) is int and isinstance(e.get("ids"), list) else None
                need(attempt is not None and set(attempt["key"][1]) == set(e["ids"]) and attempt["pending"],
                     "--receipt exige tentativa Red tipada descartada desses CA, ainda não rejeitada")
                if attempt["exit"]:
                    need(attempt["exit"] < 126,
                         "falha de infraestrutura: repita com mesmos --ref/--ca, não rejeite")
                    need(any(later > seq and set(a["key"][1]) == set(e["ids"]) for later, a in attempts.items()),
                         "Red não comprovado só pode ser rejeitado se superado por tentativa posterior dos mesmos CA")
                    e["unproven"] = True
                rejected = seq
            elif k == "red-reject" and isinstance(e.get("ids"), list):
                rejected = max((s for s, a in attempts.items() if a["pending"] and not a["exit"]
                                and set(a["key"][1]) == set(e["ids"])), default=None)
                if rejected is None and row is extra:
                    need(not any(a["pending"] and not a["exit"] and set(a["key"][1]) & set(e["ids"])
                                 for a in attempts.values()),
                         "há Red que nasceu verde: informe exatamente os CA do comando")
                # Append-time guard: a later failed retry with the same ref stays pending.
                need(rejected is None or row is not extra or not any(
                    s > rejected and a["pending"] and a["key"] == attempts[rejected]["key"]
                    for s, a in attempts.items()),
                     "tentativa posterior com a mesma referência ainda pendente; repita-a")
            if rejected is not None or k == "red-reject" and row is extra and isinstance(e.get("ids"), list):
                # Append-time guard: only a valid Red of the same key resolves an infrastructure failure.
                # Without a rejected attempt, the key of a default rejection is its CA.
                need(row is not extra or not any(a["pending"] and a["exit"] >= 126 and (
                    a["key"] == attempts[rejected]["key"] if rejected is not None
                    else set(a["key"][1]) == set(e["ids"])) for a in attempts.values()),
                     "falha de infraestrutura pendente com a mesma referência: repita até um Red válido, não rejeite")
            if rejected is not None:
                if not attempts[rejected]["exit"]:
                    e["born_green"] = list(attempts[rejected]["key"][1])
            if k == "reclassify":
                cid = e.get("id")
                need(any(c["id"] == cid for c in record["criteria"]), "critério desconhecido")
                need(record.get("target_evidence"), f"{cid}: reclassificação exige journal com --target-evidence")
                own = {s: a for s, a in attempts.items() if cid in a["key"][1]}
                need(not any(a["pending"] for a in own.values()),
                     f"{cid}: reclassificação exige cada tentativa Red resolvida ou rejeitada, sem Red pendente")
                last = own[max(own)] if own else None
                need(last is not None and not last["exit"] and last["stable"] and last["rejected"],
                     f"{cid}: reclassificação exige que a última tentativa Red seja nascida verde, rejeitada"
                     " e com alvo estável")
                need(not any(x["kind"] in ("test-write", "change") and cid in (x.get("ids") or ())
                             or x["kind"] == "change" and not x.get("ids") and (x.get("material") or x.get("environment"))
                             for x in record["events"][last["events_at"]:]),
                     f"{cid}: reclassificação exige nova tentativa: teste ou alteração do CA após a última tentativa Red")
            # Append-time guard only, so preserved journals replay unchanged.
            # A Red still unproven could never be repeated after the change; after a skeleton,
            # a document or a dependency it can, and often needs them.
            unproven = {key for key in record["failed_steps"] if key[0] == "red"}
            if row is extra and k == "change" and unproven and e.get("material") and not e.get("structural"):
                ids = e.get("ids") or [cid for key in unproven for cid in key[1]]
                need(not any(set(key[1]) & set(ids) for key in unproven),
                     "Red tipado sem comprovação: repita com mesmos --ref/--ca antes de implementar "
                     "(se nasceu verde, red-reject com motivo)")
            events = criterion_events(e, record["criteria"])
            validate_prefix(record, events, append=row is extra)
            record["events"].extend(events)
            note_tests(record, e)
            if rejected is not None:
                attempt = attempts[rejected]
                attempt.update(pending=False, rejected=True)
                record["command_receipts"][rejected]["rejected"] = True
                key = attempt["key"]
                # Default rejection clears its key as earlier checkers did; --receipt only when none is left.
                if k == "red-reject" or not any(a["pending"] and a["key"] == key for a in attempts.values()):
                    record["failed_steps"].discard(key)
                    if record.get("attempt_evidence"):
                        record["failed_signatures"].pop(key, None)
            if k == "reclassify":
                record["reclassified"].add(e["id"])
        else:
            raise ValueError("entrada desconhecida")
    if not closed:  # an active journal reports what its next append will enforce
        record["failed_steps"].update(a["key"] for a in attempts.values() if a["pending"])
    record["active_review_target"] = review_start
    return record, pending, active, closed, count, refs, reviewed, verified


def journal_errors(state, root, historical=False, coverage=None, current_target=None, diagnostics=None, tools=None):
    record, pending, active, closed, _, _, reviewed, verified = state
    errors = check(record, coverage=coverage)
    if not historical and (tools if tools is not None else tool_summary(record))["status"] not in ("match", "not-recorded"):
        errors.append("ferramental divergiu do init ou está indisponível; preserve o journal e confira report")
    if pending or active is not None:
        errors.append("comando sem associação ou interrompido")
    if record.get("open_review_target") is not None:
        errors.append("rodada de revisão aberta; faltam pareceres finais")
    elif record.get("review_interruptions") and reviewed is None:
        errors.append("revisão interrompida; nova rodada completa pendente")
    if (not historical and not closed and record.get("attempt_evidence")
            and record["events"][-1]["kind"] == "handoff" and diagnostics is not None
            and diagnostics["matches_ack"] is not True):
        errors.append("diagnóstico de rejeições mudou ou está indisponível; reabra e confira antes do close")
    if not historical and any(previous_status(item) == "alterado" for item in record.get("previous", [])):
        errors.append("journal anterior desta tarefa foi alterado depois do init; investigue antes de prosseguir")
    if historical:
        if not closed or record.get("manual_close"):
            errors.append("histórico exige close ATENDIDO")
    elif record["events"][-1]["kind"] == "handoff":
        expected = record.get("delivery_target", verified) if closed else verified
        actual = target_fingerprint(root, record) if current_target is None else current_target
        if not (reviewed == verified and actual == expected):
            errors.append("worktree mudou após revisão/verificação; " +
                          ("G4 histórico não valida o alvo atual; confira entrega ou revalide" if closed else "reabra e revalide"))
    return errors


def preparation_summary(record):
    steps = [{"receipts": e.get("receipts", []), "exit": e.get("exit")}
             for e in record["events"] if e["kind"] == "prepare"]
    return {"mode": "initial-environment" if record.get("environment_prepare") else "historical-order",
            "status": "captured" if steps else "not-recorded", "steps": steps,
            "limit": "Somente preparação associada; ausência de recibo não prova omissão nem dispensa, e presença não prova completude."}


def nonzero_breakdown(record):
    """Partition raw nonzero exits by recorded disposition, not test semantics."""
    groups = {"recorded_red": [], "discarded": [], "other": []}
    for seq, receipt in sorted(record["command_receipts"].items()):
        if receipt["exit"] == 0:
            continue
        if receipt["disposition"] == "discarded":
            group = "discarded"
        elif receipt["disposition"] == "associated" and receipt["kind"] == "red":
            group = "recorded_red"
        else:
            group = "other"
        groups[group].append(seq)
    return {key: {"count": len(seqs), "receipts": seqs} for key, seqs in groups.items()}


def resume_summary(state, coverage, errors, status, current_target, anchor, diagnostics, tools):
    """Locate pending checks without carrying forward claims of approval."""
    record, pending, active, closed, count, refs, reviewed, verified = state
    events = record["events"]
    last_review = next((e["kind"] for e in reversed(events)
                        if e["kind"] in ("review", "review-blocked", "review-manual")), None)
    missing = sorted(c["id"] for c in record["criteria"] if c["id"] not in coverage)
    failures = [{"kind": k, "criteria": list(ids)}
                for k, ids, _ in sorted(record["failed_steps"])]
    drift = current_target != anchor if anchor is not None else None
    checks = []
    if tools["status"] not in ("match", "not-recorded"):
        checks.append("TOOL_INTEGRITY_PENDING")
    if active is not None:
        checks.append("INTERRUPTED_COMMAND")
    if pending:
        checks.append("UNASSOCIATED_RECEIPTS")
    if record.get("manual_close"):
        checks.append("ABANDONED" if "abandoned" in record else "MANUAL_DECISION")
    elif drift:
        checks.append("TARGET_CHANGED")
    if not closed:
        if record.get("attempt_evidence") and (diagnostics["snapshot"] is None or
                (diagnostics["entries"] and diagnostics["matches_ack"] is not True)):
            checks.append("REJECTIONS_TO_REVIEW")
        if failures:
            checks.append("FAILED_COMMANDS")
        if missing:
            checks.append("MISSING_CRITERIA_EVIDENCE")
        if record.get("active_review_target") is not None:
            checks.append("OPEN_REVIEW")
        elif reviewed is None:
            checks.append("REVIEW_PENDING")
        if unregularized(record):
            checks.append("REGULARIZATION_PENDING")
        if undecided(record, reviewed):
            checks.append("WAIVER_DECISION_PENDING")
        if "bootstrap limpo final pendente" in errors:
            checks.append("CLEAN_BOOTSTRAP_PENDING")
        if record.get("copy_sequence_evidence") and len(record["copy_sequence"]) < len(record["copy_retry_prefix"]):
            checks.append("CLEAN_BOOTSTRAP_RETRY_PENDING")
        if "verificação completa final pendente" in errors:
            checks.append("FINAL_VERIFICATION_PENDING")
        if events[-1]["kind"] != "handoff":
            checks.append("HANDOFF_PENDING")
        elif not errors:
            checks.append("WORKFLOW_CLOSE_PENDING")
    if closed and not errors and not record.get("manual_close"):
        checks.append("CONFIRM_DELIVERY_SCOPE")
    durations = record["command_durations"]
    return {
        "schema": 3, "scope": "resume", "g4": status, "closed": closed,
        "last_decision": record["last_decision"], "last_event": events[-1]["kind"],
        "read_references": sorted(refs),
        "reference_access": reference_summary(record, refs),
        "preparation": preparation_summary(record), "integrations": record.get("integrations"),
        "profile": record.get("profile"), "regularized": record.get("regularized"),
        "waivers": waivers(record), "waiver_decisions": decided(record),
        "notices": notice_summary(record),
        "rejections": diagnostics, "attempts": attempt_summary(record),
        "tool_integrity": tools,
        "criteria_without_recorded_evidence": missing, "failed_steps": failures,
        "commands": {
            "started": count, "completed": len(record["command_exits"]),
            "active_seq": active["seq"] if active is not None else None,
            "unassociated_seqs": [receipt["seq"] for receipt in pending],
            "nonzero_exits": sum(code != 0 for code in record["command_exits"]),
            "nonzero_breakdown": nonzero_breakdown(record),
            "duration_samples": len(durations),
            "captured_duration_ms": sum(durations) if durations else None,
        },
        "review": {
            "last_kind": last_review, "open_target": record.get("active_review_target"),
            "reviewed_target": reviewed, "verified_target": verified,
            "completed_rounds": len(record.get("review_rounds", [])),
            "interruptions": len(record.get("review_interruptions", [])),
        },
        "target": {"anchor": anchor, "current": current_target, "changed": drift},
        "pending_checks": checks, "errors": errors,
        "limit": "Triagem derivada do journal, não autorização de retomada ou prova de G0-G3, semântica ou independência. Confira fontes canônicas, aprovações e delta; duração soma comandos capturados, não tempo total nem tokens.",
    }


def g4_status(record, errors, closed, historical=False):
    if "abandoned" in record:
        return "ABANDONADO"
    if record.get("manual_close"):
        return "MANUAL_REGISTRADO"
    if errors:
        return "PENDENTE"
    if historical:
        return "ATENDIDO_HISTORICO"
    return "ATENDIDO_REGISTRADO" if closed else "CONSISTENTE_SEM_CLOSE"


def resume_state(state, root, diagnostics):
    record, closed, reviewed = state[0], state[3], state[6]
    anchor = ((record.get("delivery_target") if closed else None)
              or record.get("active_review_target") or reviewed
              or record.get("last_started_review_target"))
    current_target = target_fingerprint(root, record) if anchor is not None else None
    coverage, tools = {}, tool_summary(record)
    errors = journal_errors(state, root, coverage=coverage, current_target=current_target,
                            diagnostics=diagnostics, tools=tools)
    return resume_summary(state, coverage, errors, g4_status(record, errors, closed), current_target, anchor,
                          diagnostics, tools)


NEXT_ACTION = {
    "TOOL_INTEGRITY_PENDING": "a skill mudou desde o init; peça autorização e registre tool-update",
    "INTERRUPTED_COMMAND": "um comando ficou sem resultado e o journal não continua; registre abandon e abra outro",
    "UNASSOCIATED_RECEIPTS": "associe o comando capturado ao evento ou registre discard",
    "TARGET_CHANGED": "arquivos mudaram desde a revisão sem registro; registre change --path (ou ignored --path, se só passou a ser ignorado) e refaça testes e revisão",
    "REJECTIONS_TO_REVIEW": "leia rejections.jsonl antes do handoff e siga as demais pendências",
    "FAILED_COMMANDS": "corrija e repita a tentativa com os mesmos --ref e --ca; Red que já passava: red-reject",
    "MISSING_CRITERIA_EVIDENCE": "registre a evidência dos critérios que faltam",
    "OPEN_REVIEW": "registre os dois pareceres com review-result (no Claude Code, --standards-transcript e --spec-transcript com o ID de cada subagente), ou review-interrupted",
    "ROUND_CHANGED": "arquivos mudaram com a rodada aberta; registre review-interrupted e só então change",
    "REVIEW_BLOCKED": "a última revisão foi BLOQUEADA; leia os pareceres e corrija os achados antes de nova rodada",
    "REVIEW_PENDING": "leia revisao, refaça a evidência dos CA afetados pela última escrita e abra a rodada com review-start",
    "REGULARIZATION_PENDING": "journal anterior às regras atuais; peça autorização e registre regularize (ou close-manual) antes do close",
    "WAIVER_DECISION_PENDING": "peça a decisão humana e registre waiver-decision",
    "CLEAN_BOOTSTRAP_PENDING": "leia verificacao e execute bootstrap na cópia limpa",
    "CLEAN_BOOTSTRAP_RETRY_PENDING": "repita a sequência de bootstrap desde o primeiro passo",
    "FINAL_VERIFICATION_PENDING": "leia verificacao e execute verify",
    "HANDOFF_PENDING": "registre handoff; se houver rejeições, leia rejections.jsonl e use --ack-rejections; se houver avisos, --ack-notices",
    "WORKFLOW_CLOSE_PENDING": "o workflow decide o close",
}


def next_action(state, root, summary):
    """What the verifier accepts now; combined states come before the plain table."""
    record, pending, active = state[:3]
    checks = summary["pending_checks"]
    review = summary["review"]
    if active is None and "TOOL_INTEGRITY_PENDING" in checks and (pending or review["open_target"] is not None):
        return ("a skill mudou com comando ou revisão em aberto e o journal não aceita a versão nova assim; "
                "restaure a versão anterior da skill, ou registre abandon e abra outro")
    if active is None and record["events"][-1]["kind"] == "handoff" \
            and set(checks) - {"REGULARIZATION_PENDING", "WAIVER_DECISION_PENDING", "WORKFLOW_CLOSE_PENDING"}:
        return "há pendência depois do handoff; registre reopen e rode active de novo"
    changed = summary["target"]["changed"]
    if changed and review["open_target"] is not None:
        checks = ["ROUND_CHANGED", *checks]
    elif changed and record.get("write_files") == write_snapshot(root, bool(record.get("target_evidence"))):
        # Already recorded: the old review or verification no longer counts, only a new round does.
        failed = any(step["kind"] not in ("bootstrap", "verify") for step in summary["failed_steps"])
        checks = [c for c in checks if c in ("TOOL_INTEGRITY_PENDING", "INTERRUPTED_COMMAND", "UNASSOCIATED_RECEIPTS",
                                             "MISSING_CRITERIA_EVIDENCE") or (c == "FAILED_COMMANDS" and failed)]
        checks.append("REVIEW_PENDING")
    elif (review["last_kind"] == "review-blocked" and review["open_target"] is None and record.get("review_rounds")
          and record["review_rounds"][-1]["target"] == summary["target"]["current"]):
        checks = ["REVIEW_BLOCKED", *checks]
    for name in ("INTERRUPTED_COMMAND", "TOOL_INTEGRITY_PENDING", "UNASSOCIATED_RECEIPTS",
                 "CLEAN_BOOTSTRAP_RETRY_PENDING", *checks):
        if name in checks and name != "REJECTIONS_TO_REVIEW":  # reading them does not depend on the next command
            return NEXT_ACTION.get(name, "confira report --resume")
    return "confira report --resume"


def journals_dir():
    return Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "sdd-forge/journals"


def in_journals_dir(path):
    return path.parent.resolve().parent == journals_dir().resolve() and path.name == "journal.jsonl"


def valid_demand(value):
    return nonempty(value) and value == value.strip() and len(value) <= 200 and not any(c in value for c in "\r\n\x00")


def identity(record):
    """What the journal is for: its task, or the demand declared at init; None when neither was given."""
    tasks = journal_tasks(record) - {None}
    return ", ".join(sorted(tasks)) or record.get("demand")


def valid_previous(value):
    return isinstance(value, list) and bool(value) and all(
        isinstance(item, dict) and set(item) - {"kinds", "discharged", "owing"} == {"path", "sha256", "reason", "pending", "changed", "greens", "tests", "implemented"}
        and len({"kinds", "discharged", "owing"} & set(item)) in (0, 3) and isinstance(item.get("kinds", {}), dict)
        and all(isinstance(item.get(key, []), list) and all(isinstance(x, str) for x in item.get(key, [])) for key in ("discharged", "owing"))
        and nonempty(item["path"]) and valid_target(item["sha256"]) and isinstance(item["reason"], str)
        and all(isinstance(item[key], list) and all(isinstance(x, str) for x in item[key]) for key in ("pending", "greens", "implemented"))
        and isinstance(item["tests"], dict)
        and all(isinstance(ids, list) and all(isinstance(x, str) for x in ids) for ids in item["tests"].values())
        and (item["changed"] is None or isinstance(item["changed"], list) and all(isinstance(x, str) for x in item["changed"]))
        for item in value)


def previous_status(item):
    """An ended journal never grows: other bytes mean it was edited."""
    try:
        return "íntegro" if digest(Path(item["path"])) == item["sha256"] else "alterado"
    except OSError:
        return "indisponível"


def attempt_entry(path, record, after):
    """What an ended journal leaves to the next one; after is the inventory the next one started from."""
    pending = []
    last = next((e["kind"] for e in reversed(record["events"]) if e["kind"] in ("review", "review-blocked", "review-manual")), None)
    if last == "review-blocked":
        pending.append("última revisão bloqueada, sem nova aprovação")
    if record.get("active_review_target") is not None:
        pending.append("rodada de revisão sem pareceres")
    pending += [f"tentativa sem comprovação: {kind} {', '.join(ids)}".strip() for kind, ids, _ in sorted(record["failed_steps"])]
    diagnostics = rejection_summary(path, record)
    if diagnostics["status"] == "unavailable":
        pending.append("registro de comandos recusados indisponível")
    elif diagnostics["entries"]:
        pending.append(f"{len(diagnostics['entries'])} comando(s) recusado(s) em rejections.jsonl")
    pending += record.get("test_notices", [])
    before, changed, greens = record.get("write_files"), None, []
    if before is not None and after is not None and record.get("target_evidence"):
        changed = [f"{name} ({'removido' if name not in after else 'novo' if name not in before else 'alterado'})"
                   for name in sorted({*before, *after}) if before.get(name) != after.get(name)]
        if not changed and record.get("criterion_evidence"):
            coverage = {}
            check(record, final=False, coverage=coverage)
            new = {c["id"] for c in record["criteria"] if c["kind"] == "new"}  # only these had to fail before their Green
            proven = {e["id"] for e in record["events"] if e["kind"] == "green"} & new | set(record.get("inherited", ()))
            greens = proven & {cid for cid, event in coverage.items() if event["kind"] in ("green", "regression")}
            if before == record["write_baseline"]:  # it changed nothing either: what it inherited still holds
                greens.update(record.get("inherited", ()))
            greens = sorted(greens)
    tests, open_ids, unseen = test_state(record)
    kinds = {c["id"]: c["kind"] for c in record["criteria"]}
    kinds.update(dict.fromkeys(record.get("reclassified", ()), "regression"))
    discharged, owing = red_state(record, {cid for cid, kind in kinds.items() if kind == "new"})
    discharged |= set(record.get("reclassified", ()))
    changed_only = sorted(n for n, reds in unseen.items() if 0 in reds.values())
    if changed_only:  # the next journal may use other criteria, so it cannot wait for their Green
        pending.append(f"teste alterado, ainda sem novo Red: {', '.join(changed_only)}")
    return {"path": str(path), "sha256": digest(path), "reason": record.get("abandoned", "encerramento manual"),
            "pending": pending, "changed": changed, "greens": greens,
            "tests": {name: sorted(ids) for name, ids in sorted(tests.items())}, "implemented": sorted(open_ids),
            "kinds": kinds, "discharged": sorted(discharged), "owing": sorted(owing)}


def red_state(record, new):
    """({new CA proven by Red and Green}, {new CA with code or an accepted Red that no Green covered yet}).

    Starts from what the earlier journals proved: code written here may have grown those too.
    """
    proven, owing, sliced = red_debts(record.get("previous", []))[1] | set(record.get("inherited", ())), set(), set()
    for e in record["events"]:
        named = set(e.get("ids") or ([e["id"]] if "id" in e else []))
        ids = new & named
        if e["kind"] == "green" or e["kind"] == "regression":
            proven |= ids
            owing -= ids
        elif e["kind"] == "red":
            sliced = (sliced - ids) | (ids - owing)
            owing |= ids
        elif e["kind"].startswith("red-reject") and not e.get("unproven") and not e.get("born_green"):
            owing -= ids & sliced
        elif e["kind"] in ("change", "scaffold") and e.get("material", True):
            if not (named or e.get("structural") or e.get("environment")):
                ids = set(proven)  # code of no named criterion: any proven one may have grown
            sliced -= ids
            owing |= ids
    return proven - owing, owing


def red_debts(previous):
    """({CA that was new and still owes its Red}, {CA that was new and owes none}) over the chain, oldest first.

    A person's answer to change the kind pays nothing: it holds for that kind in that journal.
    """
    owed, free = set(), set()
    for item in previous:
        new = {cid for cid, kind in item.get("kinds", {}).items() if kind == "new"}
        paid = set(item.get("discharged", ()))
        owed = (owed | (new - free) | set(item.get("owing", ()))) - paid
        free = (free | paid) - owed
    return owed, free


def require_kinds(args, criteria, previous, dropped=frozenset()):
    """Refuse a restart that would drop the Red a criterion still owes; {ids, authorization} when a person allowed it."""
    owed, free = red_debts(previous)
    owed |= dropped - free
    lost = sorted(c["id"] for c in criteria if c["id"] in owed and c["kind"] == "regression")
    need(not lost, f"CA new sem Red e Green comprovados não recomeça como regression: {', '.join(lost)}. Abra como new e, "
         "para código novo, siga com test-write e Red; se o comportamento já existe e o Red nasce verde, use red-reject e "
         "reclassify com a autorização da pessoa")
    changed = {c["id"]: c["kind"] for c in criteria if c["id"] in owed | free and c["kind"] in ("environment", "manual")}
    other = sorted(changed)
    need(not other or nonempty(args.kind_authorization), "CA que era new deixaria de ter prova por teste: "
         + ", ".join(f"{cid} ({changed[cid]})" for cid in other)
         + '; mantenha o tipo ou, com a decisão da pessoa, use --kind-authorization "resposta citada"')
    need(other or args.kind_authorization is None,
         "--kind-authorization serve só para CA que era new e passa a environment ou manual; retire a opção")
    return {"ids": other, "authorization": args.kind_authorization} if other else None


def valid_lowered(value, profile):
    return (isinstance(value, dict) and set(value) == {"from", "paths", "authorization"} and nonempty(value["authorization"])
            and isinstance(value["paths"], list) and bool(value["paths"]) and all(map(nonempty, value["paths"]))
            and profile in PROFILES and value["from"] in PROFILES[PROFILES.index(profile) + 1:])


def higher_profiles(journals, chosen):
    """(profile, path) above the chosen one, highest first, except the journals that a recorded answer named."""
    released = {path for _, record in journals for path in record.get("lowered", {}).get("paths", [])}
    return sorted(((record["profile"], str(path)) for path, record in journals if str(path) not in released
                   and record.get("profile") in PROFILES[PROFILES.index(chosen) + 1:]), key=lambda item: -PROFILES.index(item[0]))


def lower_than(chosen, higher):
    return f"perfil {chosen} é menor que o " + ", ".join(f"{profile} de {path}" for profile, path in higher) + ", do mesmo trabalho; "


def same_work(found, named, seeds=()):
    """Paths of one work: its task or description, the seeds, and all that --replaces linked to them.

    The description is only a label: a chain keeps its work whatever each journal called it. Another task's journal never joins.
    """
    paths = {str(path) for path in seeds} | {str(path) for path, state in found if named and identity(state[0]) == named}
    size = -1
    while paths and len(paths) != size:
        size = len(paths)
        for path, state in found:
            earlier = {item["path"] for item in state[0].get("previous", [])}
            if str(path) in paths:
                paths |= earlier
            elif earlier & paths and journal_tasks(state[0]) <= {None, named}:
                paths.add(str(path))
    return paths


# Of an ended attempt itself: they say nothing that new work would have to pay.
MINOR_PENDING = r"rodada de revisão sem|tentativa sem comprovação|registro de comandos|\d+ comando"


def obligations(path, record, known, chosen=None):
    """What an ended journal and those it took over still owe, for a person to say whether new work continues it.

    known: {path: record} of the project; a taken over journal that is missing there keeps all it left pending.
    """
    entry = attempt_entry(path, record, None)
    chain = [*record.get("previous", []), entry]
    owed = red_debts(chain)[0]
    kinds = [pair for item in chain for pair in item.get("kinds", {}).items()]
    untested = {cid for cid, _ in kinds} - {cid for cid, kind in kinds if kind in ("new", "regression")}
    code = sorted(set(entry["implemented"]) - untested - owed)
    pending = []
    for item in chain:
        own = record if item is entry else known.get(item["path"], {"events": []})
        if [e["kind"] for e in own["events"] if e["kind"] in ("review", "review-blocked", "review-manual")][-1:] == ["review"]:
            seen = {earlier["path"] for earlier in own.get("previous", [])}  # what its reviewers were told about
            pending = [(source, text) for source, text in pending if source not in seen]
        pending += [(item["path"], text) for text in item["pending"] if not re.match(MINOR_PENDING, text)]
    result = [f"CA new sem Red e Green comprovados: {', '.join(sorted(owed))}"] if owed else []
    result += [f"código sem Green: {', '.join(code)}"] if code else []
    result += dict.fromkeys(text for _, text in pending)
    if chosen and record.get("profile") in PROFILES[PROFILES.index(chosen) + 1:]:
        result.append(f"perfil {record['profile']}, maior que o {chosen} pedido")
    return result


def unfinished(found, work=frozenset(), task=None, chosen=None):
    """[(path, record, obligations)] of ended journals that no journal took over and that may be of this work.

    Text and files are shown, never compared: only two different canonical tasks are surely two works.
    """
    taken = {item["path"] for _, state in found for item in state[0].get("previous", [])}
    known, result = {str(path): state[0] for path, state in found}, []
    for path, state in found:
        record = state[0]
        if record.get("manual_close") and str(path) not in taken | work and (task is None or journal_tasks(record) <= {None, task}):
            owed = obligations(path, record, known, chosen)
            if owed:
                result.append((path, record, owed))
    return result


def show_unfinished(items):
    lines = []
    for path, record, owed in items:
        before, files = record.get("write_baseline") or {}, record.get("write_files") or {}
        changed = sorted(name for name in {*before, *files} if before.get(name) != files.get(name))
        lines.append(f"- {path}: {json.dumps(identity(record) or record.get('no_task') or 'não identificado no init', ensure_ascii=False)}; "
                     f"perfil {record.get('profile') or 'não declarado'}; critérios {', '.join(c['id'] for c in record['criteria'])}; "
                     f"arquivos registrados: {', '.join(changed) or 'nenhum'}; pendente: {'; '.join(owed)}")
    return "\n".join(lines)


def earlier_attempts(root, args, criteria, snapshot):
    """(ended journals of this work not yet approved, oldest first; its higher_profiles; new CA an approved one left out;
    unfinished ones that the person said are other work)."""
    found, problems = project_journals(root)
    named = identity({"criteria": criteria, "demand": args.demand})
    need(named is None or in_journals_dir(args.journal.absolute()), f"journal de tarefa ou demanda fica em {journals_dir()}/<pasta>/journal.jsonl; "
         "em outro lugar o próximo init não o encontraria (a base XDG_STATE_HOME tem de ser a mesma em todas as sessões)")
    for text, owner in problems:
        need(owner is None or identity(owner) != named, "journal deste mesmo trabalho em uso ou ilegível; confira com o usuário: " + text)
        print("AVISO: " + text)
    replaced = None
    if args.replaces is not None:
        given = args.replaces.resolve()
        header = json.loads(given.read_text(encoding="utf-8").splitlines()[0]) if given.is_file() else {}
        need(header.get("root") == str(root), "--replaces exige um journal deste projeto")
        replaced = next((path for path, _ in found if path.samefile(given)), given)
        if replaced == given and given not in dict(found):
            found.append((given, replay(given)))
        need(dict(found)[replaced][0].get("manual_close"), "--replaces exige journal encerrado sem aprovação; registre abandon nele antes")
    work = same_work(found, named, [replaced] if replaced else [])
    same = [(path, state) for path, state in found if str(path) in work or named is None and identity(state[0]) is None]
    still_open = ", ".join(str(path) for path, state in same if not state[3])
    need(not still_open or named is None, f"já há journal aberto para {named}: {still_open}; continue nele ou registre abandon")
    need(not still_open, f"já há journal aberto sem tarefa nem demanda: {still_open}; continue nele, ou identifique este trabalho com --demand")
    settled = {item["path"] for _, state in found if state[3] and not state[0].get("manual_close")
               for item in state[0].get("previous", [])}
    need(str(replaced) not in settled, "o journal de --replaces já foi considerado por um journal aprovado; retire a opção")
    ended = sorted(((path, state[0]) for path, state in same if state[0].get("manual_close") and str(path) not in settled
                    and (named or replaced is None or str(path) in work)),
                   key=lambda item: item[1]["opened_at"])
    need(named or replaced or not ended, "há journal encerrado sem aprovação e sem identificação neste projeto: "
         + ", ".join(str(path) for path, _ in ended) + "; se este trabalho o continua, use --replaces CAMINHO; se não, --demand \"descrição curta\"")
    task = named if journal_tasks({"criteria": criteria}) - {None} else None
    doubtful = unfinished(found, work, task, args.profile)
    need(not doubtful or nonempty(args.independent), "há trabalho abandonado com pendências neste projeto, e só a pessoa pode dizer se este o continua:\n"
         + show_unfinished(doubtful) + "\nSe continua, use --replaces CAMINHO. Se não, pergunte à pessoa e use --independent \"resposta citada\"")
    for path, state in found:
        if not state[3] and str(path) not in work:
            print(f"AVISO: outro journal aberto neste projeto: {path} ({json.dumps(identity(state[0]) or 'não identificado', ensure_ascii=False)}); "
                  "se é este mesmo trabalho, abandone o novo e continue nele")
    need(doubtful or args.independent is None, "--independent serve só quando há trabalho abandonado de relação duvidosa; retire a opção")
    chain = {}
    for index, (path, record) in enumerate(ended):
        after = ended[index + 1][1]["write_baseline"] if index + 1 < len(ended) else snapshot
        chain.update((item["path"], item) for item in record.get("previous", []))
        chain.setdefault(str(path), attempt_entry(path, record, after))  # what a later journal recorded prevails
    for path, state in found:  # an earlier verifier recorded no kinds
        if "kinds" not in chain.get(str(path), {"kinds": None}):
            entry = attempt_entry(path, state[0], None)
            chain[str(path)].update({key: entry[key] for key in ("kinds", "discharged", "owing")})
    opened = {str(path): state[0]["opened_at"] for path, state in found}
    chain = {path: chain[path] for path in sorted(chain, key=lambda path: opened.get(path, ""))}  # a later debt outlives an older proof
    dropped, mine = set(), {str(path) for path, _ in same}  # owed by a journal that an approved one left out
    for path, state in sorted(found, key=lambda item: item[1][0]["opened_at"]):
        record = state[0]
        if state[3] and not record.get("manual_close") and mine & {str(path), *(item["path"] for item in record.get("previous", []))}:
            dropped |= red_debts(record.get("previous", []))[0]
            dropped -= {c["id"] for c in record["criteria"]} - set(record.get("changed_kind", {}).get("ids", ()))
    records = {str(path): state[0] for path, state in same} if named else {str(path): record for path, record in ended}
    linked = records.keys() | {item["path"] for record in records.values() for item in record.get("previous", [])}
    return list(chain.values()), higher_profiles([(path, state[0]) for path, state in found if str(path) in linked], args.profile), dropped, [str(path) for path, _, _ in doubtful]


def notices(record):
    """What an approval must not hide: shown to both reviewers and acknowledged at handoff."""
    result = []
    for item in record.get("previous", []):
        name = f"journal anterior {item['path']} (encerrado: {json.dumps(item['reason'], ensure_ascii=False)})"
        result += [name + ": " + text for text in item["pending"]]
        if item["changed"] is None:
            result.append(name + ": arquivos entre os dois journals não conferidos")
        elif item["changed"]:
            result.append(name + ": arquivos mudados depois do último registro dele: " + ", ".join(item["changed"]))
    return result + kind_notices(record) + record.get("test_notices", [])


def kind_notices(record):
    """New CA of earlier journals that this one left out or no longer opens as new."""
    owed, free = red_debts(record.get("previous", []))
    kinds = {c["id"]: c["kind"] for c in record["criteria"]}
    result = [f"CA new de journal anterior, sem Red e Green comprovados, não retomado neste: {cid}" for cid in sorted(owed - kinds.keys())]
    result += [f"CA deixou de ser new ({kinds[cid]}): {cid}; Red já comprovado ou dispensado em journal anterior"
               for cid in sorted(free & kinds.keys()) if kinds[cid] != "new"]
    return result


def notice_snapshot(record):
    # shortcut: the hash covers the wording, so rewording a notice breaks closed journals that acknowledged it; hash the data then
    items = notices(record)
    return {"sha256": hashlib.sha256(json.dumps(items, ensure_ascii=False).encode("utf-8")).hexdigest(), "count": len(items)}


def show_notices(record):
    items = notices(record)
    if items:
        print("AVISOS — inclua nos pedidos dos dois revisores e reconheça no handoff com --ack-notices "
              + notice_snapshot(record)["sha256"] + ":")
        for item in items:
            print("- " + item)
    for item in record.get("previous", []):
        if previous_status(item) != "íntegro":
            print(f"AVISO: journal anterior {previous_status(item)}: {item['path']}")


def notice_summary(record):
    return {**notice_snapshot(record), "items": notices(record), "inherited_green": record.get("inherited", []),
            "previous": [{"path": item["path"], "status": previous_status(item)} for item in record.get("previous", [])]}


def project_journals(root, skip=None):
    """(journals of this project as (path, state), problems as (text, header or None)); never writes and never chooses."""
    found, problems, base = [], [], journals_dir()
    try:
        folders = sorted(os.listdir(base))
    except FileNotFoundError:
        return found, problems
    except OSError as exc:
        return found, [(f"{base}: ilegível ({exc})", None)]
    for path in (base / folder / "journal.jsonl" for folder in folders):
        owner = None
        try:
            if path.name not in os.listdir(path.parent):  # unlike exists(), reports a folder without permission
                continue
            need(path.is_file() and not path.is_symlink(), "não é arquivo regular")
            if skip and path.samefile(skip):  # the caller holds its lock
                continue
            with path.open("rb") as stream:
                header = json.loads(stream.readline())
                need(isinstance(header, dict) and isinstance(header.get("root"), str), "init ausente ou ilegível")
                if header["root"] != str(root):
                    continue
                identity(header)  # raises when the criteria are unreadable
                owner = header
                fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)  # writers hold it exclusively
                found.append((path, replay(path)))
        except NotADirectoryError:
            continue
        except BlockingIOError:
            problems.append((f"{path}: em uso por outro comando; aguarde o término", owner))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, RuntimeError) as exc:
            problems.append((f"{path}: ilegível ({exc}); pode ser de outro projeto; se não servir mais, mova a pasta", owner))
    return found, problems


def choice_file(root):
    return journals_dir().parent / "current" / (hashlib.sha256(str(root).encode("utf-8", "surrogateescape")).hexdigest() + ".json")


def chosen(root):
    """Journal that init or active --use selected for this project, or None; never proof that the choice is right."""
    try:
        data = json.loads(choice_file(root).read_text(encoding="utf-8"))
        return Path(data["journal"]) if data["root"] == str(root) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def choose(root, path):
    file = choice_file(root)
    file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = file.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps({"root": str(root), "journal": str(path)}), encoding="utf-8")
    os.replace(temporary, file)


def show_work(record, current):
    """What was already decided, so that a new session does not ask again."""
    quoted = lambda text: json.dumps(text, ensure_ascii=False)
    print("TRABALHO: " + (journal_tasks(record) - {None} and identity(record)
                          or quoted(record.get("demand") or record.get("no_task") or "não identificado no init")))
    print(f"PERFIL: {record.get('profile') or 'não declarado'}; integrações: {record.get('integrations', {}).get('mode') or 'não declaradas'}")
    print("PLANO REGISTRADO NO INIT: " + quoted(record["events"][0]["ref"]))
    for item in decided(record):
        print(f"DECISÃO REGISTRADA sobre {item['waiver']}: {quoted(item['answer'])}"
              + (" (vale para o alvo atual)" if item["target"] == current else " (alvo antigo; peça de novo se ainda for necessária)"))


def concerns(owner, task):
    """Whether an unusable journal may be this task's; owner is its header, or None when unreadable."""
    return owner is None or bool(journal_tasks(owner) & {None, task})


def project_open(root):
    return [path for path, state in project_journals(root)[0] if not state[3]]


OTHER_WORK = ("Se nenhum é: para código, init com o ID da tarefa ou --demand; se a mudança for só documentos (docs/ ou .md da raiz), sem tarefa, "
              "siga sem journal. Os abertos ficam como estão; só pergunte à pessoa se houver dúvida real.")


def show_active(args):
    need(args.task is None or re.fullmatch(r"F[0-9]+-T[0-9]+", args.task),
         "ID inválido em --task; use o da tarefa, como F001-T001")
    root = git_root(args.root)
    found, problems = project_journals(root)
    left = unfinished(found, task=args.task)
    problems = [text for text, owner in problems if not args.task or concerns(owner, args.task)]
    found = [item for item in found if not item[1][3]]
    others = []
    if args.use is not None:
        found = [item for item in found if item[0] == args.use.absolute()]
        need(found, "--use exige um journal aberto, livre e legível deste projeto; rode active --root . para listar")
        problems = []
        choose(root, found[0][0])
    elif args.task:
        others = [item for item in found if args.task not in journal_tasks(item[1][0])]
        found = [item for item in found if item not in others]
    unlinked = [path for path, state in others if None in journal_tasks(state[0])]
    if not found:  # may or may not be this task: the user knows
        problems += [f"{path}: aberto, sem tarefa nos critérios" for path in unlinked]
    if len(found) > 1 and not problems and all(identity(state[0]) or "no_task" in state[0] for _, state in found):
        print("CONFIRA O TRABALHO: há mais de um journal aberto, cada um de um trabalho identificado:")
        for path, state in found:
            print(f"- {path}: {json.dumps(identity(state[0]) or state[0]['no_task'], ensure_ascii=False)}")
        print("Se um deles é, sem dúvida, o seu: active --root . --use CAMINHO. " + OTHER_WORK)
        return 2
    if problems or len(found) > 1:
        print("RETOMADA RECUSADA: mais de um journal aberto, ou algum em uso, ilegível ou sem tarefa; confira com o usuário qual vale.")
        for path, state in found:
            print(f"- {path}: {', '.join(c['id'] for c in state[0]['criteria'])}"
                  + (f" ({json.dumps(state[0]['demand'], ensure_ascii=False)})" if "demand" in state[0] else ""))
        for problem in problems:
            print("- " + problem)
        if len(found) > 1 and not problems:
            print("Se um deles é, sem dúvida, o seu trabalho: active --root . --use CAMINHO. Se nenhum é: init com o ID da tarefa ou --demand.")
        return 2
    if not found:
        print(f"NENHUM JOURNAL ATIVO {'para a tarefa ' + args.task if args.task else 'deste projeto'} em "
              f"{journals_dir()}/<pasta>/journal.jsonl; antes de escrever código, abra um com init.")
        if left:
            print("TRABALHO ABANDONADO COM PENDÊNCIAS: se vai continuar algum, abra o init com --replaces CAMINHO; se nenhum, o init pede a "
                  "resposta da pessoa em --independent:\n" + show_unfinished(left))
        for path, state in others:
            print(f"AVISO: há outro aberto neste projeto; confira o ID: {path} ({', '.join(c['id'] for c in state[0]['criteria'])})")
        return 1
    for path in unlinked:
        print(f"AVISO: outro journal aberto, sem tarefa nos critérios: {path}")
    path, state = found[0]
    if not args.task and args.use is None and (identity(state[0]) or "no_task" in state[0]):
        print(f"CONFIRA O TRABALHO: há um journal aberto: {path}")
        show_work(state[0], target_fingerprint(root, state[0]))
        print(f"Se é o que vai continuar: active --root . --use {shlex.quote(str(path))}. " + OTHER_WORK)
        return 3
    summary = resume_state(state, root, rejection_summary(path, state[0]))
    print(f"JOURNAL ATIVO: {path}")
    show_work(state[0], target_fingerprint(root, state[0]))
    if len(project_open(root)) > 1 and chosen(root) != path:
        print(f"AVISO: há mais de um journal aberto; antes de editar, rode active --root . --use {shlex.quote(str(path))}")
    print("CRITÉRIOS: " + ", ".join(c["id"] for c in state[0]["criteria"]))
    show_notices(state[0])
    print("PENDÊNCIAS: " + (", ".join(summary["pending_checks"]) or "nenhuma"))
    print("PRÓXIMA AÇÃO: " + next_action(state, root, summary))
    return 0


def patch_files(text):
    """[(path, destination, added text or None, [(old, new)])] of an agent "*** Begin Patch" document."""
    lines = text.replace("\r\n", "\n").strip("\n").split("\n")  # splitlines() would also cut at form feeds
    need(len(lines) > 2 and lines[0].strip() == "*** Begin Patch" and lines[-1].strip() == "*** End Patch",
         "patch em formato desconhecido")
    files, hunks = [], None
    for line in lines[1:-1]:
        header = re.match(r"\*\*\* (Add|Update|Delete) File: (.+)", line)
        if header:
            hunks = []
            files.append([header[2].strip(), header[2].strip(), header[1], hunks])
        elif line.startswith("*** Move to: ") and files:
            files[-1][1] = line[13:].strip()
        elif line.startswith("@@") and files:
            hunks.append(([], []))
        elif line != "*** End of File":
            need(files and line[:1] in ("", " ", "+", "-"), "patch em formato desconhecido")
            if not hunks:
                hunks.append(([], []))
            for sign, side in zip("-+", hunks[-1]):
                if line[:1] in ("", " ", sign):
                    side.append(line[1:])
    need(files, "patch sem arquivos")
    return [(path, target, "\n".join(hunks[0][1]) if kind == "Add" and hunks else "" if kind != "Update" else None,
             [("\n".join(old), "\n".join(new)) for old, new in hunks] if kind == "Update" else [])
            for path, target, kind, hunks in files]


def guard_changes(operation):
    """[(path read, path written, whole new text or None, [(old, new)], replace all)] of one operation."""
    need(isinstance(operation, dict), "operação inválida")
    kinds = {"write": ("path", "content"), "edit": ("path", "old", "new"), "patch": ("patch",)}
    fields = kinds.get(operation.get("op"))
    need(fields and all(isinstance(operation.get(f), str) for f in fields), "operação desconhecida ou incompleta")
    if operation["op"] == "patch":
        return [(*item, False) for item in patch_files(operation["patch"])]
    path = operation["path"]
    if operation["op"] == "write":
        return [(path, path, operation["content"], [], False)]
    return [(path, path, None, [(operation["old"], operation["new"])], operation.get("all") is True)]


def completions(text):
    """{(task, "status" or criterion)} marked as done; loose on purpose, so odd spellings count too."""
    task, result = None, set()
    for line in text.splitlines():
        heading = re.match(r"\s{0,3}#{1,6}\s+(F[0-9]+-T[0-9]+)\b", line)
        task = heading[1] if heading else task
        if re.match(r"(?i)\W*status\W+conclu(i\u0301|í|i)d", line):
            result.add((task, "status"))
        done = re.match(r"\s*(?:[-*+]|[0-9]+[.)])\s+\[[xX]\]\s.*?((F[0-9]+-T[0-9]+)-)?(CA-?[0-9]+)", line)
        if done:
            result.add((done[2] or task, done[3]))
    return result


def guard_code(root):
    """Why code cannot be written now, or None."""
    if not (root / ".git").exists():
        return "o projeto ainda não é um repositório Git, e sem ele não há journal"
    found, problems = project_journals(root)
    found = {path: state[0] for path, state in found if not state[3]}
    record = found.get(chosen(root))
    if record is None:  # other journals of the project only matter while none was chosen
        if problems:
            return "; ".join(text for text, _ in problems)
        if len(found) > 1:
            return "mais de um journal aberto; escolha o do seu trabalho com active --root . --use CAMINHO"
        if not found:
            return "código exige journal aberto: carregue a skill sdd-implement e abra o journal da tarefa com init"
        record, = found.values()
    integrations = record.get("integrations", {})
    if integrations.get("mode") == "complete" and integrations["ponytail"] != "declared":
        return "falta o Ponytail: carregue a skill ponytail e registre o evento ponytail no journal"
    return None


def guard_record(root, before, after):
    """Why this task record cannot be marked as done now, or None."""
    fresh = {task for task, _ in completions(after) - completions(before)}
    if not fresh:
        return None
    if None in fresh:
        return "conclusão ou CA marcado sem o ID da tarefa no título (# F001-T001 — ...)"
    found, problems = project_journals(root)
    for task in sorted(fresh):
        states = [state for _, state in found if task in journal_tasks(state[0]) and "abandoned" not in state[0]]
        unclear = any(concerns(owner, task) for _, owner in problems)
        if unclear or not states or not all(state[3] for state in states):
            return (f"{task} só pode ser concluída ou ter CA marcado depois do close do journal dela "
                    "(ATENDIDO ou manual); siga a próxima ação de active --root .")
    return None


def below(path, folder):
    """Path relative to folder or None, by identity: letter case or a mount alias must not make a file look outside."""
    for parent in (path, *path.parents):
        if parent.exists() and parent.samefile(folder):
            return path.relative_to(parent)
    return None


def edited(old, text, edits, every):
    """Text of a file after one operation."""
    if text is not None:
        return text
    for was, now in edits:
        need(not was or old.count(was) == 1 or (every and was in old),
             "trecho ausente ou repetido; releia o arquivo e envie mais contexto")
        old = old.replace(was, now) if was else old + "\n" + now
    return old


def guard(request):
    """Reason to refuse the operations of an agent editing tool, or None. Friction, not a security boundary."""
    need(isinstance(request, dict) and all(isinstance(request.get(k), str) and request[k] for k in ("root", "cwd"))
         and all(isinstance(request.get(k), list) and request[k] for k in ("config", "operations")), "pedido desconhecido")
    base = Path(request["root"]).resolve()
    need(base.is_dir(), "raiz do projeto inexistente")

    def worktree(folder):
        while not folder.is_dir():
            folder = folder.parent
        try:
            return git_root(folder)
        except ValueError:
            return base

    project = worktree(base)
    records = ("task.md", "tasks.md")
    for operation in request["operations"]:
        for source, name, text, edits, every in guard_changes(operation):
            before, after = (Path(request["cwd"], n).resolve() for n in (source, name))
            for path in {before, after}:
                if below(path, project) is None:
                    continue
                root = worktree(path.parent)
                places = [below(path, root)]
                if root.samefile(project):  # a nested worktree has its own journal and no agent files exception
                    places.append(below(path, base))
                own = len(places) == 2 and places[1] is not None and places[1].parts[0] in request["config"]
                if own and path.name.lower().startswith("sdd-guard."):
                    return "este arquivo é o próprio guard; quem o remove é a pessoa, com install.sh --remove-guard"
                record = path.name.lower() in records
                if not (own or record or path.name in ("AGENTS.md", "CLAUDE.md")
                        or any(p is not None and (p.parts[0] == "docs" or (len(p.parts) == 1 and p.suffix == ".md"))
                               for p in places)):
                    reason = guard_code(root)
                    if reason:
                        return f"{places[0].as_posix()}: {reason}"
                    continue
                current = {p: p.read_text(encoding="utf-8", errors="replace") if p.is_file() else "" for p in (before, after)}
                if path != after:  # moved away
                    if own and "sdd-guard" in current[path]:
                        return "mover este arquivo desligaria o guard"
                elif record:
                    old = current[before] if before.name.lower() in records else current[after]
                    reason = guard_record(root, old, edited(current[before], text, edits, every))
                    if reason:
                        return reason
                elif own and "sdd-guard" in current[after] and "sdd-guard" not in edited(current[before], text, edits, every):
                    return "a edição desligaria o guard; quem o remove é a pessoa, com install.sh --remove-guard"
    return None


def report(state, root, historical=False, resume=False, diagnostics=None):
    """Read-only snapshot of replayed evidence; neither an approval nor a test runner."""
    record, pending, active, closed, count, refs, reviewed, verified = state
    if resume:
        summary = resume_state(state, root, diagnostics)
        print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
        return 1 if summary["errors"] or record.get("manual_close") else 0
    coverage = {}
    tools = tool_summary(record, historical=historical)
    errors = journal_errors(state, root, historical=historical, coverage=coverage, diagnostics=diagnostics, tools=tools)
    status = g4_status(record, errors, closed, historical)
    events = record["events"]
    criteria = []
    for criterion in record["criteria"]:
        cid = criterion["id"]
        evidence = coverage.get(cid, {})
        moved = next((e for e in events if e["kind"] == "reclassify" and e.get("id") == cid), None)
        item = {"id": cid, "kind": "regression" if moved else criterion["kind"],
                "evidence": evidence.get("kind"), "receipts": evidence.get("receipts", []),
                "green_events": sum(e["kind"] == "green" and e.get("id") == cid for e in events)}
        extra = [{key: e[key] for key in ("by", "how", "target") if key in e}
                 for e in events if e["kind"] == "manual" and e["id"] == cid and criterion["kind"] != "manual"]
        if extra:
            item["complementary"] = extra
        if moved:
            item["reclassified_from"] = {"kind": criterion["kind"]}  # authorization/ref stay in the private journal
        criteria.append(item)
    review = next((e for e in reversed(events) if e["kind"] in ("review", "review-blocked", "review-manual")), {})
    result = {"schema": 3, "scope": "historical" if historical else "current",
              "g4": status, "closed": closed, "last_decision": record["last_decision"],
              "task": record.get("delivery", {}).get("task"),
              "criteria": criteria, "errors": errors,
              "commands": {"started": count, "completed": len(record["command_exits"]),
                           "interrupted": active is not None, "unassociated": len(pending),
                           "nonzero_exits": sum(code != 0 for code in record["command_exits"]),
                            "nonzero_breakdown": nonzero_breakdown(record),
                            "receipts": list(record["command_receipts"].values()),
                            "limit": "Exit bruto do comando, não exit do verificador. Red associado histórico pode ter sido rejeitado depois; não é prova semântica ou contagem de testes. Descartes com exit 0 não entram no total não zero."},
              "writes": {"mode": "observed-content" if "write_files" in record else "declared",
                         "observed_events": record.get("observed_write_events", 0),
                         **({"structural_files": record["structural_files"]} if "structural_files" in record else {}),
                         **({"ignored_files": record["ignored_files"]} if "ignored_files" in record else {})},
              "review": {"last_kind": review.get("kind"),
                         # An archived byte sequence cannot prove completeness or provenance.
                         "report_files_present": bool(review.get("report_files")),
                         "full_reports": None if review.get("report_files") else False,
                         "reviewed_target": reviewed, "verified_target": verified},
              "delivery_target": record.get("delivery_target"),
              "reference_access": reference_summary(record, refs),
              "preparation": preparation_summary(record), "integrations": record.get("integrations"),
              "profile": record.get("profile"), "regularized": record.get("regularized"),
              "waivers": waivers(record), "waiver_decisions": decided(record),
              "notices": notice_summary(record),
              "rejections": diagnostics, "attempts": attempt_summary(record),
              "tool_integrity": tools,
              "verification": [
                  {"kind": e["kind"], "receipts": e.get("receipts", []),
                   "exit": e.get("exit"), "target": e.get("target")}
                  for e in events if e["kind"] in ("bootstrap", "verify")
              ],
              "limit": "Consistência de evidências registradas; não prova semântica, independência ou autorização Git."}
    if record.get("review_verdicts"):
        result["review"]["mode"] = "reviewer-verdicts"
        result["review"]["rounds"] = record["review_rounds"]
        result["review"]["interruptions"] = record["review_interruptions"]
        result["review"]["open_target"] = record["open_review_target"]
    if record.get("review_chain"):
        result["review"]["causal_chain"] = "observed-delta-and-target"
        for item in criteria:
            item["target"] = coverage.get(item["id"], {}).get("target")
    if record.get("target_evidence"):
        result["target_evidence"] = {
            "scope": "git-tracked-and-nonignored-except-untracked-nonexecutable-DS_Store",
            "first_review": "init-plus-declared-deltas",
            "clean_copy_receipts": record["copy_receipts"],
            "limit": "Manifesto de caminhos selecionados e bit executável; não prova completude do escopo, isolamento Docker, ausência de dependências externas ou mudanças transitórias."
        }
    if record.get("copy_sequence_evidence"):
        result["target_evidence"]["known_retry_steps"] = len(record["copy_retry_prefix"])
        result["target_evidence"]["current_copy_steps"] = len(record["copy_sequence"])
        result["target_evidence"]["retry_pending"] = len(record["copy_sequence"]) < len(record["copy_retry_prefix"])
    if record.get("criterion_evidence"):
        result["criterion_evidence"] = "single-ca-red-and-environment-check"
    if record.get("red_evidence"):
        result["tdd"] = {
            "mode": "predeclared-log-marker",
            "bootstrap_criteria": sorted(record["red_bootstrap_ids"]),
            "recorded_reds": [{"id": e["id"], "failure_kind": e["failure_kind"],
                               "receipts": e["receipts"], "target": e["target"]}
                              for e in events if e["kind"] == "red"],
            "red_reject_events": sum(e["kind"] in ("red-reject", "red-reject-receipt") for e in events),
            "limit": "Histórico de marcadores encontrados, não prova semântica nem lista de Reds vigentes."
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors or record.get("manual_close") else 0


# Typed declarations are only an input adapter. The existing replay engine
# remains responsible for transitions, receipts and fingerprints.
MARK_EVENTS = ("read", "ponytail", "scaffold", "tdd", "test-write", "change", "ignored", "red-reject",
               "manual", "reclassify", "waiver-decision", "review-start", "handoff")


def typed_init(args):
    if args.criterion is None and args.ref is None:
        return json.load(sys.stdin)
    need(args.criterion and nonempty(args.ref), "informe --criterion ID:tipo e --ref juntos")
    criteria = []
    for item in args.criterion:
        cid, separator, kind = item.partition(":")
        need(separator and nonempty(cid) and kind in ("new", "regression", "manual", "environment"),
             "critério inválido; use ID:new, ID:regression, ID:manual ou ID:environment")
        criteria.append({"id": cid, "kind": kind})
    return {"criteria": criteria, "ref": args.ref}


def typed_event(args):
    kind = args.action
    event = {"kind": kind, "ref": args.ref}
    if kind == "read":
        event["name"] = args.name
    if kind == "waiver-decision":
        event.update(waiver=args.waiver, answer=args.answer)
    if kind == "change" and args.structural:
        need(args.ca is None and args.material in (None, "yes") and args.environment in (None, "no"),
             "--structural é material, sem --ca e sem ambiente")
        event.update(environment=False, material=True, structural=True)
    elif kind in ("scaffold", "change"):
        need(kind == "scaffold" or (args.environment and args.material), "change exige --material e --environment, ou --structural")
        event["environment"] = args.environment == "yes"
    if kind == "change" and not args.structural:
        event["material"] = args.material == "yes"
    if kind in ("test-write", "change", "red-reject", "manual", "reclassify"):
        ids = args.ca.split(",") if args.ca is not None else []
        need(all(nonempty(cid) for cid in ids) and len(set(ids)) == len(ids),
             "IDs de CA vazios ou duplicados")
        if kind in ("manual", "reclassify"):
            need(len(ids) == 1, f"{kind} exige um único CA")
            event["id"] = ids[0]
            if kind == "manual":
                event.update({key: value for key, value in (("by", args.by), ("how", args.how)) if value is not None})
            if kind == "reclassify":
                event["authorization"] = args.authorization
        else:
            event["ids"] = ids
            if kind == "red-reject" and args.receipt is not None:
                event.update(kind="red-reject-receipt", receipt=args.receipt)
    return event


def journal_main():
    parser = argparse.ArgumentParser(description="Registro incremental de execução SDD (Python 3.10+)")
    sub = parser.add_subparsers(dest="action", required=True)
    # Split only the command separator; argparse must see options before argv.
    cli = sys.argv[1:]
    command = None
    if cli and cli[0] in COMMAND_EVENTS and "--" in cli:
        index = cli.index("--")
        command, cli = cli[index + 1:], cli[:index]
    for action in ("init", "event", "run", "discard", "check", "reopen", "close", "close-manual", "abandon", "regularize", "tool-update", "review-pass", "review-result", "review-interrupted", "record-delivery", "report", *MARK_EVENTS, *sorted(COMMAND_EVENTS)):
        descriptions = {
            "report": "Resumo JSON somente leitura de evidências e pendências; não aprova G4.",
            "review-pass": "Modo legado: registre dois pareceres reais sem bloqueio.",
            "review-result": "Registre ambos os pareceres originais; derive PASS/BLOCKED dos vereditos.",
            "review-interrupted": "Preserve retornos disponíveis de uma rodada interrompida; nunca aprova revisão.",
            "verify": "Verificação final do alvo revisado. Sem --ca; registre CA manual antes. Use --ref e -- comando.",
            "bootstrap": "Passo do bootstrap limpo após revisão. Sem --ca; use --ref e -- comando.",
            "environment-check": "Prova executável de CA de ambiente antes da revisão; sem Red artificial.",
        }
        p = sub.add_parser(action, description=descriptions.get(action))
        p.add_argument("journal", type=Path)
        if action == "init":
            p.add_argument("--observe-writes", action="store_true",
                           help="Registre baseline de conteúdo; exige --path em test-write/change.")
            p.add_argument("--review-verdicts", action="store_true",
                           help="Exija review-result com vereditos originais dos dois eixos.")
            p.add_argument("--red-evidence", action="store_true",
                           help="Exija classificação e marcador de falha antes de executar Red.")
            p.add_argument("--bootstrap-ca", action="append", default=[],
                           help="CA novo cujo comportamento é bootstrap; repita por ID, conforme plano.")
            p.add_argument("--target-evidence", action="store_true",
                           help="Cadeia desde init, metadado Finder não rastreado excluído, bootstrap com cópia vinculada.")
            p.add_argument("--reference-evidence", action="store_true",
                           help="read recupera, exibe e arquiva a referência instalada, não apenas declara.")
            p.add_argument("--criterion-evidence", action="store_true",
                           help="Red com um CA por comando e CA de ambiente com evidência executável.")
            p.add_argument("--attempt-evidence", action="store_true",
                           help="Vincule retentativas e confira diagnóstico privado antes do handoff.")
            p.add_argument("--tool-evidence", action="store_true",
                           help="Fixe bytes do verificador e da skill de implementação fora do inventário Git.")
            p.add_argument("--integrations", choices=("complete", "core-only"),
                           help="Modo do projeto; complete exige ponytail antes de teste, scaffold ou implementação.")
            p.add_argument("--profile", choices=PROFILES,
                           help="Perfil classificado no G0; no strict, dispensa exige waiver-decision.")
            p.add_argument("--authorization", help="Resposta citada da pessoa que permite perfil menor que o já usado neste trabalho.")
            p.add_argument("--kind-authorization", help="Resposta citada da pessoa que permite CA que era new virar environment ou manual no recomeço.")
            p.add_argument("--no-task", help="Motivo real para trabalho sem tarefa canônica em projeto que tem tarefas documentadas.")
            p.add_argument("--demand", help="Descrição curta do trabalho sem ID de tarefa; identifica o journal na retomada.")
            p.add_argument("--replaces", type=Path, help="Journal encerrado sem aprovação que este continua; automático com o mesmo ID de tarefa.")
            p.add_argument("--guard-authorization", help="Resposta citada da pessoa que permite Strict sem o guard de edição ativo.")
            p.add_argument("--independent", help="Resposta citada da pessoa que diz que os trabalhos abandonados listados pelo init não são este.")
            p.add_argument("--criterion", action="append", help="ID:new, ID:regression, ID:manual ou ID:environment; repita por CA")
            p.add_argument("--ref", help="referência ao plano apresentado; obrigatório com --criterion")
        if action in MARK_EVENTS:
            p.add_argument("--ref", required=True, help="referência real à ação ou prova; não executa a ação")
            if action == "read":
                p.add_argument("--name", choices=sorted(REFERENCES), required=True)
            if action in ("scaffold", "change"):
                p.add_argument("--environment", choices=("yes", "no"), required=action == "scaffold")
            if action in WRITE_EVENTS or action == "scaffold":
                p.add_argument("--path", action="append", help="arquivo alterado relativo à raiz; repita por arquivo")
            if action == "waiver-decision":
                p.add_argument("--waiver", choices=WAIVERS, required=True)
                p.add_argument("--answer", required=True, help="resposta humana citada; o verificador não confirma a autoria")
            if action == "ignored":
                p.add_argument("--path", action="append", required=True,
                               help="arquivo inalterado que o Git passou a ignorar; repita por arquivo")
            if action == "change":
                p.add_argument("--material", choices=("yes", "no"))
                p.add_argument("--structural", action="store_true",
                               help="esqueleto que não atende a nenhum critério (tipos, assinaturas, stub); aceito antes do Red, sem --ca")
            if action in ("test-write", "change", "red-reject", "manual", "reclassify"):
                p.add_argument("--ca", required=action != "change", help="IDs separados por vírgula; manual/reclassify exigem um ID")
            if action == "manual":
                p.add_argument("--by", help="quem conferiu; obrigatório quando complementa CA automatizado")
                p.add_argument("--how", help="como conferiu (tela, passos, resultado); obrigatório quando complementa CA automatizado")
            if action == "red-reject":
                p.add_argument("--receipt", type=int, help="recibo exato rejeitado; obrigatório para Red não comprovado superado")
            if action == "reclassify":
                p.add_argument("--authorization", required=True,
                               help="autorização real do usuário para new -> regression após Red nascido verde")
        if action == "handoff":
            p.add_argument("--ack-rejections", help="SHA-256 do diagnóstico conferido no resumo.")
            p.add_argument("--ack-notices", help="SHA-256 dos avisos mostrados no review-start e no report.")
        if action in ("review-pass", "review-result"):
            p.add_argument("--standards", required=True, help="referência ao parecer Standards real")
            p.add_argument("--spec", required=True, help="referência ao parecer Spec real")
            p.add_argument("--standards-file", type=Path, help="texto integral Standards (UTF-8, sem segredos)")
            p.add_argument("--spec-file", type=Path, help="texto integral Spec (UTF-8, sem segredos); use ambos")
            p.add_argument("--ref", required=True, help="referência à conferência dos dois pareceres reais")
        if action == "review-result":
            for axis in ("standards", "spec"):
                p.add_argument(f"--{axis}-origin", choices=REVIEW_ORIGINS, help="quem revisou; obrigatório em journals novos")
                p.add_argument(f"--{axis}-transcript",
                               help=f"ID do subagente no Claude Code, ou caminho da transcrição; dispensa --{axis}-file e comprova o texto")
        if action == "review-interrupted":
            p.add_argument("--reason", choices=REVIEW_INTERRUPTION_REASONS, required=True)
            p.add_argument("--ref", required=True, help="referência real à falha/limitação, sem segredos")
            p.add_argument("--standards-file", type=Path, help="retorno original disponível, mesmo incompleto")
            p.add_argument("--spec-file", type=Path, help="retorno original disponível, mesmo incompleto")
        if action == "report":
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--historical", action="store_true", help="valida fechamento e logs, não o worktree atual")
            mode.add_argument("--resume", action="store_true", help="triagem compacta da retomada e pendências, sem aprovar gates")
        elif action == "check":
            p.add_argument("--historical", action="store_true", help="valida fechamento e logs, não o worktree atual")
        if action == "record-delivery":
            p.add_argument("--ref", required=True, help="conferência real do delta de status/evidências pelo workflow")
        if action == "run":
            p.add_argument("argv", nargs=argparse.REMAINDER)
        if action == "bootstrap":
            p.add_argument("--clean-copy", type=Path, help="diretório físico isolado para executar o comando")
            p.add_argument("--copy-path", action="append", default=[], help="arquivo revisado relativo à raiz; repita por arquivo")
        if action in COMMAND_EVENTS:
            p.add_argument("--ref", required=True)
            p.add_argument("--changed-reason", help="Motivo real de retentativa com argv/marcador diferente; sem segredos.")
            if action in ("red", "green", "regression", "environment-check"):
                p.add_argument("--ca", required=True, help="IDs separados por vírgula")
            if action == "red":
                p.add_argument("--failure-kind", choices=("functional", "bootstrap"))
                p.add_argument("--expect-failure", help="Trecho literal específico esperado no log, sem segredos.")
        if action == "regularize":
            p.add_argument("--profile", choices=PROFILES, required=True)
            p.add_argument("--integrations", choices=("complete", "core-only"), required=True)
        if action in ("close-manual", "tool-update", "regularize"):
            p.add_argument("--authorization", required=True)
            p.add_argument("--ref", required=True)
        if action == "abandon":
            p.add_argument("--ref", required=True, help="motivo real para encerrar o journal sem aprovar a tarefa")
        if action in ("discard", "reopen"):
            p.add_argument("ref")
        if action == "close":
            p.add_argument("state", choices=("ATENDIDO", "PENDENTE", "BLOQUEADO"))
            p.add_argument("ref")
            p.add_argument("--task", help="ID da tarefa canônica para registro posterior")
            p.add_argument("--delivery-file", action="append", default=[], help="registro canônico existente; repita para roadmap")
            p.add_argument("--no-delivery", help="motivo real para fechar tarefa documentada sem snapshot de entrega")
    p = sub.add_parser("active", description="Localize o journal aberto do projeto. Somente leitura; --use só grava a escolha, fora do projeto.")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--task", help="ID da tarefa (F001-T001)")
    p.add_argument("--use", type=Path, help="journal do seu trabalho entre os abertos; o guard passa a usá-lo")
    sub.add_parser("guard", description="Avalia a edição de um agente, em JSON na entrada padrão. 0 permite; 2 recusa.")
    args = parser.parse_args(cli)
    if args.action == "guard":
        try:
            reason = guard(json.load(sys.stdin))
        except Exception as exc:  # any other exit code would let the edit through
            reason = (f"não foi possível avaliar a edição: {exc}. Para desligar o guard, a pessoa inicia "
                      "a sessão do agente com SDD_GUARD=off")
        if reason:
            print("SDD GUARD: " + reason)
        return 2 if reason else 0
    if args.action == "active":
        try:
            return show_active(args)
        except (OSError, ValueError) as exc:
            print(f"ENTRADA INVÁLIDA: {exc}")
            return 2
    path = args.journal.absolute()
    if args.action in ("init", "check", "report") or not path.is_file():
        return run_action(args, path, command)
    try:
        lock = path.open("r+b")  # NFS only grants an exclusive lock on a writable descriptor
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("ENTRADA INVÁLIDA: outro comando está usando este journal; aguarde e repita, um por vez. Nada foi gravado.")
        return 2
    except OSError as exc:
        print(f"ENTRADA INVÁLIDA: não foi possível travar o journal ({exc.strerror}); use diretório local gravável. Nada foi gravado.")
        return 2
    with lock:  # held during the captured command; the kernel drops it if we die
        return run_action(args, path, command)


def run_action(args, path, command):
    try:
        need(path.parent.is_dir() and not (path.parent.stat().st_mode & 0o077)
             and not path.is_symlink(), "use journal em diretório privado (mktemp -d em armazenamento persistente)")
        if args.action == "init":
            data = typed_init(args)
            need(nonempty(data.get("ref")), "referência ao plano apresentada é obrigatória")
            check({"criteria": data["criteria"], "events": [{"kind": "plan", "ref": data["ref"]}]})
            root = git_root()
            need(Path.cwd().resolve() == root, "inicie journal na raiz Git do projeto")
            need(not path.parent.resolve().is_relative_to(root), "journal deve ficar fora do worktree")
            policy = require_policy(root, args)
            header = {"type": "init", "schema": 3, "root": str(root), "profile": args.profile, "reviewer_origin": True,
                      "criteria": data["criteria"], "ref": data["ref"],
                      # Index-independent target; journals without it keep the original fingerprint.
                      "inventory": "present"}
            need(len(journal_tasks(data)) == 1, "todos os critérios devem ter o ID da mesma tarefa (F001-T001-CA01); um journal por tarefa")
            task, document, documented = canonical_task(root, data)
            if args.no_task is not None:
                need(nonempty(args.no_task) and document is None, "--no-task exige motivo real e tarefa sem documento canônico")
                header["no_task"] = args.no_task
            need(document or not documented or args.no_task is not None,
                 "projeto com tarefas documentadas: use o ID da tarefa existente nos critérios (F001-T001-CA01) ou --no-task com motivo")
            need(document or not task or args.no_task is not None,
                 f"documento da tarefa {task} não localizado em docs/features; crie-o antes, ou use --no-task com motivo")
            need(args.demand is None or (task is None and valid_demand(args.demand)),
                 "--demand é para trabalho sem ID de tarefa: uma linha de até 200 caracteres")
            if args.demand is not None:
                header["demand"] = args.demand
            header["integrations"] = args.integrations
            header["write_baseline"] = write_snapshot(root, scoped=True)
            header["disclosure"] = True
            previous, higher, dropped, unrelated = earlier_attempts(root, args, data["criteria"], header["write_baseline"])
            if higher:
                need(nonempty(args.authorization), lower_than(args.profile, higher)
                     + 'mantenha o perfil ou, com a decisão da pessoa, use --authorization "resposta citada"')
                header["lowered"] = {"from": higher[0][0], "paths": [path for _, path in higher], "authorization": args.authorization}
            else:
                need(args.authorization is None, "--authorization no init serve só para reduzir o perfil deste mesmo trabalho; retire a opção")
            changed_kind = require_kinds(args, data["criteria"], previous, dropped)
            if changed_kind:
                header["changed_kind"] = changed_kind
            if previous:
                header["previous"] = previous
            if unrelated:
                header["independent"] = {"paths": unrelated, "authorization": args.independent}
            guarded, detail = guard_state(root)
            needed = args.profile == "strict" and guarded != "ativo"
            need(needed or args.guard_authorization is None, "--guard-authorization serve só para Strict sem guard ativo; retire a opção")
            need(not needed or nonempty(args.guard_authorization), f"Strict exige o guard ativo, e o estado dele é {guarded}: {detail}. "
                 'Para seguir sem ele, com a decisão da pessoa, use --guard-authorization "resposta citada"')
            if args.profile == "strict":
                header["guard"] = {"state": guarded, **({"authorization": args.guard_authorization} if needed else {})}
            for mode in ("target_evidence", "copy_sequence_evidence", "review_verdicts", "review_chain"):
                header[mode] = True
            need(not args.bootstrap_ca or args.red_evidence, "bootstrap-ca exige --red-evidence")
            if args.red_evidence:
                red_bootstrap_ids(data["criteria"], args.bootstrap_ca)
                header["red_evidence"] = True
                header["red_bootstrap_ids"] = args.bootstrap_ca
            if args.criterion_evidence:
                need(header.get("red_evidence"), "--criterion-evidence exige --red-evidence")
                header["criterion_evidence"] = True
                if any(c["kind"] == "environment" for c in data["criteria"]):
                    header["environment_prepare"] = True
            need(args.criterion_evidence or all(c["kind"] != "environment" for c in data["criteria"]),
                 "CA de ambiente exige --criterion-evidence")
            if args.attempt_evidence:
                need(args.criterion_evidence, "--attempt-evidence exige --criterion-evidence")
                header["attempt_evidence"] = True
            if args.reference_evidence:
                header["reference_evidence"] = True
            if args.tool_evidence:
                need(args.reference_evidence, "--tool-evidence exige --reference-evidence")
                header["tool_manifest"] = tool_manifest()
            append(path, header, create=True)
            if previous:
                opened = replay(path)[0]
                print(f"CONTINUAÇÃO de {len(previous)} journal(s) encerrado(s) sem aprovação; revisão e verificação não são herdadas.")
                show_notices(opened)
                if opened["inherited"]:
                    print("GREEN ANTERIOR com arquivos iguais; basta regression nova: " + ", ".join(opened["inherited"]))
            left = sorted(dropped - {c["id"] for c in data["criteria"]})
            if left:
                print("AVISO: CA new deixado por journal já aprovado, continua pendente: " + ", ".join(left))
            print(policy)
            if guarded != "ativo":
                print(f"AVISO: guard {guarded}; edição de código sem journal não é impedida neste projeto: {detail}")
            print(f"JOURNAL INICIADO: {path}")
            if in_journals_dir(path):
                choose(root, journals_dir() / path.parent.name / path.name)
            else:
                print(f"AVISO: journal fora de {journals_dir()}/<pasta>/journal.jsonl; active não o encontra em nova sessão.")
            return 0
        state = replay(path)
        record, pending, active, closed, count, refs, reviewed, verified = state
        root = Path(json.loads(path.read_text(encoding="utf-8").splitlines()[0])["root"])
        scoped = bool(record.get("target_evidence"))
        if args.action == "report":
            if not args.historical:
                need(root.is_dir(), "worktree original indisponível")
            return report(state, root, historical=args.historical, resume=args.resume,
                          diagnostics=rejection_summary(path, record))
        if args.action == "check" and args.historical:
            diagnostics = rejection_summary(path, record)
            if diagnostics["status"] != "not-recorded" or diagnostics["matches_ack"] is False:
                print("DIAGNÓSTICO DE REJEIÇÕES: " + diagnostics["status"] + "; consulte report --historical.")
            show_waivers(record)
            errors = journal_errors(state, root, historical=True)
            if errors:
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            print(f"G4 HISTÓRICO ATENDIDO — alvo revisado={verified}; não valida o worktree atual nem autoriza Git.")
            return 0
        need(root.is_dir(), "worktree original indisponível")
        if args.action == "check":
            if "abandoned" in record:
                print("JOURNAL ABANDONADO — não aprova a tarefa: " + json.dumps(record["abandoned"], ensure_ascii=False))
                return 1
            if record.get("manual_close"):
                print("G4 MANUAL REGISTRADO — não equivale a journal consistente.")
                return 1
            diagnostics = rejection_summary(path, record)
            if diagnostics["status"] != "not-recorded" or diagnostics["matches_ack"] is False:
                print("DIAGNÓSTICO DE REJEIÇÕES: " + diagnostics["status"] + "; consulte report.")
            show_waivers(record)
            errors = journal_errors(state, root, diagnostics=diagnostics)
            if errors:
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            if record.get("delivery_target"):
                print(f"JOURNAL CONSISTENTE — alvo revisado={verified}; registro de entrega={record['delivery_target']}; confira evidências reais.")
            else:
                print(f"JOURNAL CONSISTENTE — alvo={verified}; confirme evidências reais; não é aprovação de G4.")
            return 0
        if args.action == "tool-update":
            need(not closed, "journal já encerrado")
            need("tool_manifest" in record, "journal sem manifesto de ferramental")
            entry = {"type": "tool-update", "before": manifest_hash(record["tool_manifest"]),
                     "tool_manifest": tool_manifest(), "authorization": args.authorization, "ref": args.ref}
            replay(path, entry)
            append(path, entry)
            print("FERRAMENTAL ATUALIZADO — " + entry["before"] + " -> " + manifest_hash(entry["tool_manifest"]))
            return 0
        if args.action == "regularize":  # declares rules, not evidence; the later close needs the matching tool
            policy = check_policy(root, args.profile, args.integrations)
            named = identity(record)
            if named and "profile" not in record:
                found, problems = project_journals(root, skip=path)
                need(all(owner is None or identity(owner) != named for _, owner in problems),
                     "journal deste mesmo trabalho em uso ou ilegível: " + "; ".join(text for text, _ in problems))
                work = same_work(found, named)
                higher = higher_profiles([(other, item[0]) for other, item in found if str(other) in work], args.profile)
                need(not higher, lower_than(args.profile, higher)
                     + "para reduzir com a decisão da pessoa, registre abandon e abra outro journal com --authorization")
            entry = {"type": "regularize", "profile": args.profile, "integrations": args.integrations,
                     "authorization": args.authorization, "ref": args.ref}
            replay(path, entry)
            append(path, entry)
            print(policy)
            print("JOURNAL REGULARIZADO — autorização declarada pelo agente; o que faltou antes continua sem prova.")
            return 0
        # abandon approves nothing; reopen only withdraws handoff and the next one needs the matching tool
        if args.action not in ("reopen", "abandon"):
            require_tool_match(record)
        if args.action == "record-delivery":
            need(closed and not record.get("manual_close") and record.get("delivery")
                 and nonempty(args.ref), "entrega exige close ATENDIDO com snapshot prévio e conferência real")
            current = target_fingerprint(root, record)
            need(target_fingerprint(root, record, restore=record["delivery"]) == verified and target_fingerprint(root, record) == current,
                 "delta fora dos registros de entrega ou alvo instável; revalide")
            before = record.get("delivery_target", verified)
            if current != before:
                entry = {"type": "delivery", "before": before, "target": current, "ref": args.ref}
                replay(path, entry)
                append(path, entry)
            print(f"REGISTRO DE ENTREGA CONFERIDO — alvo revisado={verified}; alvo registrado={current}; não é nova revisão nem autorização Git.")
            return 0
        need(not closed, "journal já encerrado")
        if args.action == "run" or args.action in COMMAND_EVENTS:
            intent = None
            clean_copy = None
            copy_evidence = None
            argv = args.argv if args.action == "run" else command
            if args.action in COMMAND_EVENTS:
                need(not pending and nonempty(args.ref), "resolva comando pendente; informe referência real")
                need(args.action != "prepare" or record["active_review_target"] is None,
                     "rodada de revisão aberta; registre review-interrupted antes de preparar ambiente")
                intent = {"kind": args.action, "ref": args.ref}
                if args.action in ("red", "green", "regression", "environment-check"):
                    intent["ids"] = args.ca.split(",")
                if args.action == "environment-check":
                    need(record.get("criterion_evidence"), "environment-check exige --criterion-evidence")
                if args.action == "red":
                    if record.get("red_evidence"):
                        intent.update(failure_kind=args.failure_kind, expected_failure=args.expect_failure)
                        validate_red_intent(record, intent)
                    else:
                        need(args.failure_kind is None and args.expect_failure is None,
                             "classificação/marcador exigem novo journal com --red-evidence")
                    if scoped:  # the Red only proves the absence of behavior if everything written so far is known
                        snapshot = write_snapshot(root, True)
                        need(snapshot == record["write_files"],
                             "antes do Red, registre o que já foi escrito: teste com test-write; esqueleto que não atende ao "
                             "critério com change --structural --path; dependência (com --ca se o ciclo foi reaberto) e docs/ com change --material no; o resto (código ou outro documento já "
                             "escrito), não desfaça nem restaure: mostre à pessoa e pergunte (evidencias.md, Código que já existe); " + snapshot_gap(snapshot, record["write_files"]))
                expected = dict(intent, exit=1 if args.action == "red" else 0)
                validate_prefix(record, criterion_events(expected, record["criteria"]), append=True)
                if args.action in ("bootstrap", "verify"):
                    need("verificacao" in refs and reviewed == target_fingerprint(root, record),
                         "comando final exige revisão do alvo atual e leitura de verificacao")
                if args.action == "verify" and record.get("copy_sequence_evidence"):
                    need(len(record["copy_sequence"]) >= len(record["copy_retry_prefix"]),
                         "bootstrap interrompido: repita toda a sequência conhecida")
                if args.action == "bootstrap":
                    if scoped:
                        need(args.clean_copy is not None and args.copy_path,
                             "bootstrap exige --clean-copy e --copy-path no modo de alvo")
                        supplied = args.clean_copy.absolute()
                        clean_copy = supplied.resolve(strict=True)
                        need(supplied == clean_copy, "informe caminho físico da cópia, sem redirecionamento")
                        valid_copy_root(clean_copy, root, path)
                        paths = sorted(args.copy_path)
                        expected_copy = manifest_hash(selected_manifest(record["write_files"], paths))
                        initial = str(clean_copy) not in record["copy_sessions"]
                        need(initial or record["copy_sessions"][str(clean_copy)] == expected_copy,
                             "manifesto selecionado mudou; use cópia limpa")
                        need(copy_manifest(clean_copy, paths, initial=initial) == expected_copy,
                             "bytes ou permissões da cópia divergem do alvo revisado")
                        copy_evidence = {"paths": paths, "target": expected_copy, "initial": initial}
                    else:
                        need(args.clean_copy is None and not args.copy_path,
                             "opções de cópia exigem --target-evidence no init")
            if argv and argv[0] == "--":
                argv = argv[1:]
            need(argv and active is None and record["events"][-1]["kind"] != "handoff",
                 "comando ausente, interrompido ou após handoff")
            seq = count + 1
            start = {"type": "start", "seq": seq, "argv": argv,
                     "cwd": str(clean_copy) if clean_copy is not None else os.getcwd()}
            if copy_evidence is not None:
                start["copy_evidence"] = copy_evidence
            if intent:
                start["intent"] = intent
                if args.changed_reason is not None:
                    start["changed_reason"] = args.changed_reason
            if "verificacao" in refs or record.get("review_chain"):
                start["target"] = target_fingerprint(root, record)
            replay(path, start)
            append(path, start)
            log = path.parent / f"command-{seq:04}.log"
            started = time.monotonic()
            with os.fdopen(os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
                try:
                    code = subprocess.run(argv, cwd=clean_copy, stdout=stream, stderr=subprocess.STDOUT).returncode
                    if code < 0:
                        code = 128 - code
                except OSError as exc:
                    stream.write(str(exc).encode("utf-8", errors="replace"))
                    code = 127
            result = {"type": "result", "seq": seq, "exit": code, "sha256": digest(log),
                      "duration_ms": round((time.monotonic() - started) * 1000)}
            if "target" in start:
                result["target"] = target_fingerprint(root, record)
            if copy_evidence is not None:
                try:
                    result["copy_target"] = copy_manifest(clean_copy, copy_evidence["paths"])
                except (OSError, ValueError):
                    result["copy_target"] = None
            append(path, result)
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 16384))
                print(stream.read().decode("utf-8", errors="replace"))
            print(f"COMANDO {seq}: exit={code}; log={log}")
            if intent:
                event = dict(intent)
                if needs_target(intent["kind"], record):
                    event["target"] = target_fingerprint(root, record)
                entry = {"type": "event", "event": event}
                try:
                    require_tool_match(record)
                    replay(path, entry)
                except (JournalError, ValueError, KeyError, TypeError) as exc:
                    reject(path, args.action, str(exc), type(exc).__name__, receipt=seq)
                    failed = {"type": "discard", "ref": "tentativa tipada não comprovada; consulte log e repita a mesma finalidade"}
                    replay(path, failed)
                    append(path, failed)
                    print(f"TENTATIVA NÃO COMPROVADA: {exc}; repita com mesmos --ref/--ca"
                          + ("; Red que nasceu verde: registre red-reject com motivo" if intent["kind"] == "red" and not code else ""))
                    if record.get("red_evidence") and intent["kind"] == "red":
                        return 2  # The raw command exit remains in the receipt; evidence was rejected.
                    return code if code else 2
                append(path, entry)
                print(f"EVIDÊNCIA REGISTRADA: {intent['kind']}; comando {seq}")
            return code
        if args.action == "review-interrupted":
            need(record.get("open_review_target") is not None,
                 "interrupção exige rodada aberta no modo de vereditos")
            sources = {"Standards": args.standards_file, "Spec": args.spec_file}
            contents = {axis: read_report(source) for axis, source in sources.items() if source is not None}
            entry = {"type": "review-interrupted", "reason": args.reason, "ref": args.ref,
                     "target": record["open_review_target"], "observed_target": target_fingerprint(root, record),
                     "report_files": {axis: hashlib.sha256(data).hexdigest()
                                      for axis, data in contents.items()}}
            replay(path, entry, review_contents=contents)
            archive_report_contents(path, contents)
            append(path, entry)
            print("REVISÃO INTERROMPIDA REGISTRADA — G4 pendente; nova rodada completa necessária.")
            return 1
        if args.action in ("event", "review-pass", "review-result", *MARK_EVENTS):
            if args.action in ("review-pass", "review-result"):
                event = {"kind": "review", "axes": ["Standards", "Spec"],
                         "reports": {"Standards": args.standards, "Spec": args.spec},
                         "blocking": False, "ref": args.ref}
            elif args.action in MARK_EVENTS:
                event = typed_event(args)
            else:
                event = json.load(sys.stdin)
            need(not ({"target", "report_files", "verdicts", "write_delta", "write_checkpoint", "write_ignored", "review_snapshot", "failure_kind", "expected_failure", "reference_sha256", "rejection_ack", "notices_ack"} & event.keys()),
                 "fingerprint, arquivos de parecer e deltas são coletados pelo journal, não declarados")
            if event["kind"] in ("review", "review-blocked"):
                need((args.action == "review-result") == bool(record.get("review_verdicts")),
                     "journal com vereditos exige review-result; preserve modo legado nos anteriores")
            if event["kind"] == "waiver-decision":
                event.update(task=", ".join(sorted(journal_tasks(record) - {None})) or None, authorship=DECLARED)
            if event["kind"] == "ignored":
                need(args.action == "ignored" and scoped, "ignored exige comando tipado e init --target-evidence")
                event["write_ignored"] = ignored_files(root, record["write_files"], args.path)
            if "write_files" in record:
                if event["kind"] in WRITE_EVENTS or (scoped and event["kind"] == "scaffold"):
                    need(args.action == event["kind"],
                         "journal com observação exige test-write/change tipado com --path"
                         if event["kind"] in WRITE_EVENTS else "scaffold exige caminhos tipados com --path")
                    event["write_delta"] = write_delta(root, record["write_files"], args.path, event["kind"], scoped)
                elif event["kind"] == "scaffold":
                    need(args.action != "scaffold" or not args.path, "--path de scaffold exige modo de alvo")
                    event["write_checkpoint"] = write_snapshot(root)
            elif args.action in WRITE_EVENTS or args.action == "scaffold":
                need(not args.path, "--path exige init --observe-writes; preserve o journal anterior")
            if event["kind"] == "handoff" and record.get("disclosure"):
                snapshot, ack = notice_snapshot(record), getattr(args, "ack_notices", None)
                need(ack == (snapshot["sha256"] if snapshot["count"] else None),
                     "há avisos a reconhecer com --ack-notices " + snapshot["sha256"] + ": " + "; ".join(notices(record))
                     if snapshot["count"] else "não há avisos; retire --ack-notices")
                need(all(previous_status(item) != "alterado" for item in record.get("previous", [])),
                     "journal anterior desta tarefa foi alterado depois do init; investigue antes de prosseguir")
                event["notices_ack"] = snapshot
            if event["kind"] == "handoff" and record.get("attempt_evidence"):
                need(args.action == "handoff", "use handoff tipado para conferir rejeições")
                diagnostics = rejection_summary(path, record)
                snapshot = diagnostics["snapshot"]
                need(snapshot is not None, "diagnóstico de rejeições indisponível; preserve-o e investigue")
                need((not snapshot["count"] and args.ack_rejections is None)
                     or args.ack_rejections == snapshot["sha256"],
                     "confira rejections.jsonl e report; reconheça no resumo com --ack-rejections SHA-256 atual")
                event["rejection_ack"] = snapshot
            elif args.action == "handoff":
                need(args.ack_rejections is None, "--ack-rejections exige --attempt-evidence")
            if needs_target(event["kind"], record):
                event["target"] = target_fingerprint(root, record)
            if event["kind"] == "review-start":
                require_ready(root, record)
                if "guard" in record:
                    event["guard"] = guard_state(root)[0]
            if record.get("review_chain") and event["kind"] == "review-start":
                event["review_snapshot"] = write_snapshot(root, scoped)
                need(target_fingerprint(root, record) == event["target"], "alvo mudou durante snapshot de revisão")
            entry = {"type": "event", "event": event}
            if event["kind"] == "read" and record.get("reference_evidence"):
                need(args.action == "read", "use read tipado para recuperar a referência instalada")
                contents = read_reference(event["name"])
                event["reference_sha256"] = hashlib.sha256(contents).hexdigest()
                replay(path, entry, reference_contents=contents)
                archive_report_contents(path, {event["name"]: contents}, path_for=reference_path)
                print(contents.decode("utf-8"), end="\n", flush=True)
                print("REFERÊNCIA RECUPERADA (compreensão não comprovada): " + event["reference_sha256"], flush=True)
            if args.action == "review-result":
                need(record.get("open_review_target") is not None, "review-result exige rodada aberta por review-start")
                contents, proofs = review_returns(args, record, root)
                verdicts = review_verdicts(contents, event["target"] if record.get("reviewer_origin") else None)
                if record.get("reviewer_origin"):
                    event["reviewers"] = review_origin(
                        args, proofs, any(getattr(args, axis.lower() + "_origin") == "subagent" and axis not in proofs for axis in contents)
                        and transcript_seen(root, record["open_review_at"], proofs))
                blocked = "BLOCKED" in verdicts.values()
                event.update(kind="review-blocked" if blocked else "review", blocking=blocked,
                             verdicts=verdicts)
                event["report_files"] = {axis: hashlib.sha256(data).hexdigest() for axis, data in contents.items()}
                replay(path, entry, review_contents=contents)
                archive_report_contents(path, contents)
            elif args.action == "review-pass":
                need(bool(args.standards_file) == bool(args.spec_file), "informe os dois arquivos de parecer")
                if args.standards_file:
                    replay(path, entry)  # Reject invalid transitions before archiving.
                    event["report_files"] = archive_reports(path, {"Standards": args.standards_file,
                                                                  "Spec": args.spec_file})
        elif args.action in ("discard", "reopen"):
            entry = {"type": args.action, "ref": args.ref}
        elif args.action == "abandon":
            entry = {"type": "abandon", "ref": args.ref}
            replay(path, entry)
            append(path, entry)
            print("JOURNAL ABANDONADO — não aprova a tarefa; para continuar, abra outro com init.")
            return 0
        elif args.action == "close-manual":
            entry = {"type": "close-manual", "authorization": args.authorization, "ref": args.ref}
            replay(path, entry)
            append(path, entry)
            print("G4 MANUAL REGISTRADO — decisão excepcional do workflow; não autoriza Git.")
            return 0
        elif args.action == "close":
            need(nonempty(args.ref), "fundamente a decisão do workflow")
            need(bool(args.task) == bool(args.delivery_file) and
                 (args.state == "ATENDIDO" or not args.delivery_file),
                 "snapshot de entrega somente no close ATENDIDO, com --task e --delivery-file")
            need(args.no_delivery is None or (args.state == "ATENDIDO" and not args.delivery_file
                                              and nonempty(args.no_delivery)),
                 "--no-delivery exige motivo, close ATENDIDO e ausência de --delivery-file")
            if args.state != "ATENDIDO":
                entry = {"type": "decision", "state": args.state, "ref": args.ref}
                replay(path, entry)
                append(path, entry)
                print(f"G4 {args.state}: {args.ref}")
                return 1
            if "regularized" in record:  # AGENTS.md may have been edited since
                try:
                    check_policy(root, record["profile"], record["integrations"]["mode"])
                except JournalError as exc:
                    raise JournalError(f"{exc}; este journal foi regularizado com outra política: abra novo journal "
                                       "ou use close-manual autorizado")
            errors = journal_errors(state, root, diagnostics=rejection_summary(path, record))
            if errors:
                reject(path, "close", "; ".join(errors), "PendingEvidence")
                print("G4 PENDENTE: " + "; ".join(errors))
                return 1
            task, document, documented = canonical_task(root, record)
            if args.delivery_file:
                tasks = journal_tasks(record) - {None}
                need("no_task" not in record and (not tasks or args.task in tasks) and
                     (document is None or document in args.delivery_file),
                     f"entrega não corresponde à tarefa deste journal: {', '.join(sorted(tasks)) or 'nenhuma'}; registro: {document or 'não localizado'}")
            elif args.no_delivery is None:
                need(document is None and ("no_task" in record or not documented),
                     f"projeto com registro canônico: feche com --task {task or '<ID>'} --delivery-file {document or '<registro>'} (e o "
                     "roadmap, se for atualizar) ou justifique com --no-delivery; o close não pode ser reaberto")
            entry = {"type": "close", "ref": args.ref, "target": target_fingerprint(root, record)}
            if args.no_delivery is not None:
                entry["no_delivery"] = args.no_delivery
            if "tool_manifest" in record:
                require_tool_match(record)
                entry["tool_close"] = manifest_hash(record["tool_manifest"])
            if args.delivery_file:
                snapshot = delivery_snapshot(root, args.task, args.delivery_file)
                need(target_fingerprint(root, record, restore=snapshot) == verified and target_fingerprint(root, record) == verified,
                     "snapshot não corresponde ao alvo revisado")
                entry["delivery"] = snapshot
        replay(path, entry)
        append(path, entry)
        if args.action == "close" and "lowered" in record:
            print("DISPENSA OU LIMITE: " + waiver_items(record)["lowered-profile"])
        print("G4 ATENDIDO — decisão registrada pelo workflow; não autoriza Git." if args.action == "close"
              else "EVENTO REGISTRADO")
        if args.action == "waiver-decision":
            print(f"Decisão {DECLARED}.")
        if args.action in ("event", "review-pass", "review-result", *MARK_EVENTS) and "target" in entry["event"]:
            print(f"ALVO SHA-256: {entry['event']['target']}")
        if args.action == "review-start":
            show_notices(record)
            if record.get("disclosure") and not any(e["kind"] == "preflight" for e in record["events"]):
                print("AVISO: nenhuma suíte completa registrada com preflight; sem ela, o revisor pode bloquear por falta de prova.")
            if record.get("reviewer_origin"):
                print("COPIE NOS DOIS PEDIDOS — o parecer termina com estas duas linhas, escritas pelo revisor, com um só veredito:\n"
                      f"SDD-TARGET: {entry['event']['target']}\nSDD-REVIEW: PASS ou BLOCKED\n"
                      "Não edite nada até o review-result: qualquer escrita muda o alvo e descarta os pareceres. "
                      "Achado não bloqueante não exige edição.")
                print("DEPOIS DOS DOIS RETORNOS: python3 " + shlex.join([str(Path(__file__).resolve()), "review-result", str(path)])
                      + " --standards ID --spec ID --standards-origin subagent --spec-origin subagent"
                      " --standards-transcript ID --spec-transcript ID --ref \"conferência\"\n"
                      "O ID é o do subagente no Claude Code; o verificador lê o parecer da transcrição, sem copiar nem resumir. "
                      "Em outra interface, use --standards-file e --spec-file com o texto integral: fica como origem declarada"
                      + (" e o G4 exige decisão humana (waiver-decision --waiver unproven-review)." if record.get("profile") == "strict" else "."))
        if args.action == "review-result" and entry["event"]["blocking"]:
            print("REVISÃO BLOQUEADA REGISTRADA — corrija achados e faça nova revisão; G4 pendente.")
            return 1
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, RuntimeError) as exc:
        # Rejections are diagnostic, not accepted evidence; do not copy input or argv.
        if args.action == "report":
            print(json.dumps({"g4": "INVALIDO", "error": "Journal ou alvo inválido; consulte check para diagnóstico."},
                             ensure_ascii=False))
            return 2
        if args.action not in ("init", "check"):
            reject(path, args.action, str(exc) if isinstance(exc, JournalError) else
                   f"arquivo ausente ou inacessível ({type(exc).__name__})" if isinstance(exc, OSError) else "entrada ou operação inválida",
                   type(exc).__name__)
        print(f"ENTRADA INVÁLIDA: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(journal_main() if len(sys.argv) > 1 else legacy_main())
