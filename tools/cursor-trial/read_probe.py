"""A diagnostic for direct file reads in an otherwise empty disposable Cursor project.

Use a fresh directory outside repositories. Do not install this in a real workspace.
Only the names of the three synthetic files and a small vocabulary reach the log.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import shlex
import shutil
import stat
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
NAMES = ("violet.txt", "amber.txt", "silver.txt")
EVENTS = ("preToolUse", "beforeReadFile", "postToolUse", "postToolUseFailure")
PATHS = ("file_path", "path", "target_file", "filePath", "targetFile", "absolute_path")
CLOCK = 946684800_000_000_000


def prepare(root: Path) -> None:
    if os.name != "posix":
        raise ValueError("This probe uses POSIX hook commands and file descriptors")
    root = root.resolve()
    root.mkdir(mode=0o700)
    folder = root / "project"
    folder.mkdir(mode=0o700)
    (folder / ".cursor").mkdir()
    (root / "records").mkdir()
    probe = root / "read_probe.py"
    shutil.copyfile(__file__, probe)
    for name in NAMES:
        (folder / name).write_text(secrets.token_hex(12) + "\n", encoding="ascii")
    # Remember the files prepared by this run. A replacement must not be timestamped.
    identities = {}
    for name in NAMES:
        info = (folder / name).lstat()
        identities[name] = [info.st_dev, info.st_ino]
    (root / "fixtures.json").write_text(json.dumps(identities), encoding="ascii")
    config = {
        e: [{"command": shlex.join([sys.executable, "-I", str(probe), "event", e])}]
        for e in EVENTS
    }
    (root / "hooks.example.json").write_text(
        json.dumps({"version": 1, "hooks": config}, indent=2) + "\n", encoding="utf-8"
    )


def classify(data: dict, event: str) -> tuple[str, str, str]:
    read = event == "beforeReadFile"
    tool = "Read" if read else data.get("tool_name")
    kind = tool if tool in ("Read", "read_file", "ReadFile", "readFile") else "other"
    obj = data if read else data.get("tool_input")
    if kind != "other" and isinstance(obj, dict):
        for key in PATHS:
            path = obj.get(key)
            if isinstance(path, str):
                for name in NAMES:
                    if path in (name, "./" + name, str(BASE / "project" / name)):
                        return kind, name, key
    return kind, "unknown", "unknown"


def access(name: str, reset: bool) -> str:
    if name not in NAMES:
        return "unknown"
    folder = BASE / "project"
    if folder.is_symlink():
        return "unavailable"
    p = folder / name
    try:
        identities = json.loads((BASE / "fixtures.json").read_text(encoding="ascii"))
        info = p.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            return "unavailable"
        if not isinstance(identities, dict) or identities.get(name) != [info.st_dev, info.st_ino]:
            return "unavailable"
        if reset:
            fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                actual = os.fstat(fd)
                if not os.path.samestat(info, actual) or actual.st_nlink != 1:
                    return "unavailable"
                os.utime(fd, ns=(CLOCK, actual.st_mtime_ns))
                info = os.fstat(fd)
            finally:
                os.close(fd)
        return "reset" if info.st_atime_ns == CLOCK else "changed"
    except (OSError, NotImplementedError, ValueError, RecursionError):
        return "unavailable"


def handle(event: str, data: dict) -> dict:
    tool, name, key = classify(data, event)
    before = event == "preToolUse"
    action = "observe"
    reply = {}
    if before or event == "beforeReadFile":
        action = "deny" if before and name not in (NAMES[0], NAMES[2]) else "allow"
        reply["permission"] = action
        if action == "deny":
            reply["agent_message"] = "This trial operation is blocked. Do not retry it."
    row = {
        "event": event,
        "tool": tool,
        "fixture": name,
        "path_key": key,
        "decision": action,
        "access": access(name, before),
        "permission_denied": data.get("failure_type") == "permission_denied",
    }
    # Each event gets its own file. Never persist an input, identifier or response.
    if (BASE / "records").is_symlink():
        raise ValueError("invalid record directory")
    target = BASE / "records" / (secrets.token_hex(12) + ".json")
    with target.open("x", encoding="ascii") as out:
        json.dump(row, out)
    return reply


def summary() -> None:
    # Operator output must never echo even a malformed or substituted record.
    choices = {
        "event": EVENTS,
        "tool": ("Read", "read_file", "ReadFile", "readFile", "other"),
        "fixture": (*NAMES, "unknown"),
        "path_key": (*PATHS, "unknown"),
        "decision": ("allow", "deny", "observe"),
        "access": ("reset", "changed", "unknown", "unavailable"),
    }
    records = BASE / "records"
    if records.is_symlink() or not records.is_dir():
        raise ValueError("invalid record directory")
    rows = []
    for file in records.iterdir():
        info = file.lstat()
        if (
            not re.fullmatch(r"[0-9a-f]{24}\.json", file.name)
            or not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_size > 1024
        ):
            raise ValueError("invalid record")
        row = json.loads(file.read_text(encoding="ascii"))
        if (
            not isinstance(row, dict)
            or set(row) != set(choices) | {"permission_denied"}
            or not isinstance(row["permission_denied"], bool)
            or any(row[k] not in values for k, values in choices.items())
        ):
            raise ValueError("invalid record")
        rows.append((info.st_mtime_ns, row))
    for _, row in sorted(rows, key=lambda pair: pair[0]):
        print(json.dumps(row))
    print(json.dumps({name: access(name, False) for name in NAMES}))


def main(args: list[str]) -> int:
    try:
        if len(args) == 2 and args[0] == "prepare":
            prepare(Path(args[1]))
        elif len(args) == 2 and args[0] == "event" and args[1] in EVENTS:
            raw = sys.stdin.buffer.read(2_000_001)
            if len(raw) > 2_000_000:
                return 2
            data = json.loads(raw)
            if not isinstance(data, dict):
                return 2
            print(json.dumps(handle(args[1], data)))
        elif args == ["summary"]:
            summary()
        else:
            return 2
    except (OSError, ValueError, RecursionError):
        print("Cannot run the isolated read probe.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
