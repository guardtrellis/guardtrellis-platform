#!/usr/bin/env python3
"""Independently check the ten CI downloads for the 0.3.0 review. Never execute or extract them."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import stat
import tarfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

REPOSITORY_ID = 1387323693  # guardtrellis/guardtrellis
TARGETS = ("darwin-arm64", "darwin-x64", "linux-arm64", "linux-x64", "windows-x64")
MANIFEST = "guardtrellis-manifest.json"
VERSION = "0.3.0"
LIMIT = 256 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_name(name):
    require("\\" not in name and not {"", ".", ".."}.intersection(name.split("/")), "unsafe name")


def read_zip(data):
    files = {}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(sum(f.file_size for f in archive.infolist()) <= LIMIT, "oversized ZIP")
        for f in archive.infolist():
            if not f.is_dir():
                safe_name(f.filename)
                require(
                    f.filename not in files and not stat.S_ISLNK(f.external_attr >> 16),
                    "duplicate or link in ZIP",
                )
                files[f.filename] = archive.read(f)
    return files


def read_tar(data):
    files = {}
    size = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for f in archive:
            if f.isdir():
                continue
            safe_name(f.name)
            size += f.size
            require(f.isfile() and f.name not in files and size <= LIMIT, "unexpected tar member or size")
            files[f.name] = archive.extractfile(f).read()
    return files


def check_build(files, prefix, target):
    """Compare the complete file set. An extra executable is an error too."""
    inside = {k[len(prefix) :]: v for k, v in files.items() if k.startswith(prefix)}
    raw = inside.pop(MANIFEST)
    manifest = json.loads(raw)
    require(manifest["schema"] == 1 and manifest["version"] == VERSION, "wrong build version")
    require(manifest["target"] == target and manifest["links"] == [], "wrong target or unexpected links")
    expected = {row["path"]: row["sha256"] for row in manifest["files"]}
    require(len(expected) == len(manifest["files"]), "duplicate manifest path")
    require({k: sha(v) for k, v in inside.items()} == expected, "build inventory mismatch")
    exe = "guardtrellis.exe" if target == "windows-x64" else "guardtrellis"
    return raw, {"files": len(inside), "manifest": sha(raw), "executable": expected[exe]}


def check_conformance(raw):
    report = json.loads(raw)
    require(
        report["suite"] == "guardtrellis-conformance" and report["binary_version"] == VERSION, "wrong suite"
    )
    require(report["counts"] == {"passed": 98, "failed": 0, "skipped": 0}, "unexpected conformance counts")
    ids = set()
    for case in report["cases"]:
        require(case["status"] == "passed" and case["id"] not in ids, "failed or duplicate conformance case")
        ids.add(case["id"])
    require(len(ids) == 98, "missing conformance case")
    return sorted(ids)


def review(files, kind, target):
    cases = check_conformance(files[f"conformance-{target}.json"])
    if kind == "binary":
        root = f"guardtrellis-{VERSION}-{target}"
        windows = target == "windows-x64"
        name = root + (".zip" if windows else ".tar.gz")
        package = files[name]
        tree = (read_zip if windows else read_tar)(package)
        require(all(k.startswith(root + "/") for k in tree), "unexpected archive root")
        raw, info = check_build(tree, root + "/", target)
        require(raw == files[root + ".manifest.json"], "published manifest differs")
    else:
        platform = "win32-x64" if target == "windows-x64" else target
        name = f"vsix/guardtrellis-vscode-{platform}-{VERSION}.vsix"
        package = files[name]
        tree = read_zip(package)
        raw, info = check_build(tree, "extension/bin/guardtrellis/", target)
        pin = json.loads(tree["extension/guardtrellis-binary.json"])
        require(pin["version"] == VERSION and pin["manifest_sha256"] == sha(raw), "wrong VSIX pin")
        meta = json.loads(tree["extension/package.json"])
        identity = ElementTree.fromstring(tree["extension.vsixmanifest"]).find(".//{*}Identity")
        require(identity is not None and identity.get("TargetPlatform") == platform, "wrong VSIX target")
        require(identity.get("Version") == meta["version"] == VERSION, "wrong extension version")
        require(identity.get("Id") == meta["name"] == "guardtrellis-vscode", "wrong extension name")
        require(identity.get("Publisher") == meta["publisher"] and meta["publisher"], "publisher mismatch")
        notices = tree["extension/ThirdPartyNotices.txt"]
        require(notices.strip() and notices == files["ThirdPartyNotices.txt"], "notice mismatch")
        sbom = json.loads(files[name + ".cdx.json"])
        component = sbom["metadata"]["component"]
        require(sbom["bomFormat"] == "CycloneDX" and component["version"] == VERSION, "wrong SBOM")
        require({"alg": "SHA-256", "content": sha(package)} in component["hashes"], "SBOM digest mismatch")
        info.update(publisher=meta["publisher"], notices=sha(notices), components=len(sbom["components"]))
    inventory = {entry["path"]: entry["sha256"] for entry in json.loads(raw)["files"]}
    return {"target": target, "type": kind, "sha256": sha(package), **info}, cases, inventory


def compare(bundles):
    rows = []
    for target in TARGETS:
        archive, installed = bundles["binary", target], bundles["vsix", target]
        differences = sorted(
            k for k in archive.keys() | installed.keys() if archive.get(k) != installed.get(k)
        )
        rows.append({"target": target, "different_files": differences})
    return rows


def verify(directory, product, runs):
    require(re.fullmatch("[0-9a-f]{40}", product), "full product SHA required")
    results = []
    bundles = {}
    expected_cases = None
    for kind, run in runs.items():
        metadata = json.loads((directory / f"{run}.json").read_bytes())
        items = [a for a in metadata["artifacts"] if a["name"].startswith(kind + "-")]
        require(
            sorted(a["name"] for a in items) == sorted(f"{kind}-{t}" for t in TARGETS),
            "incomplete target set",
        )
        for artifact in items:
            source = artifact["workflow_run"]
            require(
                source["repository_id"] == source["head_repository_id"] == REPOSITORY_ID, "wrong repository"
            )
            require(source["id"] == run and source["head_sha"] == product, "wrong run or commit")
            name = artifact["name"]
            path = directory / (name + ".zip")
            require(path.stat().st_size == artifact["size_in_bytes"] <= LIMIT, f"{name} size mismatch")
            data = path.read_bytes()
            require("sha256:" + sha(data) == artifact["digest"], f"{name} GitHub digest mismatch")
            result, cases, inventory = review(read_zip(data), kind, name[len(kind) + 1 :])
            bundles[kind, result["target"]] = inventory
            if expected_cases is None:
                expected_cases = cases
            require(cases == expected_cases, "conformance cases differ across jobs")
            results.append(dict(result, run=run, artifact=artifact["id"], workflow_digest=artifact["digest"]))
    return {
        "product": product,
        "version": VERSION,
        "conformance_cases": len(expected_cases),
        "archive_vs_extension": compare(bundles),
        "packages": results,
    }


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("directory", type=Path)
    args.add_argument("--product", required=True)
    args.add_argument("--binary-run", type=int, required=True)
    args.add_argument("--vsix-run", type=int, required=True)
    options = args.parse_args()
    try:
        report = verify(
            options.directory, options.product, {"binary": options.binary_run, "vsix": options.vsix_run}
        )
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        zipfile.BadZipFile,
        tarfile.TarError,
        ElementTree.ParseError,
    ) as error:
        args.error(str(error))
    print(json.dumps(report, indent=2, sort_keys=True))
    # Inspection builds run separate jobs. Flag differences even when both
    # bundles independently match their own manifests.
    return int(any(row["different_files"] for row in report["archive_vs_extension"]))


if __name__ == "__main__":
    raise SystemExit(main())
