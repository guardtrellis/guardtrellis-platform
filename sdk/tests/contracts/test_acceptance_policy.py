"""Independent product expectations for SDK policy decisions and deliverable text."""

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
