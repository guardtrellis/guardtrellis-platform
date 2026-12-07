"""Independent C07, D03 and D12 checks on the repository's release gate."""

import datetime as dt

import pytest

from test_scripts import TODAY, baseline as baseline, rs, thresholds as thresholds, write_evidence


@pytest.fixture
def release_evidence(thresholds, tmp_path):
    """A candidate with independent passing evidence in all nine dimensions."""
    host_results = dict.fromkeys(rs.ENFORCEMENT_CHANNELS, "verified")
    metrics = {
        "code_quality": {"tests_failed": 0, "tests_passed": 10, "typecheck_ok": True, "lint_ok": True, "mutation_score": 1.0},
        "detection": {
            "secret_formats_caught_default": 2, "secret_formats_total": 2,
            "disguises_caught_default": 2, "disguises_total": 2,
            "pii_cases_caught_default": 2, "pii_cases_total": 2, "benign_false_positives": 0,
            "real_file_blocking_per_100k_lines": 0,
        },
        "enforcement": {"matrix": {host: dict(host_results) for host in thresholds["enforcement"]["hosts"]}},
        "robustness": {"hosts_fail_closed": 4, "hosts_total": 4, "large_input_ok": True, "fuzz_ok": True, "property_tests_ok": True},
        "platform": {"cells_green": 3, "cells_required": 3},
        "install": {"install_to_block_seconds": {"linux": 120, "macos": 180, "windows": 240}, "no_python_required": True},
        "release_security": dict.fromkeys(rs.RELEASE_CHECKS, True),
        "docs": {"quickstarts_tested": 4, "hosts_supported": 4, "security_model_page": True},
        "distribution": {"channels_published": 5, "channels_planned": 5},
    }
    for dimension, sample in metrics.items():
        write_evidence(tmp_path, dimension, sample)
    return metrics


@pytest.mark.parametrize(("days", "passed"), [(29, True), (30, False), (31, False)])
def test_c07_verified_host_evidence_expires_on_day_30(
    thresholds, baseline, tmp_path, release_evidence, days, passed
):
    measured_on = (TODAY - dt.timedelta(days=days)).isoformat()
    write_evidence(tmp_path, "enforcement", release_evidence["enforcement"], measured_on)
    result = rs.check_gate(rs.compute(thresholds, baseline, tmp_path, TODAY), thresholds, 3)
    assert result.gate_passed is passed
    assert all(failure.startswith("enforcement:") for failure in result.gate_failures)


def test_c07_contract_evidence_keeps_its_existing_window_at_the_boundary(
    thresholds, baseline, tmp_path, release_evidence
):
    measured_on = (TODAY - dt.timedelta(days=30)).isoformat()
    matrix = {host: dict.fromkeys(rs.ENFORCEMENT_CHANNELS, "contract-tested")
              for host in thresholds["enforcement"]["hosts"]}
    matrix["codex"]["prompt"] = "verified"
    write_evidence(tmp_path, "enforcement", {"matrix": matrix}, measured_on)
    result = rs.check_gate(rs.compute(thresholds, baseline, tmp_path, TODAY), thresholds, 2)
    assert result.gate_passed
    enforcement = next(d for d in result.dimensions if d.name == "enforcement")
    assert enforcement.score == pytest.approx(round(6 * 15 / 16, 2))


@pytest.mark.parametrize("platform", ["linux", "macos", "windows"])
@pytest.mark.parametrize(("seconds", "passed"), [(299.9, True), (300, False), (301, False), (None, False)])
def test_d03_d12_release_requires_each_install_under_five_minutes(
    thresholds, baseline, tmp_path, release_evidence, platform, seconds, passed
):
    install = release_evidence["install"]
    measured = install["install_to_block_seconds"]
    if seconds is None:
        del measured[platform]
    else:
        measured[platform] = seconds
    write_evidence(tmp_path, "install", install)
    report = rs.compute(thresholds, baseline, tmp_path, TODAY)
    # Two quick OSes and a Python-free install earn enough points to pass the aggregate.
    # A single slow/missing OS still blocks the candidate in Wave 4 and only in Wave 4.
    assert report.total >= thresholds["gates"]["wave4"]["min_total"]
    assert next(d.score for d in report.dimensions if d.name == "install") >= 7
    assert rs.check_gate(report, thresholds, 3).gate_passed
    result = rs.check_gate(report, thresholds, 4)
    assert result.gate_passed is passed
    if passed:
        assert result.gate_failures == []
        return

    failure, = result.gate_failures
    category, _, reason = failure.partition(":")
    assert category == "install" and platform in reason.split()
    assert "block" in reason
    if seconds is None:
        assert any(phrase in reason for phrase in ("no recorded", "missing", "requires a measured"))
    else:
        assert "under 300" in reason
