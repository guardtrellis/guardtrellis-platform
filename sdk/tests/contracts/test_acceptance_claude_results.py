"""B03/B04 decision evidence. An installed-host trial must separately inspect the model request."""

import json

from guardtrellis.engine import decide


def test_b03_successful_tool_output_masks_every_marker_and_preserves_context():
    event = {"policy": "agent-default", "host": "claude-code", "event": "PostToolUse"}
    clean = "Beginning\nnormal output\nEnd"
    assert decide(clean, **event).text == clean

    marker = "ghp_" + "aB34" * 9
    report = decide(f"Beginning\n{marker}\nnormal output\n{marker}\nEnd", **event)
    assert report.wanted == report.action == "redact"
    assert report.text == "Beginning\n[SECRET]\nnormal output\n[SECRET]\nEnd"
    assert marker not in json.dumps(report.diagnostics())


def test_b04_failed_tool_error_warns_and_preserves_original_error():
    event = {"policy": "agent-default", "host": "claude-code", "event": "PostToolUseFailure"}
    clean = "Exit code 1\nFile missing"
    assert decide(clean, **event).text == clean

    marker = "ghp_" + "cD56" * 9
    original_error = f"Exit code 1\n{marker}\nFile missing"
    report = decide(original_error, **event)
    assert report.wanted == "redact"
    assert report.action == "warn"
    assert report.text == original_error
    assert marker not in json.dumps(report.diagnostics())
