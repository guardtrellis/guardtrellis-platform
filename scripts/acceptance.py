#!/usr/bin/env python3
"""Run the GuardTrellis acceptance checks and produce a dated report."""

from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from acceptance_report import write_report
from acceptance_run import run_checks

ROOT = Path(__file__).resolve().parents[1]


def checkout_state(root: Path) -> tuple[str, bool]:
    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", *args], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()

    try:
        return git("rev-parse", "HEAD"), bool(git("status", "--porcelain"))
    except (OSError, subprocess.CalledProcessError):
        return "unknown", True


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    reports = ROOT / "acceptance-reports"
    reports.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = Path(tempfile.mkdtemp(prefix=f"{stamp}-", dir=reports))
    revision, dirty = checkout_state(ROOT)
    print(f"Run directory: {out}", flush=True)
    steps = run_checks(ROOT, out)
    final_revision, final_dirty = checkout_state(ROOT)
    if final_revision != revision:
        steps["setup"] = (
            "incomplete",
            "Git revision changed during the run. Rerun on a stable checkout.",
        )
        dirty = True
    passed = write_report(ROOT, out, steps, revision, dirty or final_dirty)
    # A stable entry point, with the original report's relative links intact in its own directory.
    pointer = out / ".latest.tmp"
    pointer.write_text(
        f"[Open the latest acceptance report]({out.name}/report.md)\n", encoding="utf-8"
    )
    os.replace(pointer, reports / "latest.md")
    print(f"Report: {out / 'report.md'}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
