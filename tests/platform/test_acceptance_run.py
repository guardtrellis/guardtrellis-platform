"""Exercise orchestration failures without starting SDK tests or package installers."""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "acceptance_run",
    Path(__file__).resolve().parents[2] / "scripts" / "acceptance_run.py",
)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


@pytest.fixture
def checkout(tmp_path):
    (tmp_path / "sdk").mkdir()
    out = tmp_path / "run"
    out.mkdir()
    return tmp_path, out


def corpus_outputs(*, blocks=1, lines=100_000, over_limit=False, benign=0):
    rate = round(blocks / lines * 100_000, 3)
    metrics = {
        "real_file_blocking_per_100k_lines": rate,
        "benign_false_positives": benign,
    }
    real = {
        "over_limit": over_limit,
        "per_100k_lines": rate,
        "lines": lines,
        "groups": {"default/tuned/code": {"blocking": blocks, "lines": lines}},
    }
    return {
        "corpus-report.json": {
            "exit_status": 0,
            "details": {"real_files": real},
            "partial_metrics": metrics,
        },
        "detection-evidence.json": {
            "details": {"real_files": real},
            "metrics": metrics,
        },
    }


def simulate(monkeypatch, out, *, exit_codes=None, missing=None, corpus=None):
    started = []
    stages = iter(["setup", "sdk", "platform", "corpus", "build", "install"])

    def fake_run(args, **kwargs):
        stage = next(stages)
        if stage in ("sdk", "platform"):
            assert not kwargs["env"]["PYTEST_ADDOPTS"]
        started.append(stage)
        status = (exit_codes or {}).get(stage, 0)
        if isinstance(status, BaseException):
            raise status
        artifacts = {
            "sdk": ["sdk.xml"],
            "platform": ["platform.xml"],
            "corpus": ["corpus-report.json", "detection-evidence.json"],
            "build": ["dist/sample.whl", "dist/sample.tar.gz"],
        }
        for name in artifacts.get(stage, []):
            if name != missing:
                target = out / name
                target.parent.mkdir(exist_ok=True)
                if stage == "corpus":
                    target.write_text(json.dumps((corpus or corpus_outputs())[name]))
                else:
                    target.write_bytes(b"test fixture")
        return subprocess.CompletedProcess(args, status)

    monkeypatch.setattr(subprocess, "run", fake_run)
    return started


def test_failure_does_not_skip_independent_stages(checkout, monkeypatch):
    root, out = checkout
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k unrelated")
    started = simulate(monkeypatch, out, exit_codes={"sdk": 1})
    results = runner.run_checks(root, out)
    assert started == ["setup", "sdk", "platform", "corpus", "build", "install"]
    assert results["sdk"][0] == "failed"
    assert all(results[name][0] == "passed" for name in started if name != "sdk")


def test_install_requires_both_artifacts(checkout, monkeypatch):
    root, out = checkout
    started = simulate(monkeypatch, out, missing="dist/sample.tar.gz")
    results = runner.run_checks(root, out)
    assert results["build"][0] == results["install"][0] == "incomplete"
    assert "install" not in started
    assert (out / "install.log").is_file()


@pytest.mark.parametrize(
    "failure", [FileNotFoundError(2, "executable missing"), KeyboardInterrupt()]
)
def test_setup_unavailable_writes_a_result_for_every_stage(
    checkout, monkeypatch, failure
):
    root, out = checkout
    started = simulate(monkeypatch, out, exit_codes={"setup": failure})
    results = runner.run_checks(root, out)
    assert started == ["setup"]
    assert len(results) == 6 and all(
        status == "incomplete" for status, _ in results.values()
    )
    assert {p.stem for p in out.glob("*.log")} == set(results)


def test_stale_evidence_is_preserved_and_rejected(checkout, monkeypatch):
    root, out = checkout
    started = simulate(monkeypatch, out)
    old = out / "sdk.xml"
    old.write_text("previous run")
    with pytest.raises(ValueError, match="already exists"):
        runner.run_checks(root, out)
    assert not started
    assert old.read_text() == "previous run"


@pytest.mark.parametrize(
    "fields",
    [
        {"blocks": 2, "over_limit": True},
        {"over_limit": True},
        {"lines": 99_999},  # rounds to 1.000, but the actual ratio exceeds the maximum
        {"benign": 1},
    ],
)
def test_a14_fails_despite_successful_evaluator_exit(checkout, monkeypatch, fields):
    root, out = checkout
    simulate(monkeypatch, out, corpus=corpus_outputs(**fields))
    results = runner.run_checks(root, out)
    assert results["corpus"][0] == "failed"
    assert "at most 1 per 100,000" in results["corpus"][1]
    assert results["install"][0] == "passed"


@pytest.mark.parametrize(
    "bad_evidence", [None, {"metrics": {}}, {"details": {"real_files": []}}]
)
def test_a14_requires_readable_consistent_metrics(checkout, monkeypatch, bad_evidence):
    root, out = checkout
    docs = corpus_outputs()
    docs["detection-evidence.json"] = bad_evidence
    simulate(monkeypatch, out, corpus=docs)
    results = runner.run_checks(root, out)
    assert results["corpus"][0] == "incomplete"
    assert "A14 metrics" in results["corpus"][1]
