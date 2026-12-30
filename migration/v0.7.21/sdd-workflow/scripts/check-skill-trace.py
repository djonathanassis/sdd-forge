#!/usr/bin/env python3
"""Read-only, scoped trace inspection. Tool success is not contract execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

MAX_BYTES = 64 * 1024 * 1024
NAME = re.compile(r"[A-Za-z0-9_.:-]{1,160}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def obj(value):
    return value if isinstance(value, dict) else {}


def blocks(value):
    return value if isinstance(value, list) else []


def read_trace(path):
    require(not path.is_symlink() and stat.S_ISREG(path.stat().st_mode),
            "use arquivo regular local, sem symlink")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(0 < len(raw) <= MAX_BYTES, "trace vazio ou acima de 64 MiB")
    return raw


def claude_records(raw):
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    require(rows and all(isinstance(row, dict) for row in rows), "JSONL inválido")
    require(any(row.get("type") in ("assistant", "user") and
                isinstance(row.get("message"), dict) for row in rows),
            "formato Claude não reconhecido")
    return rows


# Exact tool names and argument contracts in the assistant/user JSONL envelope.
# The bridge was reported by the R2 audit; its real export remains to be validated.
JSONL_SKILL_TOOLS = {"Skill": "skill", "mcp__opencode__skill": "id"}


def bridge_content_observed(content):
    # MCP returns may be a string or a sequence of typed text blocks.
    # Do not interpret arbitrary objects, assistant prose or nested tool names.
    if isinstance(content, str):
        return bool(content.strip())
    return any(obj(block).get("type") == "text"
               and isinstance(obj(block).get("text"), str) and obj(block)["text"].strip()
               for block in blocks(content))


def claude_events(rows, first, last, required):
    calls = {}
    all_calls = {}
    results = {}
    # Correlate only records in the selected range; old invocations cannot authorize a new task.
    for number, row in enumerate(rows, 1):
        if not first <= number <= last:
            continue
        message = obj(row.get("message"))
        session = row.get("sessionId")
        session = session if isinstance(session, str) and session else None
        for block in blocks(message.get("content")):
            block = obj(block)
            if row.get("type") == "assistant" and message.get("role") == "assistant" and block.get("type") == "tool_use":
                key = block.get("id")
                if not isinstance(key, str) or not key:
                    continue
                # A repeated ID, even from another tool or unrequested skill, is ambiguous.
                all_calls[key] = all_calls.get(key, 0) + 1
                tool = block.get("name")
                if not isinstance(tool, str) or tool not in JSONL_SKILL_TOOLS:
                    continue
                name = obj(block.get("input")).get(JSONL_SKILL_TOOLS[tool])
                if isinstance(name, str) and name in required:
                    calls.setdefault(key, []).append((name, number, tool, session))
            elif row.get("type") == "user" and message.get("role") == "user" and block.get("type") == "tool_result":
                key = block.get("tool_use_id")
                if isinstance(key, str) and key:
                    results.setdefault(key, []).append((number, block, session))
    events = []
    for key, matches in calls.items():
        for name, number, tool, session in matches:
            returns = results.get(key, [])
            end, status = None, "UNVERIFIED"
            if all_calls[key] == len(matches) == len(returns) == 1 and returns[0][0] > number:
                result_number, block, result_session = returns[0]
                if session is None or result_session is None or session == result_session:
                    end = result_number
                    content = block.get("content")
                    present = bridge_content_observed(content) if tool == "mcp__opencode__skill" else bool(content)
                    if block.get("is_error") is True:
                        status = "FAILED"
                    elif block.get("is_error", False) is False and present:
                        status = "INVOKED"
            events.append({"skill": name, "record": number, "result_record": end,
                           "state": status, "tool": tool})
    return events


def opencode_records(raw):
    data = json.loads(raw)
    require(isinstance(data, dict) and isinstance(data.get("messages"), list),
            "export OpenCode não reconhecido: esperado objeto messages")
    rows = data["messages"]
    require(rows and all(isinstance(row, dict) for row in rows), "messages inválido")
    require(any(isinstance(row.get("parts"), list) or
                obj(row.get("info")).get("type") in ("skill", "assistant") or
                row.get("type") in ("skill", "assistant") for row in rows),
            "formato de mensagens OpenCode não reconhecido")
    return rows


def opencode_events(rows, first, last, required):
    events = []
    for number, row in enumerate(rows, 1):
        if not first <= number <= last:
            continue
        info = obj(row.get("info")) or row
        # Native skill message is load evidence, not necessarily a tool invocation.
        name = info.get("name")
        if info.get("type") == "skill" and isinstance(name, str) and name in required:
            if isinstance(info.get("id"), str) and info.get("id") and isinstance(info.get("text"), str) and info["text"].strip():
                events.append({"skill": name, "record": number, "state": "LOAD_OBSERVED"})
        if info.get("role") != "assistant" and info.get("type") != "assistant":
            continue
        for part in blocks(row.get("parts")) + blocks(row.get("content")) + blocks(info.get("content") if info is not row else None):
            part = obj(part)
            if part.get("type") != "tool" or (part.get("tool") or part.get("name")) != "skill":
                continue
            state = obj(part.get("state"))
            inputs = obj(state.get("input"))
            name = inputs.get("name")
            if not isinstance(name, str):
                name = inputs.get("id")
            if isinstance(name, str) and name in required:
                status = state.get("status")
                observed = "FAILED" if status == "error" else (
                    "INVOKED" if status == "completed" and part.get("executed") is not False
                    and bool(state.get("output") or state.get("content")) else "UNVERIFIED")
                events.append({"skill": name, "record": number, "state": observed})
    return events


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=("claude-code", "opencode"),
                        help="Selecione o formato: claude-code (JSONL, inclusive ponte OpenCode) ou opencode (export messages).")
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--require", action="append", required=True, help="nome exato; repita por skill")
    parser.add_argument("--from-record", required=True, type=int, help="primeiro registro da demanda, 1-based")
    parser.add_argument("--through-record", type=int, help="último registro anterior à etapa; padrão: fim do trace")
    args = parser.parse_args(argv)
    try:
        required = set(args.require)
        require(len(required) == len(args.require) and all(NAME.fullmatch(name) for name in required),
                "nomes de skills inválidos ou duplicados")
        raw = read_trace(args.trace)
        rows = claude_records(raw) if args.agent == "claude-code" else opencode_records(raw)
        last = args.through_record if args.through_record is not None else len(rows)
        require(1 <= args.from_record <= last <= len(rows), "intervalo inválido")
        extract = claude_events if args.agent == "claude-code" else opencode_events
        events = extract(rows, args.from_record, last, required)
        skills = []
        for name in sorted(required):
            found = [event for event in events if event["skill"] == name]
            states = {event["state"] for event in found}
            # A later failure does not erase historical success; report all occurrences.
            state = next((s for s in ("INVOKED", "LOAD_OBSERVED", "FAILED") if s in states), "UNVERIFIED")
            skills.append({"skill": name, "state": state, "events": found})
        complete = all(skill["state"] == "INVOKED" for skill in skills)
        print(json.dumps({
            "agent": args.agent, "format": "assistant-user-jsonl" if args.agent == "claude-code" else "opencode-messages",
            "trace_sha256": hashlib.sha256(raw).hexdigest(),
            "range": [args.from_record, last], "skills": skills,
            "all_invocations_observed": complete,
            "contract_execution": "UNVERIFIED", "origin_and_release": "UNVERIFIED",
            "limit": "Trace fornecido não autenticado; agent seleciona formato, não identidade do runtime. Não comprova contrato, origem, aprovação, cobertura de subagentes nem ordem de escrita fora do intervalo."
        }, ensure_ascii=False, indent=2))
        return 0 if complete else 1
    except (OSError, UnicodeError, ValueError, TypeError):
        # Never echo paths, trace text, tool inputs or parser payloads.
        print(json.dumps({"status": "UNVERIFIED", "error": "Trace, formato ou intervalo inválido/inacessível."}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
