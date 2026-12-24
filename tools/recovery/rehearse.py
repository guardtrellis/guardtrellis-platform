"""Exercise pip's yank and patch behavior with local data-only wheels (D06)."""

from __future__ import annotations

import base64
import hashlib
import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path
from zipfile import ZipFile

NAME = "guardtrellis-recovery-fixture"
GOOD, BAD, PATCH = "1.0.0", "1.0.1", "1.0.2"


def wheel(directory: Path, version: str) -> Path:
    """Create a wheel with metadata and a text file. Never package the real SDK."""
    stem = f"{NAME.replace('-', '_')}-{version}"
    info = f"{stem}.dist-info"
    target = directory / f"{stem}-py3-none-any.whl"
    files = {
        f"{info}/METADATA": f"Metadata-Version: 2.1\nName: {NAME}\nVersion: {version}\n\n",
        f"{info}/WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        "recovery_fixture/build.txt": version,
    }
    rows = []
    with ZipFile(target, "x") as archive:
        for name, text in files.items():
            data = text.encode()
            archive.writestr(name, data)
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
            rows.append(f"{name},sha256={digest.decode()},{len(data)}\n")
        archive.writestr(f"{info}/RECORD", "".join(rows) + f"{info}/RECORD,,\n")
    return target


def check(what: str, actual: str, expected: str) -> None:
    if actual != expected:
        raise RuntimeError(f"{what} expected {expected}, got {actual}")
    print(f"PASS {what} -> {actual}")


def rehearse(root: Path) -> None:
    environment = root / "consumer"
    venv.EnvBuilder(with_pip=True, symlinks=os.name != "nt").create(environment)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    index = root / "links.html"
    wheels = {v: wheel(root, v) for v in (GOOD, BAD, PATCH)}
    original = hashlib.sha256(wheels[BAD].read_bytes()).hexdigest()

    def run(*args: str) -> str:
        # No user pip configuration. Even the resolver uses only the local links page.
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PIP_")}
        env["PIP_CONFIG_FILE"] = os.devnull
        result = subprocess.run(
            [str(python), "-I", *args],
            cwd=root,
            env=env,
            check=False,
            capture_output=True,
            text=True,
            timeout=90,
        )
        if result.returncode:
            raise RuntimeError(
                f"Fixture command failed ({result.returncode}): {result.stderr.strip()}"
            )
        return result.stdout.strip()

    def expose(*versions: str, yank: bool = False) -> None:
        links = []
        for version in versions:
            flag = ' data-yanked="withdrawn in local drill"' if yank and version == BAD else ""
            name = wheels[version].name
            links.append(f'<a href="{name}"{flag}>{name}</a>')
        index.write_text("<!doctype html>\n" + "\n".join(links), encoding="utf-8")

    def install(spec: str = NAME, *, target: str | None = None) -> str:
        destination = ["--target", str(root / target)] if target else ["--upgrade"]
        run(
            "-m",
            "pip",
            "--isolated",
            "--disable-pip-version-check",
            "install",
            "--no-input",
            "--no-cache-dir",
            "--no-index",
            "--no-deps",
            "--only-binary=:all:",
            "--find-links",
            index.as_uri(),
            *destination,
            spec,
        )
        if target:
            return (root / target / "recovery_fixture/build.txt").read_text(encoding="utf-8")
        return installed()

    def installed() -> str:
        return run("-c", f"from importlib.metadata import version; print(version('{NAME}'))")

    print(f"Python {sys.version.split()[0]}, pip {run('-m', 'pip', '--version').split()[1]}")
    expose(GOOD)
    check("candidate withheld before promotion", install(), GOOD)
    expose(GOOD, BAD)
    check("affected consumer before withdrawal", install(), BAD)
    expose(GOOD, BAD, yank=True)
    check("fresh install after withdrawal", install(target="fresh"), GOOD)
    check("existing installation stays affected", installed(), BAD)
    check(
        "exact pin can still select withdrawn version", install(f"{NAME}=={BAD}", target="pin"), BAD
    )
    expose(GOOD, BAD, PATCH, yank=True)
    check("affected consumer after upgrade", install(), PATCH)
    check("fresh install after patch", install(target="patched"), PATCH)
    check("retry keeps the patch", install(), PATCH)
    if hashlib.sha256(wheels[BAD].read_bytes()).hexdigest() != original:
        raise RuntimeError("Withdrawal changed the original wheel")
    print("PASS original wheel preserved")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="release rehearsal ") as folder:
        rehearse(Path(folder).resolve())
