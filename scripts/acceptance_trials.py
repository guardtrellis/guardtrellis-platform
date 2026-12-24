"""Read dated installed-app observations for the source tree under test."""

from __future__ import annotations

import csv
import html
import re
import subprocess
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

LEDGER = "tests/acceptance/results.csv"
# Recording an observation in the ledger and retaining its evidence do not change the build.
SOURCE_PATHS = ["--", ".", f":(exclude){LEDGER}", ":(exclude)tests/acceptance/runs/**"]
DIMENSIONS = (
    "case_id",
    "variant",
    "role",
    "host",
    "host_version",
    "event",
    "os",
    "policy",
    "artifact_version",
)


def catalogue_sources(root: Path, revision: str) -> tuple[str, str] | None:
    """Resolve the product and runner from an add-only run-pr148-acceptance.sh overlay."""
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        return None
    info = subprocess.run(
        ["git", "show", "-s", "--format=%P%n%s", revision],
        cwd=root, capture_output=True, check=False,
    )
    # A single parent and a matching subject are necessary but never sufficient.
    match = re.fullmatch(
        rb"([0-9a-f]{40})\nRun catalogue ([0-9a-f]{40}) against product \1\n", info.stdout
    )
    if info.returncode or not match:
        return None
    product, runner = (value.decode("ascii") for value in match.groups())
    changes = subprocess.run(
        ["git", "diff", "--no-renames", "--name-status", "-z", product, revision],
        cwd=root, capture_output=True, check=False,
    )
    if changes.returncode or not changes.stdout.endswith(b"\0"):
        return None
    entries = changes.stdout[:-1].split(b"\0")
    if len(entries) % 2 or LEDGER.encode() not in entries[1::2]:
        return None
    for status, path in zip(entries[::2], entries[1::2]):
        if status != b"A" or not re.fullmatch(
            rb"scripts/acceptance[^/]*\.py|(?:tests/platform|sdk/tests/contracts)/test_acceptance[^/]*\.py"
            rb"|tests/acceptance/.+|docs/(?:spec/acceptance|acceptance-traceability)\.md", path
        ):
            return None
    return product, runner


def current_installed_trials(
    root: Path, revision: str, dirty: bool
) -> dict[str, list[dict[str, str]]]:
    rows = []
    today = datetime.now(timezone.utc).date()
    with (root / LEDGER).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["evidence_tier"] != "installed":
                continue
            if row["result"] not in {"pass", "fail", "inconclusive"}:
                raise ValueError("Invalid installed trial result")
            if row["result"] == "pass":
                if row["control"] != "pass" or any(
                    row[field].strip().lower() in {"", "n/a", "unknown", "unobserved"}
                    for field in ("host", "host_version", "os")
                ):
                    raise ValueError(
                        "Installed pass requires a working control and named environment"
                    )
            receipt = row["evidence"].partition("#")[0]
            if (
                not receipt.startswith("https://")
                and not ((root / LEDGER).parent / receipt).is_file()
            ):
                raise ValueError("Installed trial is missing its evidence")
            age = (today - date.fromisoformat(row["date"])).days
            if 0 <= age < 30 and re.fullmatch(r"[0-9a-f]{40}", row["commit"]):
                rows.append(row)

    if not rows or not re.fullmatch(r"[0-9a-f]{40}", revision):
        return {}

    if dirty:
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard", *SOURCE_PATHS],
            cwd=root,
            capture_output=True,
            check=False,
        )
        if untracked.returncode or untracked.stdout:
            return {}

    overlay = catalogue_sources(root, revision)
    same_source = {}
    latest = {}
    for row in rows:
        commit = row["commit"]
        if commit not in same_source:
            # Compare a trial on the exact product to its validated overlay. Keep
            # the normal dirty-tree check, including local changes to the runner.
            baseline = revision if overlay and commit == overlay[0] else commit
            same_source[commit] = (baseline == revision and not dirty) or subprocess.run(
                ["git", "diff", "--quiet", baseline, *SOURCE_PATHS],
                cwd=root,
                capture_output=True,
                check=False,
            ).returncode == 0
        if not same_source[commit]:
            continue
        key = tuple(row[field] for field in DIMENSIONS)
        if key not in latest or latest[key]["date"] <= row["date"]:
            latest[key] = row

    by_case = defaultdict(list)
    for row in latest.values():
        by_case[row["case_id"]].append(row)
    return dict(by_case)


def _cell(value: str) -> str:
    return (
        html.escape(" ".join(value.split()))
        .replace("|", r"\|")
        .replace("[", r"\[")
        .replace("]", r"\]")
    )


def installed_trials_section(
    root: Path, trials: dict[str, list[dict[str, str]]]
) -> str:
    lines = ["## Recorded app trials", ""]
    if not trials:
        lines.append("No current installed-app observations qualify for this checkout.")
    else:
        lines.extend(
            [
                "| Case | Variant | App and version | OS | Event | Policy | Date | Result |",
                "| --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for case_id, observations in sorted(trials.items()):
            for row in observations:
                values = (
                    case_id,
                    row["variant"],
                    f"{row['host']} {row['host_version']}",
                    row["os"],
                    row["event"],
                    row["policy"],
                    row["date"],
                    row["result"],
                )
                lines.append("| " + " | ".join(map(_cell, values)) + " |")
    lines.extend(
        [
            "",
            "Each result covers the recorded variant and environment. The runner reads "
            "installed observations less than 30 days old for matching source. Ledger-only "
            "and retained-evidence updates preserve that match. See the catalogue for the "
            "remaining variants required by each app case.",
        ]
    )
    return "\n".join(lines)
