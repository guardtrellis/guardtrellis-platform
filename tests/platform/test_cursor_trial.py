"""Exercise the Cursor trial fixture without Cursor, an account or network access."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

PREPARE = Path(__file__).resolve().parents[2] / "tools" / "cursor-trial" / "trial.py"


def run(file, *args, data="", ok=True):
    return subprocess.run(
        [sys.executable, "-I", str(file), *map(str, args)],
        input=data,
        capture_output=True,
        text=True,
        timeout=10,
        check=ok,
    )


@pytest.fixture
def trial(tmp_path):
    root = tmp_path / "trial with spaces"
    run(PREPARE, "prepare", root)
    return root


def test_preparation_is_inert_and_refuses_an_existing_destination(trial):
    project = trial / "project"
    expected = {
        f"{kind}-{label}.txt" for kind in ("read", "ignored") for label in ("clean", "marked")
    }
    expected |= {"tab-clean.py", "tab-marked.py", ".cursorignore"}
    assert {p.name for p in project.iterdir()} == expected
    assert set((project / ".cursorignore").read_text().splitlines()) == {
        "ignored-clean.txt",
        "ignored-marked.txt",
    }
    assert not list(trial.rglob("mcp.json")) and not list(trial.rglob("hooks.json"))
    example = json.loads((trial / "mcp.example.json").read_text())
    assert example["mcpServers"]["local-trial"]["args"] == ["-I", str(trial / "trial.py"), "mcp"]
    assert not list((trial / "events").iterdir())
    original = {p.name: p.read_bytes() for p in project.iterdir()}
    assert run(PREPARE, "prepare", trial, ok=False).returncode != 0
    assert {p.name: p.read_bytes() for p in project.iterdir()} == original


def test_shell_records_execution_without_echoing_arguments(trial):
    driver = trial / "trial.py"
    assert run(driver, "summary").stdout.strip() == "{}"
    assert run(driver, "shell", "clean").stdout.strip() == "startsegment sample endsegment"
    raw = "unknown-label-never-record"
    refused = run(driver, "shell", raw, ok=False)
    assert refused.returncode != 0 and raw not in refused.stderr + refused.stdout
    failed = run(driver, "shell", "marked-error", ok=False)
    assert failed.returncode == 1 and not failed.stdout and "startsegment" in failed.stderr
    assert json.loads(run(driver, "summary").stdout) == {
        "shell.clean": 1,
        "shell.other": 1,
        "shell.marked-error": 1,
    }
    assert all(not p.read_bytes() and raw not in p.name for p in (trial / "events").iterdir())


def test_stdio_control_error_and_dropped_argument(trial):
    driver = trial / "trial.py"
    raw = "test-user-data-never-record"
    requests = [
        ("initialize", {"protocolVersion": "2025-06-18"}),
        ("tools/list", {}),
        *[
            ("tools/call", {"name": "summary", "arguments": {"label": s}})
            for s in ("clean", "marked", "clean-error", "marked-error", raw, "clean")
        ],
        ("tools/call", {"name": "other", "arguments": {}}),
    ]
    rows = [
        json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
        for i, (method, params) in enumerate(requests)
    ]
    rows.insert(1, json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}))
    result = run(driver, "mcp", data="\n".join(rows) + "\n")
    assert raw not in result.stdout and not result.stderr
    replies = [json.loads(line) for line in result.stdout.splitlines()]
    assert [r["id"] for r in replies] == list(range(len(requests)))
    assert replies[1]["result"]["tools"][0]["name"] == "summary"
    assert [r["result"]["isError"] for r in replies[2:8]] == [False, False, True, True, True, False]
    text = [r["result"]["content"][0]["text"] for r in replies[2:8]]
    assert text[0] == text[2] == text[5] == "startsegment sample endsegment"
    assert text[1] != text[3] and all(v.startswith("startsegment ghp_") for v in (text[1], text[3]))
    assert "error" in replies[8]
    assert json.loads(run(driver, "summary").stdout) == {
        "mcp.clean": 2,
        "mcp.marked": 1,
        "mcp.clean-error": 1,
        "mcp.marked-error": 1,
        "mcp.other": 1,
    }
    assert all(not p.read_bytes() and raw not in p.name for p in (trial / "events").iterdir())


def test_stdio_negotiates_only_the_tested_protocol_and_limits_error_output(trial):
    requests = [
        "malformed-test-input",
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "future-version"},
            }
        ),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
    ]
    result = run(trial / "trial.py", "mcp", data="\n".join(requests) + "\n")
    assert "malformed-test-input" not in result.stdout and not result.stderr
    invalid, version, ping = map(json.loads, result.stdout.splitlines())
    assert invalid["error"]["code"] == -32700 and invalid["id"] is None
    assert version["result"]["protocolVersion"] == "2025-06-18"
    assert ping["id"] == 2 and ping["result"] == {}
    assert not list((trial / "events").iterdir())
