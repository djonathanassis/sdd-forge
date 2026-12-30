#!/usr/bin/env python3
"""Compare local Matt origin metadata for one explicitly identified skill, not runtime provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import re

SHA = re.compile(r"[a-fA-F0-9]{40}\Z")
NAMES = ("grill-with-docs", "grilling", "domain-modeling", "tdd",
         "codebase-design", "setup-matt-pocock-skills", "code-review")
MAX = 4 * 1024 * 1024


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("arquivo regular necessário; informe o caminho físico")
    with path.open("rb") as stream:
        data = stream.read(MAX + 1)
    if len(data) > MAX:
        raise ValueError("arquivo acima do limite")
    return data


def sha(value):
    return value.lower() if isinstance(value, str) and SHA.fullmatch(value) else None


def inspect(name, path, lock, dependencies):
    # The caller selects a candidate from the session. A real path is not
    # evidence that the agent used it, or that installed bytes match upstream.
    candidate = path.expanduser().absolute()
    physical = candidate.resolve(strict=True)
    if physical.name != "SKILL.md" or physical.parent.name != name:
        raise ValueError("informe SKILL.md da skill selecionada")
    body = read(physical)
    if not re.search(r"^name:\s*" + re.escape(name) + r"[ \t]*$", body.decode("utf-8"), re.M):
        raise ValueError("metadado name não corresponde à skill")
    pin_values = [line.split("=", 1)[1] for line in read(dependencies).decode("utf-8").splitlines()
                  if line.startswith("MATT_DEFAULT_REF=")]
    if len(pin_values) != 1 or not sha(pin_values[0]):
        raise ValueError("ref padrão inválida")
    pin = sha(pin_values[0])
    records = []
    notes = []
    # Receipts are scoped to the physical installation directory only.
    if physical.parent.parent.name == "skills":
        receipt = physical.parent.parent.parent / "modular-sdd-matt-ref"
        if receipt.exists() or receipt.is_symlink():
            try:
                value = sha(read(receipt).decode("utf-8").strip())
                if value:
                    records.append({"source": "installer-receipt", "commit": value})
                else:
                    notes.append("INVALID_INSTALLER_RECEIPT")
            except (OSError, ValueError, UnicodeError):
                notes.append("INVALID_INSTALLER_RECEIPT")
    # A lock entry is metadata, not a proof of the bytes or agent resolution.
    # Never guess that computedHash (folder digest) or ref (requested ref)
    # identifies the actual commit. Only an explicit full commit is compared.
    requested_ref = None
    if lock is not None:
        lock = lock.expanduser().absolute()
        if not candidate.is_relative_to(lock.parent) or not physical.is_relative_to(lock.parent.resolve()):
            raise ValueError("lock fora do escopo físico da skill")
        try:
            data = json.loads(read(lock))
            entry = data.get("skills", {}).get(name) if isinstance(data, dict) else None
            if (not isinstance(data, dict) or data.get("version") not in (1, 2)
                    or not isinstance(entry, dict)
                    or entry.get("source") != "mattpocock/skills"
                    or entry.get("sourceType") != "github"):
                notes.append("LOCK_ENTRY_UNRECOGNIZED")
            else:
                requested_ref = sha(entry.get("ref"))
                commit = sha(entry.get("commit"))
                if commit:
                    records.append({"source": "skills-lock-commit", "commit": commit})
                else:
                    notes.append("LOCK_COMMIT_UNKNOWN")
        except (OSError, ValueError, UnicodeError, AttributeError, TypeError):
            notes.append("LOCK_UNREADABLE")
    commits = {entry["commit"] for entry in records}
    if len(commits) > 1:
        status = "CONFLICT"
    elif not commits:
        status = "UNKNOWN"
    elif pin not in commits:
        status = "MISMATCH"
    else:
        status = "MATCH_METADATA"
    if requested_ref is not None and requested_ref != pin:
        notes.append("REQUESTED_REF_DIFFERS")
    # Even matching metadata does not settle a conflicting requested ref or
    # unreadable explicitly supplied lock; keep those as diagnostic warnings.
    return {
        "skill": name, "candidate": str(candidate), "physical_path": str(physical),
        "skill_sha256": hashlib.sha256(body).hexdigest(), "pinned_commit": pin,
        "origin_metadata": records, "requested_ref": requested_ref,
        "status": status, "notes": notes, "runtime_origin": "UNVERIFIED",
        "contract_compatibility": "UNVERIFIED",
        "limit": "Metadados locais e hash do arquivo, não autenticação da origem, integridade upstream ou carregamento. Compare o contrato consumido antes de usar.",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--skill", choices=NAMES, required=True)
    p.add_argument("--path", type=Path, required=True, help="SKILL.md do candidato identificado na sessão")
    p.add_argument("--lock", type=Path, help="skills-lock.json do mesmo escopo, se existente")
    args = p.parse_args(argv)
    try:
        result = inspect(args.skill, args.path, args.lock,
                         Path(__file__).resolve().parents[1] / "DEPENDENCIES")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "MATCH_METADATA" and not result["notes"] else 2
    except (OSError, ValueError, UnicodeError, TypeError):
        print(json.dumps({"status": "INVALID", "runtime_origin": "UNVERIFIED",
                          "error": "Caminho, metadado ou escopo inválido/inacessível."}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
