"""Keep the catalogue, review crosswalk and per-variant evidence linked."""

import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "docs/spec/acceptance.md"
CROSSWALK = ROOT / "docs/acceptance-traceability.md"
LEDGER = ROOT / "tests/acceptance/results.csv"
CASES = [
    f"{wave}{i:02}"
    for wave, count in (("A", 22), ("B", 20), ("C", 8), ("D", 12))
    for i in range(1, count + 1)
]


def test_all_approved_cases_and_review_findings_are_traceable():
    anchors = re.findall(r'<a id="([a-d]\d{2})"></a>\*\*([A-D]\d{2}) ', CATALOGUE.read_text())
    assert anchors == [(case.lower(), case) for case in CASES]
    rows = re.findall(r"^\| ([FP]\d+) \| (.+)$", CROSSWALK.read_text(), re.M)
    assert [item for item, _ in rows] == [
        f"{prefix}{i:0{width}}" for prefix, count, width in (("F", 32, 1), ("P", 18, 2))
        for i in range(1, count + 1)
    ]
    for finding, text in rows:
        cases = re.findall(r"\[([A-D]\d{2})\]\(spec/acceptance.md#([a-d]\d{2})\)", text)
        assert cases and all(case in CASES and case.lower() == anchor for case, anchor in cases), finding


def test_variant_records_identify_build_observations_and_evidence():
    with LEDGER.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        assert reader.fieldnames == (
            "case_id variant role event host host_version os policy commit artifact_version date "
            "evidence_tier control user_feedback tool_invocations consumer_observation result evidence"
        ).split()
        for line, row in enumerate(reader, start=2):
            assert None not in row and all(row.values()), line
            assert row["case_id"] in CASES, line
            assert row["result"] in {"pass", "fail", "inconclusive"}, line
            assert row["evidence_tier"] in {"docs", "capture", "contract", "installed", "operations"}, line
            assert re.fullmatch("[0-9a-f]{40}", row["commit"]), line
            date.fromisoformat(row["date"])
            path = row["evidence"].partition("#")[0]
            assert path.startswith("https://") or (LEDGER.parent / path).is_file(), line
            if row["evidence_tier"] == "installed" and row["result"] == "pass":
                assert row["host_version"] not in {"n/a", "unobserved"}, line
                assert row["control"] == "pass", line
