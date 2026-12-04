"""Exercise report status using fresh synthetic results and distinct case mappings."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest


def write_suite(path, *examples):
    suite = ET.Element("testsuite", tests=str(len(examples)))
    for name, result in examples:
        case = ET.SubElement(suite, "testcase", classname="checks", name=name)
        if result == "xfail":
            ET.SubElement(case, "skipped", type="pytest.xfail")
        elif result:
            ET.SubElement(case, result).text = "private-assertion-payload"
    ET.ElementTree(suite).write(path)


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    import acceptance_report

    catalogue = tmp_path / "docs/spec/acceptance.md"
    catalogue.parent.mkdir(parents=True)
    catalogue.write_text(
        '<a id="a01"></a>**A01 · Module**\n<a id="a02"></a>**A02 · Function**\n'
        '<a id="a03"></a>**A03 · Build**\n<a id="b01"></a>**B01 · App**\n'
    )
    out = tmp_path / "run results"
    out.mkdir()
    monkeypatch.setattr(acceptance_report, "COVERAGE", {
        "A01": ("sdk:checks",),
        "A02": ("sdk:checks::test_one",),
        "A03": ("step:build",),
    })
    monkeypatch.setattr(acceptance_report, "FOLLOW_UP", {"B01": "Open Claude Code."})
    monkeypatch.setattr(acceptance_report, "APP_CASES", {"B01"})
    trials = {}
    monkeypatch.setattr(acceptance_report, "current_installed_trials", lambda *_: trials)
    monkeypatch.setattr(acceptance_report, "installed_trials_section", lambda *_: "## Recorded app trials")
    write_suite(out / "sdk.xml", ("test_one", ""), ("test_other", ""))
    write_suite(out / "platform.xml", ("test_independent", ""))
    steps = {key: ("passed", "command ran") for key in acceptance_report.STEP_LABELS}

    def render():
        ok = acceptance_report.write_report(tmp_path, out, steps, "abc123", True)
        return ok, (out / "report.md").read_text()

    return out, steps, trials, render


def case_row(report, case):
    return next(line for line in report.splitlines() if line.startswith(f"| [{case} ·"))


def test_pass_with_manual_journey_open(run):
    _, _, _, render = run
    ok, report = render()
    assert ok
    assert "| 3 | 0 | 0 | 1 |" in report
    assert "../docs/spec/acceptance.md#a01" in case_row(report, "A01")
    assert "**Passed** · 2 passed" in case_row(report, "A01")
    assert "**No local check** | **Actual app** · Open Claude Code." in case_row(report, "B01")


def test_skipped_parameter_and_xfail_do_not_verify_a_case(run):
    out, _, _, render = run
    write_suite(out / "sdk.xml", ("test_one[1]", ""), ("test_one[2]", "xfail"), ("test_other", "skipped"))
    ok, report = render()
    assert ok  # Expected skips leave case evidence incomplete even when the commands succeed.
    assert "**Incomplete** · 1 passed, 1 skipped, 1 xfail" in case_row(report, "A01")
    assert "**Incomplete** · 1 passed, 1 xfail" in case_row(report, "A02")


@pytest.mark.parametrize("outcome", ["failure", "error"])
def test_failed_case_is_attributed_and_payload_stays_out_of_report(run, outcome):
    out, steps, _, render = run
    steps["sdk"] = ("failed", "1")
    write_suite(out / "sdk.xml", ("test_one", ""), ("test_other[private-parameter]", outcome))
    ok, report = render()
    assert not ok
    assert "Failed local cases: A01." in report
    assert "checks::test_other" in report and "private-" not in report
    assert "**Failed** · 1 failed, 1 passed" in case_row(report, "A01")
    assert "**Passed**" in case_row(report, "A02")


def test_unmapped_failed_test_remains_a_suite_failure(run):
    out, steps, _, render = run
    write_suite(out / "platform.xml", ("test_unmapped", "error"))
    steps["platform"] = ("failed", "1")
    ok, report = render()
    assert not ok
    assert "Failed local cases: none." in report
    assert "Platform tests | Failed" in report and "checks::test_unmapped" in report


@pytest.mark.parametrize("xml", [
    None, "<invalid", '<testsuite tests="0"/>',
    '<testsuite tests="2"><testcase classname="checks" name="test_one"/></testsuite>',
    '<testsuite tests="1" failures="1"><testcase classname="checks" name="test_one"/></testsuite>',
])
def test_incomplete_suite_never_verifies_mapped_cases(run, xml):
    out, _, _, render = run
    if xml is None:
        (out / "sdk.xml").unlink()
    else:
        (out / "sdk.xml").write_text(xml)
    ok, report = render()
    assert not ok
    assert "**Incomplete**" in case_row(report, "A02")
    assert "**Passed**" in case_row(report, "A03")


def test_interrupted_command_with_well_formed_partial_results(run):
    out, steps, _, render = run
    steps["sdk"] = ("incomplete", "Pytest exited 2")
    write_suite(out / "sdk.xml", ("test_one", ""), ("test_other", "error"))
    ok, report = render()
    assert not ok
    assert "**Failed**" in case_row(report, "A01")
    assert "**Incomplete**" in case_row(report, "A02")
    assert "SDK tests | Incomplete" in report


def test_missing_mapped_function_is_actionable(run):
    out, _, _, render = run
    write_suite(out / "sdk.xml", ("test_other", ""))
    ok, report = render()
    assert not ok
    assert "**Incomplete** · missing mapped check" in case_row(report, "A02")
    assert "A02 has no result for `sdk:checks::test_one`" in report


def test_installed_failure_is_visible_beside_local_results(run):
    _, _, trials, render = run
    trials["B01"] = [{"result": "pass"}, {"result": "fail"}]
    ok, report = render()
    assert not ok
    assert "Failed recorded app cases on this revision: B01." in report
    assert "1 fail, 1 pass" in case_row(report, "B01")
    assert "cases without current evidence (0)" in report
    assert "cases with recorded variants to review (1)** · B01" in report
    assert "Failed local cases: none." in report
