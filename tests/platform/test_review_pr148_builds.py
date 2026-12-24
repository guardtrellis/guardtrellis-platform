"""A complete fixture is built in memory. No network, installation or real binaries."""

import io
import json
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import review_pr148_builds as review

PRODUCT = "b" * 40
RUNS = {"binary": 41, "vsix": 42}


def encode(data):
    return json.dumps(data).encode()


def bundle(files, tar=False):
    data = io.BytesIO()
    if tar:
        with tarfile.open(fileobj=data, mode="w:gz") as z:
            for path, content in files.items():
                info = tarfile.TarInfo(path)
                info.size = len(content)
                z.addfile(info, io.BytesIO(content))
    else:
        with zipfile.ZipFile(data, "w") as z:
            for path, content in files.items():
                z.writestr(path, content)
    return data.getvalue()


def sample(kind, target, change=None):
    windows = target == "windows-x64"
    version = review.VERSION
    platform = "win32-x64" if windows else target
    exe = "guardtrellis.exe" if windows else "guardtrellis"
    manifest = encode(
        {
            "schema": 1,
            "version": version,
            "target": target,
            "links": [],
            "files": [{"path": exe, "sha256": review.sha(b"fixture")}],
        }
    )
    root = f"guardtrellis-{version}-{target}"
    prefix = root if kind == "binary" else "extension/bin/guardtrellis"
    items = {prefix + "/" + review.MANIFEST: manifest, prefix + "/" + exe: b"fixture"}
    if change == "extra":
        items[prefix + "/extra"] = b"extra"
    if change == "payload":
        items[prefix + "/" + exe] = b"changed"
    files = {
        f"conformance-{target}.json": encode(
            {
                "suite": "guardtrellis-conformance",
                "binary_version": version,
                "counts": {"passed": 98, "failed": 0, "skipped": 0},
                "cases": [{"id": str(i), "status": "passed"} for i in range(97 if change == "count" else 98)],
            }
        )
    }
    if kind == "binary":
        files[root + (".zip" if windows else ".tar.gz")] = bundle(items, tar=not windows)
        files[root + ".manifest.json"] = b"{}" if change == "companion" else manifest
    else:
        name = f"vsix/guardtrellis-vscode-{platform}-{version}.vsix"
        items["extension/guardtrellis-binary.json"] = encode(
            {
                "version": version,
                "manifest_sha256": "0" * 64 if change == "pin" else review.sha(manifest),
            }
        )
        items["extension/package.json"] = encode(
            {
                "publisher": "example",
                "name": "guardtrellis-vscode",
                "version": version,
            }
        )
        items["extension/ThirdPartyNotices.txt"] = b"sample notice"
        items["extension.vsixmanifest"] = (
            f'<Package><Identity Publisher="example" Version="{version}" '
            f'Id="guardtrellis-vscode" TargetPlatform="{platform}"/></Package>'
        ).encode()
        files["ThirdPartyNotices.txt"] = b"" if change == "notices" else b"sample notice"
        files[name] = bundle(items)
        digest = review.sha(files[name]) if change != "sbom" else "1" * 64
        files[name + ".cdx.json"] = encode(
            {
                "bomFormat": "CycloneDX",
                "components": [{"name": "fixture"}],
                "metadata": {
                    "component": {"version": version, "hashes": [{"alg": "SHA-256", "content": digest}]}
                },
            }
        )
    return files


def test_review_requires_all_ten_bound_downloads(tmp_path):
    for kind, run in RUNS.items():
        artifacts = []
        for i, target in enumerate(review.TARGETS):
            name = f"{kind}-{target}"
            data = bundle(sample(kind, target))
            (tmp_path / f"{name}.zip").write_bytes(data)
            artifacts.append(
                {
                    "name": name,
                    "id": i,
                    "digest": "sha256:" + review.sha(data),
                    "size_in_bytes": len(data),
                    "workflow_run": {
                        "repository_id": review.REPOSITORY_ID,
                        "head_repository_id": review.REPOSITORY_ID,
                        "id": run,
                        "head_sha": PRODUCT,
                    },
                }
            )
        (tmp_path / f"{run}.json").write_bytes(encode({"artifacts": artifacts}))
    result = review.verify(tmp_path, PRODUCT, RUNS)
    assert len(result["packages"]) == 10
    assert result["conformance_cases"] == 98
    assert not any(row["different_files"] for row in result["archive_vs_extension"])
    with pytest.raises(ValueError, match="commit"):
        review.verify(tmp_path, "c" * 40, RUNS)
    path = tmp_path / "binary-linux-x64.zip"
    original = path.read_bytes()
    path.write_bytes(b"!" + original[1:])
    with pytest.raises(ValueError, match="digest"):
        review.verify(tmp_path, PRODUCT, RUNS)
    path.write_bytes(original)
    (tmp_path / "41.json").write_bytes(encode({"artifacts": []}))
    with pytest.raises(ValueError, match="target set"):
        review.verify(tmp_path, PRODUCT, RUNS)


@pytest.mark.parametrize(
    "kind,change",
    [
        ("binary", "payload"),
        ("binary", "extra"),
        ("binary", "companion"),
        ("binary", "count"),
        ("vsix", "pin"),
        ("vsix", "notices"),
        ("vsix", "sbom"),
        ("vsix", "payload"),
    ],
)
def test_bad_package_is_rejected(kind, change):
    target = "darwin-arm64"
    with pytest.raises(ValueError):
        review.review(sample(kind, target, change), kind, target)


def test_same_executable_does_not_hide_changed_bundled_libraries():
    bundles = {
        (kind, target): {"executable": "expected", "library": "original"}
        for kind in RUNS
        for target in review.TARGETS
    }
    bundles["vsix", "linux-arm64"]["library"] = "different"
    bundles["binary", "linux-arm64"]["missing"] = "file"
    assert [r for r in review.compare(bundles) if r["different_files"]] == [
        {"target": "linux-arm64", "different_files": ["library", "missing"]}
    ]


@pytest.mark.parametrize("tar", [False, True])
def test_parent_paths_are_refused_even_though_nothing_is_extracted(tar):
    read = review.read_tar if tar else review.read_zip
    with pytest.raises(ValueError, match="unsafe"):
        read(bundle({"../unrelated": b""}, tar=tar))
