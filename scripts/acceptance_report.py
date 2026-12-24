"""Report per-case evidence from one local run of the GuardTrellis acceptance checks."""

from __future__ import annotations

import csv
import os
import platform
import re
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from acceptance_cases import APP_CASES, COVERAGE, FOLLOW_UP
from acceptance_trials import (
    catalogue_sources,
    current_installed_trials,
    installed_trials_section,
)

STEP_LABELS = {
    "setup": "Locked environment",
    "sdk": "SDK tests",
    "platform": "Platform tests",
    "corpus": "Pinned detection corpus",
    "build": "Python distribution build",
    "install": "Fresh distribution installs",
}
SUITES = ("sdk", "platform")
CASE = re.compile(r'<a id="([a-z]\d+)"></a>\*\*([A-Z]\d+) · ([^*]+)\*\*')


@dataclass
class Suite:
    # Aggregate variants by function. Parameter values and assertion payloads stay in the log.
    tests: dict[str, Counter]
    problem: str = ""

    def matching(self, selector: str) -> set[str]:
        if "::" in selector:
            return {selector} if selector in self.tests else set()
        return {test for test in self.tests if test.partition("::")[0] == selector}


def _read_suite(path: Path) -> Suite:
    tests: dict[str, Counter] = {}
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return Suite(tests, "JUnit XML is missing or unreadable")
    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    if not suites:
        return Suite(tests, "JUnit XML contains no test suites")
    problem = ""
    for suite in suites:
        cases = suite.findall("testcase")
        if suite.get("tests") != str(len(cases)):
            problem = "JUnit testcase count disagrees with the suite total"
        for attribute, tag in (("failures", "failure"), ("errors", "error"), ("skipped", "skipped")):
            if attribute in suite.attrib and suite.get(attribute) != str(sum(c.find(tag) is not None for c in cases)):
                problem = "JUnit outcomes disagree with the suite totals"
        for case in cases:
            name = case.get("name", "").split("[", 1)[0]
            module = case.get("classname", "")
            if not name:
                problem = "JUnit contains an unnamed test"
            key = f"{module}::{name}"
            skipped = case.find("skipped")
            if case.find("failure") is not None or case.find("error") is not None:
                outcome = "failed"
            elif skipped is not None:
                outcome = "xfail" if skipped.get("type") == "pytest.xfail" else "skipped"
            else:
                outcome = "passed"
            tests.setdefault(key, Counter())[outcome] += 1
    if not tests:
        problem = "JUnit XML contains no tests"
    return Suite(tests, problem)


def _counts(counts: Counter) -> str:
    return ", ".join(f"{counts[k]} {k}" for k in ("failed", "passed", "skipped", "xfail") if counts[k])


def _link(target: Path, out: Path) -> str:
    try:
        return quote(Path(os.path.relpath(target, out)).as_posix())
    except ValueError:  # Windows output directory on another drive
        return target.resolve().as_uri()


def _safe_node(value: str) -> str:
    # Only emit normal function IDs. Some collectors use free-form names for setup errors.
    return value if re.fullmatch(r"[\w.:-]+", value) else "(see suite log)"


def _case_result(selectors, suites, steps):
    if not selectors:
        return "No local check", "", []
    counts = Counter()
    problems = []
    missing = []
    matched = {name: set() for name in SUITES}
    for selector in selectors:
        kind, sep, key = selector.partition(":")
        if sep and kind == "step" and key in steps:
            status = steps[key][0]
            if status == "failed":
                counts["failed"] += 1
            elif status == "passed":
                counts["passed"] += 1
            else:
                problems.append(f"{key} incomplete")
        elif sep and kind in suites:
            suite = suites[kind]
            matches = suite.matching(key)
            if suite.problem or steps[kind][0] == "incomplete":
                problems.append(f"{kind} suite incomplete")
            elif not matches:
                missing.append(selector)
            matched[kind].update(matches)
        else:
            missing.append(selector)
    for kind, names in matched.items():
        for name in names:
            counts.update(suites[kind].tests[name])
    if counts["failed"]:
        status = "Failed"
    elif problems or missing or counts["skipped"] or counts["xfail"]:
        status = "Incomplete"
    else:
        status = "Passed"
    detail = ", ".join(filter(None, [_counts(counts), *dict.fromkeys(problems)]))
    if missing:
        detail = ", ".join(filter(None, [detail, "missing mapped check"]))
    return status, detail, missing


