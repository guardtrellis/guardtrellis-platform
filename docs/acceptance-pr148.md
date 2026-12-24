# Run the acceptance catalogue on PR #148

From the root of the catalogue checkout, run this command after Omkar pushes a change. It requires Bash, Git, uv, Python 3.9 or newer, and read access to the PR repository.

```sh
./scripts/run-pr148-acceptance.sh ../guardtrellis-pr148-checks
```

The first run creates the dedicated test checkout. Later runs reuse its environment and keep each dated report. The command fetches the current PR head, overlays the committed catalogue and independent tests, and prints both source revisions. The report records a local test commit whose parent is the product revision.

To test a committed local change before pushing, pass the repository path and revision explicitly.

```sh
./scripts/run-pr148-acceptance.sh ../guardtrellis-pr148-checks ../guardtrellis HEAD
```

Open `../guardtrellis-pr148-checks/acceptance-reports/latest.md` or the dated report printed by the command even when it exits nonzero. **Local checks** reports the mapped checks for each case. **Commands** links the full suite logs and any additional failures. **Actual app** identifies journeys that still need evidence in the catalogue. [Report guide](spec/acceptance.md#run-after-each-change)

Use the **Product** commit in the report when recording installed-app variants in `tests/acceptance/results.csv`. The **Catalogue** commit identifies the tests. The local overlay commit changes whenever the command runs. The report matches a product observation only when that commit is the single parent of a recognised overlay containing solely new catalogue files. It still rejects other tracked or untracked changes to the checkout and observations aged 30 days or more.

## 23 December 2026 CLI evidence

The [Cursor trial kit](../tools/cursor-trial/README.md) prepares separate read, Tab and ignored-file examples plus a local invocation counter for shell and MCP. The [signed-in desktop trial](../tests/acceptance/runs/2026-12-23-cursor-desktop.md) records B12, B13 and B14 separately. Tab delivery, general file protection, failed-tool handling and the B14 command scope remain open.

The [capture and replay record](../tests/acceptance/runs/2026-12-23-pr148-cli.md) covers both Copilot CLI input formats, Claude Code and Codex. The [separate Cursor capture](../tests/acceptance/runs/2026-12-23-cursor-desktop.md#a01-clean-capture) has all seven event types with distinct Read, Shell and MCP results. On the separate [Stripe test change](https://github.com/guardtrellis/guardtrellis/pull/169), all 32 locally testable cases passed. The new capture rows carry no installed-app credit. See the dated revisions before comparing counts.

## 22 December 2026 review

The [follow-up results](../tests/acceptance/runs/2026-12-22-pr148-boundaries.md) cover 106 installed variants in 27 of 36 cases on the original product. One failed. The Copilot setup dialog did not explain the client scope. Keep its result separate from the corrected extension. The installed and local case counts overlap.

For the next candidate, use the [local first-use worksheet](../tools/first-use/README.md) to time the complete journey on each clean OS. Preserve failed attempts as well as successful blocks. This exercise is separate from running the catalogue.

The [editor upgrade results](../tests/acceptance/runs/2026-12-22-pr148-macos.md#editor-upgrades) distinguish a bundled client from a configured CLI. The [local withdrawal exercise](../tools/recovery/README.md) uses a data-only fixture to check existing installs, fresh installs and exact pins. Neither exercise publishes anything.

The [package comparison](review-pr148-builds.md) checks the five CLI archives and the five VSIX packages. It records a difference on both Linux targets and the result of rebuilding from the matching archives.

The [macOS record](../tests/acceptance/runs/2026-12-22-pr148-macos.md) covers product `864ac38`, both Git versions tested, clean package installs and the installed CLI and editor observations. The rerun had 31 passing local case checks, zero failures, one incomplete case and 30 without a local check. The [ledger](../tests/acceptance/results.csv) distinguishes exposure disclosures from protection. Review the remaining variants before making a host-wide claim.

## Historical run on 4 December 2026

The remaining sections reproduce the original baseline using its pinned candidate and harness. [PR #148](https://github.com/guardtrellis/guardtrellis/pull/148) · [Historical acceptance runner](https://github.com/guardtrellis/guardtrellis-platform/tree/adafac11c6c7dd05df60bab42760ddd76fd45fab)

### What the run found

The completed command returned exit code 1 on macOS arm64 with Python 3.12. The local test commit was `11933a23e2be954fb99156c12231f2e53c6693de`. The setup below checks the same Git tree even when the local commit timestamp differs.

| Local result | Count | Cases |
| --- | ---: | --- |
| Passed | 17 | [A01](spec/acceptance.md#a01), [A02](spec/acceptance.md#a02), [A07](spec/acceptance.md#a07), [A11](spec/acceptance.md#a11), [A14](spec/acceptance.md#a14), [A15](spec/acceptance.md#a15), [A19](spec/acceptance.md#a19), [A22](spec/acceptance.md#a22), [B01](spec/acceptance.md#b01), [B02](spec/acceptance.md#b02), [B03](spec/acceptance.md#b03), [B04](spec/acceptance.md#b04), [B07](spec/acceptance.md#b07), [D01](spec/acceptance.md#d01), [D02](spec/acceptance.md#d02), [D04](spec/acceptance.md#d04), [D09](spec/acceptance.md#d09) |
| Failed | 12 | [A03](spec/acceptance.md#a03), [A08](spec/acceptance.md#a08), [A09](spec/acceptance.md#a09), [A10](spec/acceptance.md#a10), [A12](spec/acceptance.md#a12), [A13](spec/acceptance.md#a13), [B16](spec/acceptance.md#b16), [C03](spec/acceptance.md#c03), [C06](spec/acceptance.md#c06), [C07](spec/acceptance.md#c07), [D03](spec/acceptance.md#d03), [D12](spec/acceptance.md#d12) |
| Incomplete | 3 | [A04](spec/acceptance.md#a04), [A05](spec/acceptance.md#a05), [A06](spec/acceptance.md#a06) |
| No local check | 30 | [A16](spec/acceptance.md#a16), [A17](spec/acceptance.md#a17), [A18](spec/acceptance.md#a18), [A20](spec/acceptance.md#a20), [A21](spec/acceptance.md#a21), [B05](spec/acceptance.md#b05), [B06](spec/acceptance.md#b06), [B08](spec/acceptance.md#b08), [B09](spec/acceptance.md#b09), [B10](spec/acceptance.md#b10), [B11](spec/acceptance.md#b11), [B12](spec/acceptance.md#b12), [B13](spec/acceptance.md#b13), [B14](spec/acceptance.md#b14), [B15](spec/acceptance.md#b15), [B17](spec/acceptance.md#b17), [B18](spec/acceptance.md#b18), [B19](spec/acceptance.md#b19), [B20](spec/acceptance.md#b20), [C01](spec/acceptance.md#c01), [C02](spec/acceptance.md#c02), [C04](spec/acceptance.md#c04), [C05](spec/acceptance.md#c05), [C08](spec/acceptance.md#c08), [D05](spec/acceptance.md#d05), [D06](spec/acceptance.md#d06), [D07](spec/acceptance.md#d07), [D08](spec/acceptance.md#d08), [D10](spec/acceptance.md#d10), [D11](spec/acceptance.md#d11) |

The 36 cases awaiting actual-app evidence were A01–A03, A05, A09, A11, A13, A15, A16, A18, A19, B01–B20, C01, C02, D03, D05 and D07. These overlap the local results above. A04 and A05 reference an editor compatibility test absent from this PR. A06 includes skipped detection examples.

- **SDK suite.** 8,007 passed, 36 failed and 8 skipped.
- **Platform suite.** 510 passed, 14 failed and 2 skipped.
- **Corpus and packaging.** The pinned corpus recorded 30 blocking findings over 3,224,735 lines (0.93 per 100,000) and zero findings on the curated benign files. The wheel and source distribution built and passed fresh installs.

An earlier clean-checkout SDK run also failed the concurrent audit-writer test. It passed on the repeat. Several native failures concerned macOS fixture paths or a subprocess that could not start. The full-suite failure count includes these alongside the independent catalogue assertions.

### Observed discrepancies

- **A03, privacy prompts.** With an ordinary prompt, the Claude hook returned an empty response. With a fabricated email address under `privacy`, the hook added a warning and returned no block decision. The catalogue requires a block on this host. This was a hook process check. Model delivery in Claude Code still requires an installed trial.
- **A13, editor limits.** Editor protocol v1 returned `allow` and the entire checked text for both 100,000 and 100,001 ASCII characters. The second request should explain the limit and withhold the draft.
- **C07, D03 and D12, release evidence.** With otherwise passing synthetic evidence, the gate accepted a verified host record aged exactly 30 days. It also passed a candidate when one OS reported 300 seconds, 301 seconds or no install time.

### Recreate the baseline checkout

Use Bash or zsh with Git, Python 3.9 or newer, uv, and read access to both repositories. Run the following block once from a directory where you can create a new `guardtrellis-pr148` checkout.

```sh
set -eu
set -o pipefail
pr=4205dc397b73e17b4397e91f46e2979df84ed1e4
runner=adafac11c6c7dd05df60bab42760ddd76fd45fab

git clone --no-checkout --depth 1 https://github.com/guardtrellis/guardtrellis.git guardtrellis-pr148
cd guardtrellis-pr148
git fetch --no-tags origin "$pr"
git switch --detach "$pr"

git fetch --no-tags https://github.com/guardtrellis/guardtrellis-platform.git refs/heads/test/platform
git merge-base --is-ancestor "$runner" FETCH_HEAD
git restore --source="$runner" --worktree -- \
  'scripts/acceptance*.py' 'tests/platform/test_acceptance*.py' \
  'sdk/tests/contracts/test_acceptance*.py' tests/acceptance \
  docs/spec/acceptance.md docs/acceptance-traceability.md

# These pinned lines contain the shared gate fixture and three C07/D03/D12 tests.
git show e3247978c1f8945aff95a0be4d22af9c33a09ad9:tests/platform/test_scripts.py \
  | sed -n '129,203p' >> tests/platform/test_scripts.py

# Keep the report untracked and give the corpus evaluator a clean source tree.
printf '\n/acceptance-reports/\n' >> .git/info/exclude
git add -- docs/spec/acceptance.md docs/acceptance-traceability.md tests/acceptance \
  'scripts/acceptance*.py' 'tests/platform/test_acceptance*.py' \
  'sdk/tests/contracts/test_acceptance*.py' tests/platform/test_scripts.py
git -c commit.gpgsign=false -c user.name='GuardTrellis Acceptance' \
  -c user.email='acceptance@example.invalid' commit -m 'Apply the acceptance harness adafac1 to PR 148 for local verification'
test "$(git rev-parse HEAD^)" = "$pr"
test "$(git rev-parse 'HEAD^{tree}')" = bbc32a7b953a01684d544839586aa142a2cf436c
```

### Run the baseline

From `guardtrellis-pr148`, set the PR's workflow-tool cache once per shell. Its release rehearsals use temporary directories. A shared cache lets them reuse the pinned actionlint and ShellCheck downloads. The PR checks the archive hashes on each use.

```sh
export GT_TOOLS_DIR="$PWD/acceptance-reports/workflow-tools"
```

After each change, run the same acceptance command.

```sh
python3 scripts/acceptance.py
```

Open the dated `report.md` printed by the command, or follow `acceptance-reports/latest.md`. The report records the local test commit. Its parent is the exact PR head, and its only changes are the catalogue and tests. For a subsequent corpus run, commit the candidate changes locally first. The PR’s corpus evaluator requires a clean tracked checkout. The **Commands** table links each stage to its log. Each catalogue row shows its local result and the remaining evidence. Entries marked **Actual app** identify the installed journey to run. A nonzero exit still produces a report. [Report guide](spec/acceptance.md#run-after-each-change)
