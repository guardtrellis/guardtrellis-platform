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


READ_PROBE = PREPARE.with_name("read_probe.py")


@pytest.fixture
def probe(tmp_path):
    if sys.platform == "win32":
        pytest.skip("POSIX-only diagnostic")
    root = tmp_path / "direct read"
    run(READ_PROBE, "prepare", root)
    return root / "read_probe.py"


def test_probe_starts_disconnected_and_denies_only_the_middle_direct_read(probe):
    root = probe.parent
    assert not (root / "project/.cursor/hooks.json").exists()
    assert run(READ_PROBE, "prepare", root, ok=False).returncode == 2
    commands = json.loads((root / "hooks.example.json").read_text())["hooks"]
    assert set(commands) == {"preToolUse", "beforeReadFile", "postToolUse", "postToolUseFailure"}
    for name in ("violet.txt", "amber.txt", "silver.txt"):
        denied = name == "amber.txt"
        path = str(root / "project" / name)
        request = {"tool_name": "Read", "tool_input": {"file_path": path}, "extra": "sensitive"}
        pre = run(probe, "event", "preToolUse", data=json.dumps(request))
        assert json.loads(pre.stdout)["permission"] == ("deny" if denied else "allow")
        if denied:
            request["failure_type"] = "permission_denied"
            run(probe, "event", "postToolUseFailure", data=json.dumps(request))
        else:
            read = {"file_path": path, "content": "sensitive"}
            run(probe, "event", "beforeReadFile", data=json.dumps(read))
            run(probe, "event", "postToolUse", data=json.dumps(request))
    report = run(probe, "summary").stdout
    assert all(s not in report for s in (str(root), "sensitive", "tool_input"))
    rows = list(map(json.loads, report.splitlines()))[:-1]
    assert len(rows) == 8
    amber = [row for row in rows if row["fixture"] == "amber.txt"]
    assert {row["event"] for row in amber} == {"preToolUse", "postToolUseFailure"}
    assert sum(row["permission_denied"] for row in amber) == 1
    assert {row["decision"] for row in amber} == {"deny", "observe"}


def test_probe_never_records_unrecognized_inputs_or_touches_link_targets(probe):
    outside = probe.parent / "outside"
    outside.write_text("sensitive")
    stamp = outside.stat().st_atime_ns
    path = probe.parent / "project/amber.txt"
    path.rename(probe.parent / "original")
    path.symlink_to(outside)
    for kind, value in (("Read", "amber.txt"), ("Shell", "violet.txt"), ("Read", str(outside))):
        request = {"tool_name": kind, "tool_input": {"file_path": value}}
        result = run(probe, "event", "preToolUse", data=json.dumps(request))
        assert json.loads(result.stdout)["permission"] == "deny"
    report = run(probe, "summary").stdout
    assert "sensitive" not in report and "outside" not in report and "Shell" not in report
    assert json.loads(report.splitlines()[-1])["amber.txt"] == "unavailable"
    assert outside.stat().st_atime_ns == stamp


def test_probe_refuses_bad_records_and_unexpected_input(probe):
    for invalid in ("[1]", "sensitive", "{}" + " " * 2_000_000):
        failed = run(probe, "event", "preToolUse", data=invalid, ok=False)
        assert failed.returncode == 2 and "sensitive" not in failed.stdout + failed.stderr
    assert not list((probe.parent / "records").iterdir())
    file = probe.parent / "records" / ("a" * 24 + ".json")
    file.write_text('{"event":"sensitive"}')
    failed = run(probe, "summary", ok=False)
    assert failed.returncode == 2 and "sensitive" not in failed.stdout + failed.stderr


def test_capture_is_sanitized_and_preserves_tool_specific_output_shapes():
    folder = PREPARE.parents[2] / "tests/acceptance/runs/2026-12-23-cursor"
    captures = sorted(folder.glob("captured-3.34.8-*.json"))
    assert len(captures) == 9
    events, outputs = set(), {}
    for file in captures:
        text = file.read_text()
        assert not any(s in text for s in ("@", "/Users/", "/private/", "/tmp/", "ghp_"))
        record = json.loads(text)
        assert record["host"] == "cursor"
        assert record["captured_from"] == {
            "method": "capture", "host_version": "3.34.8", "os": "darwin-arm64",
            "captured_on": "2026-12-23", "truncated": False,
        }
        payload = record["payload"]
        assert payload.get("user_email") is None and payload.get("transcript_path") is None
        assert payload["workspace_roots"] == ["/home/user/my-project"]
        assert payload["cursor_version"] == "3.34.8"
        for field in ("conversation_id", "generation_id", "session_id", "tool_use_id"):
            if field in payload:
                assert payload[field] == field + "-1"
        event = payload["hook_event_name"]
        events.add(event)
        if event == "beforeMCPExecution":
            assert json.loads(payload["tool_input"]) == {"label": "clean"}
        if event == "postToolUse":
            assert isinstance(payload["tool_input"], dict)
            outputs[payload["tool_name"]] = json.loads(payload["tool_output"])
        expected = "postToolUse:mcp" if payload.get("tool_name") == "MCP:summary" else event
        assert record["event"] == expected
    assert events == {
        "beforeSubmitPrompt", "beforeShellExecution", "beforeMCPExecution",
        "beforeReadFile", "beforeTabFileRead", "afterShellExecution", "postToolUse",
    }
    assert set(outputs) == {"Read", "Shell", "MCP:summary"}
    assert outputs["Read"]["file_path"].endswith("/control.txt")
    assert outputs["Shell"]["exitCode"] == 0
    assert outputs["MCP:summary"]["isError"] is False
