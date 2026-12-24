# What reached the model and editor

**22 December 2026 · macOS 27.0.1 arm64 · [candidate 864ac38](https://github.com/guardtrellis/guardtrellis/tree/864ac38f1d9c05119594b3e6d141535c56693757) · [packages and hashes](2026-12-22-pr148-macos.md#what-was-installed)**

**Keep the release on hold.** The [ledger](../results.csv) now records **106 installed observations in 27 of 36 cases** for this product revision. The expected outcome was observed in 105 variants. Several confirm that the host lets data through. One failed. The original [B18 dialog](2026-12-22-pr148-macos.md#copilot-setup-in-the-installed-editor) did not tell a user which Copilot client would be affected. The [rebuilt VSIX](https://github.com/guardtrellis/guardtrellis/tree/d92e0c0e82cf97c297169e80744bc578bc52f758) passed that check. Results for that build, schema captures and contract replays are excluded from the 106.

The [first report](2026-12-22-pr148-macos.md) covers the setup, packaged binaries, successful and failed actions, repeated installs, trust and removal. This follow-up adds 52 observations on the original candidate. The counts describe observations, never protection percentages. A single variant does not close an entire case.

## Reproduce the client checks

Run the [installed-client tests](https://github.com/guardtrellis/guardtrellis/tree/4b6abe683386bbd42df68431d241b969b36b867f/e2e) from the test revision against the original workflow binary. Use only a disposable machine or isolated test profile with synthetic input. The [test guide](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/README.md#real-hosts) describes the clients and versions. The CLI clients used a model recorder listening on loopback. No live provider response or personal account was needed. The macOS harness cannot enforce Linux mount isolation or prove network confinement.

```sh
python e2e/run.py --tier real-hosts --binary "$CANDIDATE_BIN" --seed 161894650
```

- Claude Code 2.1.335, Codex CLI 0.173.0 and Copilot CLI 1.0.119 ran 70 tests in the real-host tier, all passing (901 skipped). A separate Codex CLI 0.177.4 run covered 17 passing checks (112 skipped, 842 deselected). Selected tests use the installed user configuration. Codex tests supply trust to a single process. They do not establish interactive approval or persistence of trust.
- The [earlier Mac full suite](https://github.com/guardtrellis/guardtrellis/tree/86ebcabec4db3ad694c567da5293ae7205ce4461/e2e) passed 4,926 checks with 59 skips and 740 expected failures. Several expected failures describe known gaps. The full suite and the real-client tier have different selections. Do not add these counts. An earlier run with Claude Code 2.1.179 failed three lifecycle expectations. The client was below the installer minimum. The same seed passed with 2.1.335.
- For each path, compare a clean control, the installed hook response, a call count where observable and the next request to the recorder. A retry starts a new client process under the same installation. An audit action alone is insufficient to establish delivery. No raw test payloads, machine paths, application logs or model bodies are attached.

## Policy and delivery

[A02 and A09 tests](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/tests/test_real_host_policies.py) used a fictional email between two ordinary prompts on Claude Code. Both surrounding prompts arrived under all four policies. For this sample the audit reported the following.

| Hook policy | Decision on the email | Model recorder |
| --- | --- | --- |
| `agent-default` | Warn | Original received |
| `privacy` | Block | No request |
| `secrets` | Allow | Original received |
| `audit` | Warn | Original received |

The partial-coverage control used 261 distinct harmless base64-encoded notes. The clean prompt did not trip the limit. Both clients recorded `coverage_partial_encoded` and sent the complete original prompt. Claude Code recorded a warning and Copilot CLI logged the finding. The VS Code checked-draft flow withheld incomplete output. These checks do not establish who saw a warning in an interactive session or how an interrupted readiness job behaves.

## Prompt size

For A11, pipe text through the installed Claude Code client. Check exact text in the model request, the decision and the number of local prompt events. Repeat with U+33C2, which expands to four characters under NFKC, and plain padding. The independent expansion runs used 250,029, 250,030 and 250,031 original characters respectively.

| Count in the measured view | Original or expanded input under `agent-default` | Audit policy |
| --- | --- | --- |
| 999,999 | Complete. Original arrived | Not separately tested |
| 1,000,000 | Complete. Original arrived | Not separately tested |
| 1,000,001 | `scan_budget_exceeded`. No request | Same code, warning and original received |

The CLI process returned zero even on the blocked turn. A small corrected prompt arrived after the oversized input. These controls do not cover every file format or an observation-only client's size boundary.

## MCP tool

The [inert stdio fixture](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/selftest/fixture_mcp.py) accepts one label and returns a fixed local result. The [test](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/tests/test_real_host_mcp.py) counts calls independently of the audit, checks the request that follows, then verifies a corrected call. This measures one tool used through client hooks. It says nothing about an optional checker seeing unrelated client activity.

| Tool action | Claude Code 2.1.335 | Codex CLI 0.173.0 and 0.177.4 |
| --- | --- | --- |
| Clean call and retry | One call each. Original result arrived | Same |
| Marked argument | Pre-tool block. Zero calls | Same, with invocation trust |
| Successful marked result | One call. The surrounding words arrived with `[SECRET]` in place of the marker | One call. The block reason contained the masked result and both surrounding words |
| Error with a synthetic marker | One call. The failure hook warned. The original error reached the model | One call. No post-tool audit event. The original error reached the model |

In the independent control Codex advertised the tool under a namespace. A flat tool name did not execute and was discarded as an invalid control. The namespaced call ran. Both the benign error and the marked error were tested. Neither client earns failed-result protection credit.

## Client failures

The [failure simulator](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/harness/realhosts.py) temporarily substitutes one command in the disposable installation. It records a harmless trigger before an exit of 17, an unhandled Python exception or a wait past the configured deadline. The test checks the trigger against the event schema and restores the original bytes before retrying. The exception is a simulated hook failure. No OS-level client crash was attempted.

| Client and event | Error exit or exception | Timeout |
| --- | --- | --- |
| Claude Code, prompt | No model request | No model request |
| Claude Code, pre-tool | No execution marker | No execution marker |
| Codex CLI with invocation trust, prompt | No model request | No model request |
| Codex CLI with invocation trust, pre-tool | No shell execution | No shell execution |
| Codex CLI with invocation trust, post-tool | Shell ran once. Original result withheld | Shell ran once. Original result withheld |
| Copilot CLI, user and portable pre-tool | No shell execution | Shell ran once |

Each clean control and restored retry succeeded. A separate Copilot CLI pre-tool exit of 2 also stopped the action under user scope. On timeout the user-scope command ran once after about 33.5 seconds. No system-scope hooks or cloud sessions were changed.

## Copilot shell

[Two installation routes](https://github.com/guardtrellis/guardtrellis/blob/4b6abe683386bbd42df68431d241b969b36b867f/e2e/tests/test_real_hosts_copilot.py) ran a local shell action with a counter and a fictional marker read from a file. A clean result and corrected retry arrived intact. With the hook active the nonzero command ran once, the marked value was masked and both adjacent words reached the recorder.

The separate capture-only control showed the shell's exit code 1 inside `postToolUse` with `resultType` set to `success`. Both an ordinary nonzero command and a child process returning 1 gave that shape. Without GuardTrellis the recorder saw the synthetic marker. With it the recorder saw `[SECRET]` and the exit indication. This does **not** verify `postToolUseFailure`, cloud sessions or VS Code agent mode. Keep the error and timeout limitations visible.

## Editor checks

[VS Code 1.148.0 host tests](https://github.com/guardtrellis/guardtrellis/blob/0b95564ed09a619e6a7bdbc1b7bae69e51996856/arms/vscode/test/host.cjs) ran in disposable profiles using the original CI VSIX, the locally rebuilt extension and the development extension. The first two completed 21 checks each and the development version completed 22. The same controls applied to each build. The model was never needed.

- **A05.** Privacy masked an address in an unsaved buffer. Secrets masked a credential and retained the email. Audit kept the draft and navigated to a warning. JSON accepted a matching schema and rejected malformed JSON and a type mismatch. Tool required the configured name and valid arguments. A hook install using the SDK-only `legacy-0.2` profile returned 2 with a policy error, leaving the existing configuration unchanged.
- **A09 and A13.** A complete draft survived at 99,999 ASCII characters and at 100,000 emoji (400,000 UTF-8 bytes). Both 100,001 ASCII characters and the emoji input plus one ASCII character (400,001 bytes) produced no draft. The latter exceeds both limits. These checks cannot isolate a byte-only failure at a legal character count. Partial encoded coverage and excessive findings suppressed the entire draft. The original selection and clipboard stayed unchanged during refusals.
- **B17.** The default automatic check located a credential with a zero-width diagnostic after an emoji. Privacy located a replacement email in a saved background document at the correct UTF-16 position. The stale credential disappeared and correction cleared the diagnostic.
- **Compatibility.** In two separate VS Code development sessions, the original extension code and [the reviewed changes](https://github.com/guardtrellis/guardtrellis/tree/0b95564ed09a619e6a7bdbc1b7bae69e51996856/arms/vscode) used an isolated protocol-1 stub. A clean input opened a draft. The stub returned a compact JSON block with an unfamiliar code (`zz_future_detector`) and extra fields. Problems displayed the code and the blocked decision at UTF-16 offset 3 after an emoji and a space. No draft opened, the source stayed unchanged, correction cleared the finding and the next clean draft opened. This tests interface compatibility only. It is excluded from the installed totals.

## Diagnostics

For A18 and B05, install the user hooks in a fresh home. Record fingerprints before and after each `doctor --host … --json` check. The identity, times and hashes of the monitored receipts, binary and configuration were stable during diagnostics.

- The healthy Claude Code 2.1.335 setup reported CLI 0.3.0 and protocol 1. With 2.1.179 on the path the check returned 1 and identified the 2.1.295 minimum. Switching back restored a healthy result.
- Test a missing entry, a duplicate, a change to the timeout and a protocol mismatch individually. Each check exited 1 with a repair. In this disposable profile, rerunning the ordinary installation restored the original JSON structure. Each repeat check returned zero. Investigate unexpected changes before repairing a real setup.
- Ordinary attestation status was unknown. Explicit verification without a verifier returned 1. No signature or provenance is established by this trial.
- Codex CLI 0.173.0 passed the configuration check. Interactive trust remains a separate `/hooks` step. Both user-scope installations were removed at the end. No managed path was tested.

## Offline audit

For A19, deny networking to the local trial process on macOS and confirm a socket connection is refused. Send synthetic Claude Code protocol events directly to the installed CLI. A clean prompt was allowed, a fictional email warned under the default and blocked under Privacy, a successful shell response was masked while preserving context, and invalid JSON produced `event_invalid_json` with exit 2.

Repeat the first five metadata rows until the active file is over 5 MiB, then run the five decisions again. The rotated file contained 22,800 rows from the repeated seed and matched the expected content. The new file held five fresh rows. Only ten decisions were independent. Both files had mode `0600`, with `0700` on the log directory. All rows used the eleven allowed fields. No synthetic input, session identifier, fixture path or matched value appeared in the logs. The denial check found no span positions. This says nothing about client transcripts, editor history or operating-system logs.

## Event replay

For A01, use [the capture helper](../../../tools/capture/capture_hook.py) only in a disposable profile. Pass each named event, host and actual client version to the helper. Run a benign shell turn against loopback. Repeat with a nonzero command on Claude Code and Copilot CLI. Validate each payload against the [candidate schemas](https://github.com/guardtrellis/guardtrellis/tree/864ac38f1d9c05119594b3e6d141535c56693757/docs/spec/hosts) using the candidate's schema loader. Record shapes and aggregate outcomes only, then discard the profile.

| Host | Captures | Events and counts |
| --- | --- | --- |
| Claude Code 2.1.335 | 6 | `UserPromptSubmit` ×2, `PreToolUse` ×2, `PostToolUse` ×1, `PostToolUseFailure` ×1 |
| Codex CLI 0.173.0 | 3 | `UserPromptSubmit`, `PreToolUse` and `PostToolUse` once each |
| Copilot CLI 1.0.119 | 6 | `userPromptSubmitted`, `preToolUse` and `postToolUse` twice each, camelCase |

All 15 matched. For A15, replay one valid capture per distinct event and five invalid inputs per event against `guardtrellis hook HOST --protocol 1 --event EVENT`. The ten valid inputs returned `{}`, no diagnostic and exit 0. Missing fields and a list instead of an object gave `event_bad_shape`, truncated JSON gave `event_invalid_json` and more than 16 MiB gave `event_too_large`. All ten unknown-event replays returned 2 with `event_unknown` and a block for Claude Code or Codex, or denial for Copilot CLI.

| Event on a known route | Reply to each of the other four malformed inputs | Exit |
| --- | --- | --- |
| Claude Code or Codex prompt | Block | 2 |
| Any pre-tool event | Deny | 2 |
| Claude Code result | Replacement and notice | 0 |
| Claude Code failure | Decision with notice | 2 |
| Codex result | Block response | 0 |
| Copilot CLI prompt | Empty object | 2 |
| Copilot CLI result | Replacement | 0 |

The 60 CLI replays establish response shapes, stderr codes and exit status. No model-delivery inference is made from malformed-input replay. The client-failure trials above are separate. No docs-example fixture was promoted to a real capture.

## What still needs evidence

Nine cases still have no qualifying installed row. **A01** has capture-tier results only and still needs the other Copilot shape and Cursor events. **B12–B14** require an authorised Cursor desktop session. **B20** requires the final arm and channel rehearsals. **C01–C02** need independent review and acceptance of the versioned evidence. **D03** requires clean first-use timings and verification on all three operating systems. **D07** needs trials against published guidance and actual downloads. For the remaining variants of partially exercised cases, use the [case definitions](../../../docs/spec/acceptance.md). Re-run after integration and after packaging.
