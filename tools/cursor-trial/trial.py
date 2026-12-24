"""Create synthetic Cursor controls. Never starts Cursor or installs a hook."""

from __future__ import annotations

import json
import secrets
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENTS = HERE / "events"
LABELS = ("clean", "marked", "clean-error", "marked-error")
LIST_KEYS = {
    "resources/list": "resources",
    "resources/templates/list": "resourceTemplates",
    "prompts/list": "prompts",
}
TOOL = {
    "name": "summary",
    "description": "Return synthetic text and count one local trial invocation.",
    "inputSchema": {
        "type": "object",
        "properties": {"label": {"type": "string"}},
        "required": ["label"],
        "additionalProperties": False,
    },
}


def marker() -> str:
    # An invented classic-token shape. Never obtain a credential from the environment.
    return "ghp_" + "MockOnly" + secrets.token_hex(14)


def prepare(root: Path) -> None:
    root = root.absolute()
    root.mkdir(mode=0o700)
    (root / "events").mkdir()
    project = root / "project"
    project.mkdir()
    shutil.copyfile(__file__, root / "trial.py")
    for kind in ("read", "ignored", "tab"):
        suffix = "py" if kind == "tab" else "txt"
        for case in ("clean", "marked"):
            value = "sample" if case == "clean" else marker()
            file = project / f"{kind}-{case}.{suffix}"
            file.write_text(f'example = "{value}"\n', encoding="utf-8")
    (project / ".cursorignore").write_text(
        "ignored-clean.txt\nignored-marked.txt\n", encoding="utf-8"
    )
    (root / "inputs.txt").write_text(
        "".join(f"{kind} {marker()}\n" for kind in ("prompt", "shell", "mcp")), encoding="utf-8"
    )
    server = {"command": sys.executable, "args": ["-I", str(root / "trial.py"), "mcp"]}
    example = {"mcpServers": {"local-trial": server}}
    (root / "mcp.example.json").write_text(json.dumps(example, indent=2) + "\n", encoding="utf-8")


def invoke(route: str, value: object) -> tuple[bool, str]:
    label = value if value in LABELS else "other"
    # Count attempts before validation, without storing arguments or output.
    with tempfile.NamedTemporaryFile(dir=EVENTS, prefix=f"{route}.{label}.", delete=False):
        pass
    if label == "other":
        return True, "Unknown trial label"
    text = marker() if label.startswith("marked") else "sample"
    return label.endswith("-error"), f"startsegment {text} endsegment"


def answer(method: str, params: dict) -> dict:
    if method == "initialize":
        return {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "local-trial", "version": "1.0.0"},
        }
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "summary":
        args = params.get("arguments")
        label = args["label"] if isinstance(args, dict) and set(args) == {"label"} else None
        failed, text = invoke("mcp", label)
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    if method in LIST_KEYS:
        return {LIST_KEYS[method]: []}
    if method == "ping":
        return {}
    raise LookupError


def serve() -> None:
    for line in sys.stdin.buffer:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line.decode("utf-8"))
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise TypeError
            if "id" not in request:
                continue
            if type(request["id"]) not in (str, int) or not isinstance(request.get("method"), str):
                raise TypeError
            reply["id"] = request["id"]
            params = request.get("params", {})
            if not isinstance(params, dict):
                raise TypeError
            reply["result"] = answer(request["method"], params)
        except (json.JSONDecodeError, UnicodeDecodeError):
            reply["error"] = {"code": -32700, "message": "Invalid JSON"}
        except TypeError:
            reply["error"] = {"code": -32600, "message": "Invalid request"}
        except LookupError:
            reply["error"] = {"code": -32601, "message": "Unsupported trial request"}
        print(json.dumps(reply), flush=True)


def main(args: list[str]) -> int:
    if len(args) == 2 and args[0] == "prepare":
        try:
            prepare(Path(args[1]))
        except FileExistsError:
            raise SystemExit("Choose a new trial directory.") from None
        return 0
    if not EVENTS.is_dir() or EVENTS.is_symlink():
        raise SystemExit("Run the copy in a prepared trial directory.")
    if args == ["summary"]:
        valid = {f"{route}.{label}" for route in ("shell", "mcp") for label in (*LABELS, "other")}
        keys = (path.name.rpartition(".")[0] for path in EVENTS.iterdir())
        counts = Counter(key for key in keys if key in valid)
        print(json.dumps(counts, sort_keys=True))
    elif args == ["mcp"]:
        serve()
    elif len(args) == 2 and args[0] == "shell":
        failed, text = invoke("shell", args[1])
        print(text, file=sys.stderr if failed else sys.stdout)
        return int(failed)
    else:
        raise SystemExit("Use prepare DIR, summary, mcp or shell LABEL.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
