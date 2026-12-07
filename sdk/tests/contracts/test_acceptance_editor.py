"""A12/A13 and the B16 wire contract, through the command an editor launches."""

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from guardtrellis import protocol
from guardtrellis.guard import capped_findings


def request(text, profile="privacy"):
    return json.dumps(
        {
            "text": text,
            "stage": "input",
            "profile": profile,
            "formattedPhones": False,
            "connectionStrings": False,
            "stripeKeys": False,
            "literals": [],
        },
        ensure_ascii=False,
    ).encode()


def check_packet(packet):
    process = subprocess.run(
        [sys.executable, "-m", "guardtrellis", "check", "--protocol", "1"],
        input=packet,
        capture_output=True,
        timeout=30,
    )
    assert process.returncode == 0 and process.stderr == b""
    return json.loads(process.stdout)


@pytest.fixture(scope="module")
def response_schema():
    path = Path(__file__).resolve().parents[3] / "docs/spec/protocol-v1.schema.json"
    if not path.is_file() and not os.environ.get("GT_REQUIRE_SPEC"):
        pytest.skip("Needs the platform editor schema")
    schema = json.loads(path.read_text(encoding="utf-8"))
    return Draft202012Validator({**schema, "$ref": "#/$defs/response"})


@pytest.mark.parametrize("count", [255, 256, 257])
def test_a12_finding_limit_withholds_only_the_overflowing_draft(count):
    email = "reviewer@example.org"
    text = "begin " + " ".join([email] * count) + " end"
    response = check_packet(request(text))
    if count == 257:
        assert response["action"] == "error" and "text" not in response
        assert response["findings"] == [{"code": "finding_limit_exceeded", "start": 0, "end": 0}]
        assert email not in json.dumps(response)
    else:
        assert response["action"] == "redact"
        assert response["text"] == "begin " + " ".join(["[PII]"] * count) + " end"
        assert len(response["findings"]) == count


@pytest.mark.parametrize(
    ("piece", "count", "suffix", "within_limit"),
    [
        ("a", 99_999, "", True),
        ("a", 100_000, "", True),
        ("a", 100_001, "", False),
        ("🌿", 99_999, "苗", True),  # 399,999 UTF-8 bytes
        ("🌿", 100_000, "", True),  # 400,000 bytes
        ("🌿", 100_000, "a", False),  # 400,001 bytes and 100,001 characters
    ],
)
def test_a13_editor_text_boundaries(piece, count, suffix, within_limit):
    text = piece * count + suffix
    response = check_packet(request(text, "secrets"))
    if within_limit:
        assert response["action"] == "allow" and response["text"] == text
    else:
        assert response["action"] == "error" and "text" not in response
        assert response["findings"] == [{"code": "text_limit_exceeded", "start": 0, "end": 0}]


def test_a13_oversized_wire_packet_has_a_safe_explanation():
    response = check_packet(b" " * 3_000_001)
    assert response["action"] == "error" and "text" not in response
    assert response["findings"] == [{"code": "packet_limit_exceeded", "start": 0, "end": 0}]


def test_a13_editor_offsets_and_b16_delivered_draft(response_schema):
    response = check_packet(request("🌿 reviewer@example.org done"))
    assert response["action"] == "redact" and response["text"] == "🌿 [PII] done"
    assert response["findings"] == [{"code": "pii_email", "start": 3, "end": 23}]
    # An older consumer of the same wire format must preserve a future code and decision.
    response["findings"][0]["code"] = "future_contact"
    response_schema.validate(response)
    parsed = protocol.parse_response(json.dumps(response))
    assert parsed.action == "redact" and parsed.text == "🌿 [PII] done"
    assert parsed.findings == (protocol.ResponseFinding("future_contact", 3, 23),)


def test_a12_even_a_capped_warning_cannot_supply_a_draft():
    # A caller may have enabled the hook engine's capped collector in this context.
    with capped_findings():
        response = json.loads(protocol.handle(request("x\u200b" * 257, "audit")))
    assert response["action"] == "error" and "text" not in response
    assert len(response["findings"]) == 256
    assert response["findings"][-1] == {"code": "over_cap", "start": 0, "end": 0}


def test_b16_partial_scan_warning_withholds_draft_at_server():
    # Each distinct, harmless encoded run consumes one slot in the 256-run budget.
    lines = [
        "note: " + base64.b64encode(f"release notes {i:012d}".encode()).decode("ascii")
        for i in range(261)
    ]
    control = check_packet(request(lines[0]))
    assert control["action"] == "allow" and control["text"] == lines[0]
    assert control["findings"] == []
    response = check_packet(request("\n".join(lines)))
    assert response["action"] == "error" and "text" not in response
    assert response["findings"] == [{"code": "coverage_partial_encoded", "start": 0, "end": 0}]


@pytest.mark.parametrize(
    "code",
    [
        "coverage_partial_encoded",
        "over_cap",
        "finding_limit_exceeded",
        "text_limit_exceeded",
        "packet_limit_exceeded",
        "output_limit_exceeded",
        "connection_string_limit_exceeded",
        "stripe_key_limit_exceeded",
        "json_schema_work_limit",
    ],
)
def test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks(code, response_schema):
    response = {
        "version": 1,
        "sdkVersion": "0.2.1",
        "action": "warn",
        "findings": [{"code": code, "start": 0, "end": 0}],
        "text": "unchecked",
    }
    for action in ("allow", "warn", "redact"):
        response["action"] = action
        assert not response_schema.is_valid(response)
        with pytest.raises(protocol.ProtocolError, match="incomplete"):
            protocol.parse_response(json.dumps(response))

    del response["text"]
    for action in ("error", "block"):
        response["action"] = action
        response_schema.validate(response)
        assert protocol.parse_response(json.dumps(response)).text is None


@pytest.mark.parametrize(
    ("action", "fields"),
    [
        ("warn", {}),
        ("block", {"text": None}),
        ("block", {"text": ""}),
        ("warn", {"text": "🌿" * 100_001}),
    ],
    ids=["missing", "null", "empty", "oversize"],
)
def test_b16_schema_and_reader_agree_on_invalid_draft_fields(action, fields, response_schema):
    response = {"version": 1, "sdkVersion": "0.2.1", "action": action, "findings": [], **fields}
    assert not response_schema.is_valid(response)
    with pytest.raises(protocol.ProtocolError):
        protocol.parse_response(json.dumps(response))
