"""Independent product expectations for SDK policy decisions and deliverable text."""

import importlib.util

import pytest

from guardtrellis import Guard, PIIScanner
from guardtrellis.engine import decide


@pytest.mark.parametrize(
    ("host", "event", "warning_action", "privacy_action"),
    [
        ("claude-code", "UserPromptSubmit", "warn", "block"),
        ("codex", "UserPromptSubmit", "warn", "block"),
        ("cursor", "beforeSubmitPrompt", "log", "block"),
        ("copilot", "userPromptSubmitted", "log", "log"),
    ],
)
@pytest.mark.parametrize(
    ("policy", "wanted"),
    [("privacy", "block"), ("agent-default", "warn"), ("secrets", "allow"), ("audit", "warn")],
)
def test_a03_email_prompt_delivery(host, event, warning_action, privacy_action, policy, wanted):
    clean = "Please review the morning schedule."
    control = decide(clean, host=host, event=event, policy=policy)
    assert control.action == "allow"
    assert control.text == clean

    address = "catalogue.reader@example.org"
    prompt = f"Please send the morning schedule to {address} tomorrow."
    result = decide(prompt, host=host, event=event, policy=policy)
    expected = {"allow": "allow", "warn": warning_action, "block": privacy_action}[wanted]
    assert result.wanted == wanted
    assert result.action == expected
    assert result.text == (None if expected == "block" else prompt)
    assert result.counts() == ({} if wanted == "allow" else {"pii_email": 1})
    assert address not in repr(result.diagnostics())


@pytest.mark.parametrize("sample", ["0\n" * 7, "0" * 16_382 + "\n"], ids=["short", "full-envelope"])
@pytest.mark.parametrize("complete", [True, False], ids=["complete", "incomplete"])
def test_a10_chunked_result_preserves_the_text_after_a_complete_key(complete, sample):
    # A fabricated fixture whose header is in the first 100k window and footer in the next.
    prefix = " " * 99_959
    delimiter = "－" * 5
    body = f"{delimiter}BEGIN PRIVATE KEY{delimiter}\n{sample}"
    footer = f"{delimiter}END PRIVATE KEY{delimiter}" if complete else ""
    suffix = " Done." if complete else ""
    text = prefix + body + footer + suffix
    result = decide(text, host="claude-code", event="PostToolUse", policy="privacy")
    assert result.action == "redact"
    assert result.text == prefix + "[SECRET]" + suffix
    assert [(f.code, f.start, f.end) for f in result.findings] == [
        ("secret_private_key", len(prefix), len(prefix + body + footer))
    ]


def test_a10_mixed_footer_spelling_preserves_each_completed_envelope():
    header = "-----BEGIN PRIVATE KEY-----\n"
    footer = "-----END PRIVATE KEY-----"
    mixed = header + "0\n" + footer.replace("-", "－")
    ordinary = header + "1\n" + footer
    for text, expected in [
        (mixed, "[SECRET]"),
        (mixed + " Done.", "[SECRET] Done."),
        (mixed + " Done. " + ordinary, "[SECRET] Done. [SECRET]"),
        # No second header confirms two separate blocks. Retain the wider mask.
        (mixed + "\n1\n" + footer + " Done.", "[SECRET] Done."),
    ]:
        result = decide(text, host="claude-code", event="PostToolUse", policy="privacy")
        assert result.action == "redact"
        assert result.text == expected


@pytest.mark.parametrize("count", [255, 256, 257])
def test_a12_findings_at_the_cap_across_sdk_entry_points(count):
    addresses = [f"reader{index}@example.org" for index in range(count)]
    text = "Contacts: " + ", ".join(addresses) + " for review."
    safe = "Contacts: " + ", ".join(["[PII]"] * count) + " for review."

    # A normal PII prompt just warns under agent-default. Overflow itself must cause the block.
    outgoing = decide(text, host="claude-code", event="UserPromptSubmit", policy="agent-default")
    incoming = decide(text, host="claude-code", event="PostToolUse", policy="privacy")
    legacy = Guard(input_scanners=[PIIScanner()]).scan(text)

    if count <= 256:
        assert outgoing.action == "warn" and outgoing.text == text
        assert incoming.action == "redact" and incoming.text == safe
        assert incoming.counts() == outgoing.counts() == {"pii_email": count}
        assert legacy.action == "redact" and legacy.text == safe
    else:
        assert outgoing.action == "block" and outgoing.text is None
        assert incoming.action == "redact"
        assert incoming.counts() == outgoing.counts() == {"pii_email": 256, "over_cap": 1}
        for result in (incoming, outgoing):
            reported = result.findings[:-1]
            assert [text[item.start : item.end] for item in reported] == addresses[:256]
            assert result.findings[-1].code == "over_cap"
        # A single overflowing window includes the whole list, including the unlisted last address.
        assert incoming.text == "[PII]"
        assert legacy.action == "error" and legacy.text is None
        assert [finding.code for finding in legacy.findings] == ["finding_limit_exceeded"]


@pytest.mark.parametrize("count", [255, 256, 257])
def test_a09_a12_partial_coverage_remains_visible_in_a_capped_report(count):
    if importlib.util.find_spec("guardtrellis._secret_formats") is None:
        pytest.skip("Requires WS1.1 detectors")
    from tests.test_detection_review_fixes import _decoys, _token

    formats = importlib.import_module("guardtrellis._secret_formats")

    markers = [_token(seed) for seed in range(count)]
    partial = _decoys(formats.MAX_ENCODED_CANDIDATES + 1)
    text = "\n".join([*markers, partial])
    result = decide(text, host="claude-code", event="PostToolUse", policy="privacy")

    # A position-free partial-coverage note occupies one of the 256 report slots.
    expected = {"coverage_partial_encoded": 1, "secret_github_classic": 255}
    if count > 255:
        expected["over_cap"] = 1
    assert result.counts() == expected
    assert result.action == "redact" and result.text is not None
    assert all(marker not in result.text for marker in markers)
