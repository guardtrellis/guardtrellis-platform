# Compare the platform packages for PR #148

**Independent review · 22 December 2026 · [product 864ac38](https://github.com/guardtrellis/guardtrellis/tree/864ac38f1d9c05119594b3e6d141535c56693757)**

The [binary run](https://github.com/guardtrellis/guardtrellis/actions/runs/50480196748) and the [VSIX run](https://github.com/guardtrellis/guardtrellis/actions/runs/50480196790) each produced five inspection builds. All ten downloaded ZIPs matched their workflow digests. All embedded inventories matched their own manifests. The same 98 case IDs passed in each conformance report. Those reports come from CI. Only the [Apple silicon package](../tests/acceptance/runs/2026-12-22-pr148-macos.md) ran in this local host review.

| Target | Files in each bundle | CLI vs VSIX main executable | Remaining files |
| --- | ---: | --- | --- |
| macOS arm64 | 511 | Identical | Identical |
| macOS x64 | 511 | Identical | Identical |
| Linux arm64 | 510 | Identical | Three differences |
| Linux x64 | 510 | Identical | Three differences |
| Windows x64 | 529 | Identical | Identical |

[Retained hashes and exact paths](../tests/acceptance/runs/2026-12-22-pr148-packages.json) · [Installed variants](../tests/acceptance/results.csv)

On Linux the differences were the Python system configuration bytecode, the jsonschema package inventory and `libgcc_s.so.1`. The [binary workflow](https://github.com/guardtrellis/guardtrellis/blob/864ac38f1d9c05119594b3e6d141535c56693757/.github/workflows/binaries.yml) uses manylinux. The [extension workflow](https://github.com/guardtrellis/guardtrellis/blob/864ac38f1d9c05119594b3e6d141535c56693757/.github/workflows/vscode.yml) builds a separate binary for inspection. This comparison establishes different contents. It does not indicate tampering. The binary archives both passed the repository's static glibc 2.17 check. A clean runtime test is separate.

The repo's offline VSIX identity, Open VSX metadata and CycloneDX subject checks passed for all five downloads. The bundled notices matched the companion files. Every package still used the placeholder publisher. A consistent placeholder gives no evidence of account access or licence approval.

## Repeat the comparison

Use Python 3.11 or later and a GitHub CLI with read access to Actions. Use trusted run IDs from the reviewed product repository. The checker compares local data against the downloaded GitHub metadata. It does not authenticate that metadata independently or verify signing identities. Use a fresh folder outside the repository. Recheck the workflow names and product SHA if you change these inputs.

```sh
set -eu
repo=guardtrellis/guardtrellis
folder=$(mktemp -d)
for run in 50480196748 50480196790
do
  gh api "repos/$repo/actions/runs/$run/artifacts?per_page=100" > "$folder/$run.json"
  python3 - "$folder/$run.json" <<'PY' > "$folder/list"
import json, re, sys
with open(sys.argv[1], encoding="utf-8") as stream:
    for item in json.load(stream)["artifacts"]:
        if re.fullmatch(r"(binary|vsix)-(darwin|linux|windows)-(arm64|x64)", item["name"]):
            print(int(item["id"]), item["name"])
PY
  while read -r id name
  do
    gh api "repos/$repo/actions/artifacts/$id/zip" > "$folder/$name.zip"
  done < "$folder/list"
done
python3 scripts/review_pr148_builds.py "$folder" \
  --product 864ac38f1d9c05119594b3e6d141535c56693757 \
  --binary-run 50480196748 --vsix-run 50480196790
```

The comparison reads files in memory without executing or unpacking the binaries on disk. Exit 0 indicates equal inventories, 1 indicates the two jobs supplied different files and 2 indicates invalid inputs. The pinned runs return **1**. Artifacts expire. After expiry, use the retained hashes for historical review and obtain a new build for current claims.

## Archive-based packaging rehearsal

For a separate offline preparation check, stage each extension with the SHA-256 of its matching archive's manifest. Use the matching notices, run `npm run check:inventory` on the staged extension and build through [the existing package builder](https://github.com/guardtrellis/guardtrellis/blob/864ac38f1d9c05119594b3e6d141535c56693757/packaging/vsix/build_platform_vsix.py) with `--release-dir`, `--targets` for one target at a time, `--pre-release`, `--no-dependencies` and `--sbom`. Compare the resulting pin, every bundled file and the VSIX digest recorded by its inventory.

This rehearsal produced a matching bundle on all five targets. It used **locally computed checksums** of the downloaded CI archives and the companion notices from the inspection job. No newly built extension was installed or published. For release, derive notices and complete inventories from the signed inputs, verify the publisher, signatures and provenance independently, then test the exact packages that will be distributed. Neither the comparison nor the rehearsal grants release approval.