def write_report(root: Path, out: Path, steps: dict[str, tuple[str, str]], revision: str, dirty: bool) -> bool:
    """Write report.md even if no tests could run. Return success of local execution."""
    steps = {step: steps.get(step, ("incomplete", "No command result recorded")) for step in STEP_LABELS}
    catalogue = root / "docs/spec/acceptance.md"
    cases = []
    issues = []
    try:
        for anchor, case_id, title in CASE.findall(catalogue.read_text(encoding="utf-8")):
            if anchor != case_id.lower() or any(existing == case_id for existing, _ in cases):
                issues.append(f"Invalid or duplicate catalogue anchor for {case_id}")
            cases.append((case_id, title.strip()))
    except OSError:
        issues.append("The acceptance catalogue could not be read")
    if not cases:
        issues.append("No catalogue cases were found")
    known_ids = {case_id for case_id, _ in cases}
    for case_id in sorted((set(COVERAGE) | set(FOLLOW_UP) | set(APP_CASES)) - known_ids):
        issues.append(f"Mapping refers to missing catalogue case {case_id}")

    suites = {kind: _read_suite(out / f"{kind}.xml") for kind in SUITES}
    step_rows = []
    failed_nodes = []
    for name, label in STEP_LABELS.items():
        status, description = steps[name]
        files = [f"[log]({name}.log)"] if (out / f"{name}.log").is_file() else []
        if name in suites:
            suite = suites[name]
            totals = Counter()
            for test, tally in suite.tests.items():
                totals.update(tally)
                if tally["failed"]:
                    failed_nodes.append(f"{name} · `{_safe_node(test)}`")
            if totals:
                description += f" ({_counts(totals)})"
            if (out / f"{name}.xml").is_file():
                files.append(f"[JUnit]({name}.xml)")
            if status == "incomplete":
                suite.problem = suite.problem or "The test command did not complete"
            if status == "failed" and not totals["failed"]:
                suite.problem = suite.problem or "Command failed without a reported test failure"
            if suite.problem:
                description = description.rstrip(".") + f". {suite.problem}."
                status = "incomplete"
            elif totals["failed"]:
                status = "failed"
        if name == "corpus":
            for filename in ("corpus-report.json", "detection-evidence.json"):
                if (out / filename).is_file():
                    files.append(f"[{filename}]({filename})")
        steps[name] = status, description
        description = description.replace("|", r"\|").replace("\n", " ")
        step_rows.append(f"| {label} | {status.capitalize()} | {description} | {' · '.join(files) or '—'} |")

    try:
        trials = current_installed_trials(root, revision, dirty)
        app_section = installed_trials_section(root, trials)
    except (OSError, ValueError, KeyError, TypeError, csv.Error):
        trials = {}
        issues.append("Installed-app evidence could not be read. Check the acceptance ledger and its platform test.")
        app_section = "## Recorded app trials\n\nInstalled-app evidence is unavailable for this run."
    failed_app_ids = [case_id for case_id, rows in trials.items() if any(row["result"] == "fail" for row in rows)]
    tally = Counter()
    case_rows = []
    failed_ids = []
    catalogue_link = _link(catalogue, out)
    previous_wave = ""
    for case_id, title in cases:
        if case_id[0] != previous_wave:
            previous_wave = case_id[0]
            case_rows.extend(["", f"### Wave {ord(previous_wave) - ord('A') + 1}", "",
                              "| Case | Local checks | Evidence still needed |", "| --- | --- | --- |"])
        status, detail, missing = _case_result(COVERAGE.get(case_id, ()), suites, steps)
        if missing:
            issues.append(f"{case_id} has no result for " + ", ".join(f"`{s}`" for s in missing))
        tally[status] += 1
        if status == "Failed":
            failed_ids.append(case_id)
        follow = FOLLOW_UP.get(case_id, "")
        if case_id in APP_CASES:
            follow = "**Actual app** · " + (follow or "Run the installed-app journey.")
            if case_id in trials:
                recorded = Counter(row["result"] for row in trials[case_id])
                counts = ", ".join(f"{n} {outcome}" for outcome, n in sorted(recorded.items()))
                follow += f" Recorded variants: {counts}. Review remaining coverage."
        elif not follow:
            follow = "Implement the catalogue check." if status == "No local check" else "—"
        follow = follow.replace("|", r"\|")
        local = f"**{status}**" + (f" · {detail}" if detail else "")
        case_rows.append(f"| [{case_id} · {title}]({catalogue_link}#{case_id.lower()}) | {local} | {follow} |")

    healthy = not issues and all(status == "passed" for status, _ in steps.values())
    healthy = healthy and not failed_app_ids
    untested_apps = [case_id for case_id, _ in cases if case_id in APP_CASES and not trials.get(case_id)]
    recorded_apps = [case_id for case_id, _ in cases if case_id in APP_CASES and trials.get(case_id)]
    time = datetime.now(timezone.utc).isoformat(timespec="seconds")
    sources = catalogue_sources(root, revision)
    lines = [
        "# GuardTrellis acceptance report", "",
        f"**{'Local commands passed' if healthy else 'Acceptance run failed or was incomplete'}.** "
        f"{len(cases)} catalogue cases · {time} · {platform.system()} {platform.machine()}",
        "", f"Commit `{revision}`" + (" with working-tree changes." if dirty else "."), "",
        *([f"Product `{sources[0]}` · Catalogue `{sources[1]}`", ""] if sources else []),
        "| Local checks passed | Failed | Incomplete | No local check |",
        "| ---: | ---: | ---: | ---: |",
        f"| {tally['Passed']} | {tally['Failed']} | {tally['Incomplete']} | {tally['No local check']} |",
        "", "Failed local cases: " + (", ".join(failed_ids) or "none") + ".", "",
        "Failed recorded app cases on this revision: " + (", ".join(failed_app_ids) or "none") + ".", "",
        f"**Actual-app cases without current evidence ({len(untested_apps)})** · " + (", ".join(untested_apps) or "none") + ".",
        "", f"**App cases with recorded variants to review ({len(recorded_apps)})** · " + (", ".join(recorded_apps) or "none") + ".",
        "", "The [Wave 2 journeys](#wave-2) cover Claude Code, Codex, Copilot CLI and cloud, Cursor, "
        "VS Code and the demo. Local results cover the mapped checks executed in this run. "
        "Review the case's remaining requirements and [recorded app trials](#recorded-app-trials) for each installed variant.",
        "", "## Commands", "", "| Check | Result | Details | Evidence |", "| --- | --- | --- | --- |",
        *step_rows,
    ]
    if failed_nodes:
        lines.extend(["", "### Failing test functions", "", *[f"- {node}" for node in failed_nodes[:12]]])
        if len(failed_nodes) > 12:
            lines.append(f"- Plus {len(failed_nodes) - 12} more. See the suite reports.")
    if issues:
        lines.extend(["", "### Report issues", "", *[f"- {issue}" for issue in issues]])
    lines.extend(["", "## Catalogue results", *case_rows, "", app_section, "",
                  f"[Open the per-variant results ledger]({_link(root / 'tests/acceptance/results.csv', out)})."])
    (out / "report.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return healthy
