"""Keep host observations tied to the tested checkout, environment and date."""

import csv
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from acceptance_trials import LEDGER, current_installed_trials

TODAY = datetime.now(timezone.utc).date()


def git(repo, *args):
    return subprocess.check_output(
        [
            "git",
            "-c",
            "user.name=Acceptance Test",
            "-c",
            "user.email=runner@example.org",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=repo,
        text=True,
    ).strip()


@pytest.fixture
def trial_repo(tmp_path):
    ledger = tmp_path / LEDGER
    ledger.parent.mkdir(parents=True)
    (ledger.parent / "runs").mkdir()
    (ledger.parent / "runs" / "example.md").write_text("Synthetic observations.\n")
    (tmp_path / "product.txt").write_text("original\n")
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "--quiet", "-m", "Source and sample evidence")
    source = git(tmp_path, "rev-parse", "HEAD")

    def record(**values):
        row = {
            "case_id": "B03",
            "variant": "Read",
            "role": "developer",
            "host": "Claude Code",
            "host_version": "1.0",
            "event": "result",
            "os": "Linux",
            "policy": "privacy",
            "artifact_version": "0.3",
            "evidence_tier": "installed",
            "date": TODAY.isoformat(),
            "result": "pass",
            "commit": source,
            "control": "pass",
            "evidence": "runs/example.md",
        }
        row.update(values)
        new = not ledger.exists()
        with ledger.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=row)
            if new:
                writer.writeheader()
            writer.writerow(row)

    return tmp_path, source, record


def test_observations_survive_ledger_only_changes_and_keep_host_versions_apart(
    trial_repo,
):
    root, source, record = trial_repo
    record(result="fail", date=(TODAY - timedelta(days=1)).isoformat())
    record()
    record(host_version="2.0", result="inconclusive")
    record(variant="Grep", date=(TODAY - timedelta(days=29)).isoformat())
    record(variant="expired", date=(TODAY - timedelta(days=30)).isoformat())
    record(variant="future", date=(TODAY + timedelta(days=1)).isoformat())
    record(variant="SDK check", evidence_tier="contract")
    expected = {
        ("Read", "1.0", "pass"),
        ("Read", "2.0", "inconclusive"),
        ("Grep", "1.0", "pass"),
    }

    def observations(revision, dirty):
        return {
            (r["variant"], r["host_version"], r["result"])
            for r in current_installed_trials(root, revision, dirty)["B03"]
        }

    assert observations(source, True) == expected
    git(root, "add", LEDGER)
    git(root, "commit", "--quiet", "-m", "Record trials")
    assert observations(git(root, "rev-parse", "HEAD"), False) == expected


def test_source_changes_invalidate_app_evidence(trial_repo):
    root, source, record = trial_repo
    record()
    (root / "new-module.py").write_text("value = 1\n")
    assert current_installed_trials(root, source, True) == {}
    (root / "new-module.py").unlink()
    (root / "product.txt").write_text("changed\n")
    assert current_installed_trials(root, source, True) == {}
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "Change product")
    assert current_installed_trials(root, git(root, "rev-parse", "HEAD"), False) == {}


@pytest.mark.parametrize(
    "invalid",
    [
        {"control": "unobserved"},
        {"host_version": "unobserved"},
        {"os": "unknown"},
        {"evidence": "runs/missing.md"},
        {"result": "unknown"},
    ],
)
def test_unsubstantiated_installed_results_cannot_be_reported_as_passes(
    trial_repo, invalid
):
    root, source, record = trial_repo
    record(**invalid)
    with pytest.raises(ValueError):
        current_installed_trials(root, source, True)


def catalogue_commit(root, source, subject=None):
    catalogue = "f" * 40
    overlay = root / "scripts" / "acceptance.py"
    overlay.parent.mkdir(exist_ok=True)
    overlay.write_text("# Independent runner\n")
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", subject or f"Run catalogue {catalogue} against product {source}")
    return git(root, "rev-parse", "HEAD")


def test_overlay_reports_the_exact_product_even_when_the_runner_changes(trial_repo):
    root, source, record = trial_repo
    record()
    revision = catalogue_commit(root, source)
    assert current_installed_trials(root, revision, False)["B03"][0]["commit"] == source

    # Even an edit to the runner invalidates that local run. New evidence alone is OK.
    record(host_version="2.0")
    assert len(current_installed_trials(root, revision, True)["B03"]) == 2
    (root / "scripts" / "acceptance.py").write_text("# different\n")
    assert current_installed_trials(root, revision, True) == {}


@pytest.mark.parametrize("change", ["wrong-parent", "edit", "delete", "extra", "fake-prefix", "unmarked"])
def test_overlay_cannot_hide_a_product_change(trial_repo, change):
    root, source, record = trial_repo
    record()
    subject = None
    if change == "wrong-parent":
        subject = f"Run catalogue {'a' * 40} against product {'b' * 40}"
    elif change == "edit":
        (root / "product.txt").write_text("modified\n")
    elif change == "delete":
        (root / "product.txt").unlink()
    elif change == "extra":
        (root / "product.py").write_text("# new\n")
    elif change == "fake-prefix":
        (root / "scripts").mkdir()
        (root / "scripts" / "acceptance.py.extra").write_text("# new\n")
    else:
        subject = "Ordinary commit"
    revision = catalogue_commit(root, source, subject)
    assert current_installed_trials(root, revision, False) == {}
