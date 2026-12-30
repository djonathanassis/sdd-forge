#!/usr/bin/env python3
"""Claude Code PreToolUse -> check-execution.py guard. Only translates: the rules live in the verifier."""
import json
import os
from pathlib import Path
import subprocess
import sys

CHECKER = Path(__file__).resolve().parents[1] / "skills/sdd-implement/scripts/check-execution.py"


def operation(event):
    tool, data = event["tool_name"], event["tool_input"]
    if tool == "Write":
        return {"op": "write", "path": data["file_path"], "content": data["content"]}
    if tool == "Edit":
        return {"op": "edit", "path": data["file_path"], "old": data["old_string"], "new": data["new_string"],
                "all": data.get("replace_all", False)}
    if tool == "NotebookEdit":
        return {"op": "write", "path": data["notebook_path"], "content": ""}
    raise ValueError(f"ferramenta não reconhecida: {tool}")


def main():
    if os.environ.get("SDD_GUARD") == "off":
        return 0
    try:
        event = json.load(sys.stdin)
        request = {"root": os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"], "cwd": event["cwd"],
                   "config": [".claude", ".mcp.json"], "operations": [operation(event)]}
        result = subprocess.run([sys.executable, "-B", str(CHECKER), "guard"], input=json.dumps(request),
                                capture_output=True, text=True, encoding="utf-8", timeout=25)
        if result.returncode == 0:
            return 0
        print(result.stdout + result.stderr, file=sys.stderr)
    except Exception as exc:  # any other exit code would let the edit through
        print(f"SDD guard não avaliou a edição ({exc!r}); para desligar, a pessoa inicia a sessão com SDD_GUARD=off.",
              file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
