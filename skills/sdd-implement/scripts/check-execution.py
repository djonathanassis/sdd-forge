#!/usr/bin/env python3
"""Check reported execution evidence, not agent logs or actual authorization."""
import json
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
    require(last_env < 0 or bootstrap > last_env, "bootstrap limpo final pendente")
    require(verify >= 0 and verify > max(last_change, review, bootstrap, *greens.values()),
            "verificação completa final pendente")
    require(bool(events) and events[-1]["kind"] == "handoff", "handoff ausente")
    return errors


def main():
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


if __name__ == "__main__":
    sys.exit(main())
