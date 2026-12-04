"""Run the local GuardTrellis acceptance checks in a fresh evidence directory."""

from __future__ import annotations

import json
import os
import shlex
import signal
import subprocess
from pathlib import Path

StepResults = dict[str, tuple[str, str]]


def _check_corpus(out: Path) -> tuple[str, str]:
    """A14 limits blocking findings. The corpus evaluator can exit zero above the limit."""
    try:
        report = json.loads((out / "corpus-report.json").read_text(encoding="utf-8"))
        evidence = json.loads(
            (out / "detection-evidence.json").read_text(encoding="utf-8")
        )
        metrics = evidence["metrics"]
        real = evidence["details"]["real_files"]
        if (
            report["exit_status"] != 0
            or report["details"]["real_files"] != real
            or report["partial_metrics"] != metrics
        ):
            raise ValueError("inconsistent report and detection evidence")
        lines = real["lines"]
        rate = metrics["real_file_blocking_per_100k_lines"]
        benign = metrics["benign_false_positives"]
        over_limit = real["over_limit"]
        rows = [
            row for name, row in real["groups"].items() if name.startswith("default/")
        ]
        if (
            type(lines) is not int
            or lines <= 0
            or type(benign) is not int
            or benign < 0
            or type(over_limit) is not bool
            or type(rate) not in (int, float)
            or type(real["per_100k_lines"]) not in (int, float)
            or not rows
            or any(
                type(row[k]) is not int or row[k] < 0
                for row in rows
                for k in ("blocking", "lines")
            )
        ):
            raise ValueError("invalid A14 counts or rate")
        blocks = sum(row["blocking"] for row in rows)
        if (
            sum(row["lines"] for row in rows) != lines
            or real["per_100k_lines"] != rate
            or rate != round(blocks / lines * 100_000, 3)
        ):
            raise ValueError("A14 rate disagrees with the observed counts")
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        OverflowError,
    ) as exc:
        return (
            "incomplete",
            f"Unreadable or incomplete A14 metrics ({type(exc).__name__}). See corpus-report.json.",
        )
    detail = f"A14: {blocks} blocking findings in {lines} lines ({rate:g} per 100,000), {benign} curated benign findings."
    # Compare the unrounded counts too. The evaluator reports only three decimal places.
    if over_limit or blocks * 100_000 > lines or benign:
        return (
            "failed",
            f"{detail} Requires at most 1 per 100,000 and zero curated benign findings.",
        )
    return "passed", detail


def run_checks(root: Path, out: Path) -> StepResults:
    """Run independent checks even after a failure. Save one log for each stage."""
    root = root.resolve()
    out = out.resolve()
    sdk = root / "sdk"
    python = sdk / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    env = {
        **os.environ,
        "GT_REQUIRE_SPEC": "1",
        "PYTEST_ADDOPTS": "",
        "UV_PROJECT_ENVIRONMENT": str(sdk / ".venv"),
    }
    steps = [
        (
            "setup",
            sdk,
            [
                "uv",
                "sync",
                "--locked",
                "--python",
                "3.12",
                "--all-extras",
                "--group",
                "dev",
                "--group",
                "build",
                "--group",
                "observability",
            ],
            (),
            (),
        ),
        (
            "sdk",
            sdk,
            [str(python), "-m", "pytest", "-q", "-ra", f"--junitxml={out / 'sdk.xml'}"],
            ("setup",),
            ("sdk.xml",),
        ),
        (
            "platform",
            root,
            [
                str(python),
                "-m",
                "pytest",
                "-q",
                "-ra",
                "tests/platform",
                f"--junitxml={out / 'platform.xml'}",
            ],
            ("setup",),
            ("platform.xml",),
        ),
        (
            "corpus",
            sdk,
            [
                str(python),
                "evaluation/readiness_v2/run.py",
                "--report",
                str(out / "corpus-report.json"),
                "--out",
                str(out / "detection-evidence.json"),
            ],
            ("setup",),
            ("corpus-report.json", "detection-evidence.json"),
        ),
        (
            "build",
            sdk,
            [
                "uv",
                "build",
                "--offline",
                "--no-build-isolation",
                "--python",
                str(python),
                "--out-dir",
                str(out / "dist"),
            ],
            ("setup",),
            ("dist/*.whl", "dist/*.tar.gz"),
        ),
        (
            "install",
            sdk,
            [str(python), "scripts/smoke_dist.py", "--dist-dir", str(out / "dist")],
            ("build",),
            (),
        ),
    ]
    # Reusing a directory could make a previous run's XML or signed-off evidence appear current.
    reserved = {
        "sdk.xml",
        "platform.xml",
        "corpus-report.json",
        "detection-evidence.json",
        "dist",
    }
    reserved.update(f"{key}.log" for key, *_ in steps)
    if any((out / name).exists() for name in reserved):
        raise ValueError(
            f"Acceptance evidence already exists in {out}. Choose a new run directory."
        )

    results: StepResults = {}
    interrupted = False
    for key, cwd, command, prerequisites, artifacts in steps:
        log_name = f"{key}.log"
        print(f"[{key}] starting", flush=True)
        with (out / log_name).open("x", encoding="utf-8") as log:
            unavailable = [
                name for name in prerequisites if results[name][0] != "passed"
            ]
            if interrupted:
                status, detail = "incomplete", "Run interrupted before this check."
            elif unavailable:
                status, detail = (
                    "incomplete",
                    f"Requires a successful {', '.join(unavailable)}.",
                )
            else:
                print(
                    f"Working directory: {cwd}\nCommand: {shlex.join(command)}\n",
                    file=log,
                    flush=True,
                )
                try:
                    proc = subprocess.run(
                        command,
                        cwd=cwd,
                        env=env,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        check=False,
                    )
                except KeyboardInterrupt:
                    interrupted = True
                    status, detail = "incomplete", "Interrupted during this check."
                except OSError as exc:
                    status, detail = (
                        "incomplete",
                        f"Could not start {command[0]}: {exc.strerror}.",
                    )
                else:
                    if proc.returncode in (-signal.SIGINT, 130):
                        interrupted = True
                        status, detail = "incomplete", "Interrupted during this check."
                    elif proc.returncode:
                        # pytest 1 means at least one test failed. Collection/usage/internal
                        # errors and a missing pinned corpus prevent a complete observation.
                        incomplete = (
                            key == "setup"
                            or (key in ("sdk", "platform") and proc.returncode != 1)
                            or (key == "corpus" and proc.returncode in (2, 3))
                        )
                        status = "incomplete" if incomplete else "failed"
                        detail = f"Exit {proc.returncode}. See {log_name}."
                    else:
                        missing = [
                            pattern
                            for pattern in artifacts
                            if not any(
                                p.is_file() and p.stat().st_size
                                for p in out.glob(pattern)
                            )
                        ]
                        if missing:
                            status, detail = (
                                "incomplete",
                                f"Missing evidence: {', '.join(missing)}.",
                            )
                        elif key == "corpus":
                            status, detail = _check_corpus(out)
                        else:
                            status, detail = "passed", f"Exit 0. See {log_name}."
            print(f"\n{status}: {detail}", file=log)
        results[key] = (status, detail)
        print(f"[{key}] {status}: {detail}", flush=True)
    return results
