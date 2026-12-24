# Local plugin and editor trials on 24 December 2026

**Keep the integration review open.** The [ledger](../results.csv) adds 42 Claude Code and 20 VS Code observations across ten cases on a local candidate. The [earlier Mac results](2026-12-24-pr148-macos.md) describe [#148](https://github.com/guardtrellis/guardtrellis/pull/148) alone. Do not add the counts together. Two separate installer measurements below describe GitHub’s test merge for #148.

The installed trials used macOS 27.0.1 on Apple silicon and disposable profiles with fabricated content. A pass records the outcome of one variant, including a demonstrated gap. No live provider, store delivery, production signing or release approval was part of the trial.

## Claude Code

Claude Code 2.1.335 used the packaged 0.3.0 executable through a disposable wrapper. A local recorder served scripted model responses and inspected model requests. Run the [plugin tests](https://github.com/guardtrellis/guardtrellis/blob/8a5839e41a6fc6a40b6c19d7264c5be1c29883ad/e2e/tests/test_real_hosts_claude_code_plugin.py) against the plugin folder, the repository root and the extracted plugin ZIP separately. For the two additional local listings only the fixture paths `MARKETPLACE` and `ARM_FILES` changed. The ZIP contained the listing and eight plugin files. Each listing resolved to the same eight files by content, including the licence.

All 14 tests passed on each route. Each run wrote 13 controlled results and checked duplicate installation separately.

| Case | Expected and observed on each route |
| --- | --- |
| B01, B02 | A benign prompt and the corrected prompt reached the recorder. The marked prompt did not. A benign Bash call ran. A marked call left no file. The recorder received benign file text and no protected-file marker. Four requests to disable the plugin were denied and it stayed enabled. |
| B03 | For Read and Bash the recorder saw benign output, then a tool result without the test marker. This comparison did not establish exact replacement text for arbitrary content or cover failed tools. |
| B05 | With the wrapper removed before the prompt, the client reported a prompt-hook error and the recorder saw no model request. With removal delayed until after prompt delivery, the recorder requested Bash and saw a PreToolUse error in the tool result. The file recorded one write before the outage, none during and one after recovery. Both prompt controls also succeeded. |
| A16, A18 | A second install was refused while the plugin was active. With either an explicit disable or no enabled entry, **the recorder received the marked prompt**. Doctor returned 1 and a separate install could proceed. These are deliberate gap controls. |

A missing file by itself would not prove the tool hook ran. The older check could stop at the prompt. Only the revised check proves that the recorder asked for Bash in the outage trial. Tool counts marked unobserved in the ledger cannot be inferred from missing text. The real client needs network access and writes its own state. The trial establishes neither network isolation nor coverage of all filesystem writes.

## VS Code

VS Code 1.148.0 loaded the local `guardtrellis.guardtrellis-vscode` VSIX in separate user data, extension and home directories. Use the [installed editor tests](https://github.com/guardtrellis/guardtrellis/blob/66ae7ff94a41c55a31c43f553222ab40beef38c8/arms/vscode/test/host.cjs) and repeat the following UI actions with synthetic files. This run also used local UI probes for configuration, file positions and the stable installation receipt.

- **B15.** Check Setup used the bundled 0.3.0 CLI and completed a sample check. The stable copy reported protocol 1. All 515 files and the additional receipt matched the expected content. With the bundle set aside inside the disposable install, no fallback, an old 0.2.1 CLI and a relative setting each gave the corresponding repair message. With the bundle present, both bad settings produced a successful sample check with “1 setup problem remains” and the setup report command. None of these five probes placed the stable CLI or wrote hooks. The untrusted folder left commands inactive.
- **B16, B17.** Prepare a plain selection and a marked selection, inspect each preview and discard it. The marked preview displayed only the mask. Discard cleared it and left the source intact. Test rapid edits, saved background diagnostics, the default secrets policy, optional personal data checks and the large-file message. Alternate saves across two files, reverse their order and add a Unicode prefix. The one remaining finding moved to UTF-16 offsets 6 and 3 respectively and cleared on correction. The slower two-file run completed with exit code 0.
- **B18.** Decline initial placement, then cancel explicit placement. Neither wrote the CLI or hooks. Allow placement, cancel before Apply and check that only the verified CLI exists. Confirm the limitations for local Copilot CLI, cloud setup, editor agent mode, unchecked prompts, timeouts and errors. Apply once and check one entry each for `userPromptSubmitted`, `preToolUse` and `postToolUse`. Repeat setup. File content, identity and modification time stayed unchanged. Removing these hooks left only the stable CLI.

No clipboard action, live Copilot session, Windows desktop trial or system-wide Python removal was part of this editor run. Configuration checks give no credit for downstream delivery.

## Build identity

The source preview was a clean local root commit `d44e4515875fa2f452a7a5ee874125aae3f29e9f` with tree `18ab691fcdbd5fd071b79cfa6f7f85026af21181` and 814 tracked files. It is reproducible locally from the public revisions below. It has no public branch. The CLI input was the [standalone build for #185](https://github.com/guardtrellis/guardtrellis/actions/runs/51577536584). We used that exact archive for the editor build and extracted its executable for Claude Code. The ZIP and VSIX came from a dry run using the exported preview tree. The dry-run manifest has no release commit and cannot authorize publishing.

| Apple silicon input | SHA-256 |
| --- | --- |
| CLI archive | `67d148ca73893a22dfe32dea68866dd1fecebd6f23627d95864f30fbbf0ceefb` |
| CLI manifest | `0da3ef9db712bec85366cbc4eadb510d9c76120c11f013bc681933d4a7401025` |
| CLI executable | `fa6982110f0e6ee38ab4946352d8c0c8f2067d352d8a05a0393b03ee9d9659cf` |
| Claude Code ZIP | `3741e1fdc0d7df39900555809f20a1ee0fff4c0ff4e1038c00838896faf5ac82` |
| VSIX | `e35f35f45d5e17551dd3e5cb4ce71e3614cf6712986ff501531f8f25b411f341` |

In a disposable Git index start with `git read-tree` on #148. For each remaining head in order, use its merge base with #148 as the start of `git diff --binary --full-index --no-ext-diff`. Apply that patch with `git apply --cached --whitespace=nowarn`, adding `--3way` only if the cached check fails. Compare `git write-tree` with the tree above. To reproduce the local identifier, use `git commit-tree` with no parents. Set both identities to `GuardTrellis local rehearsal <rehearsal@example.invalid>` and both dates to `1798116255 +0000`. The message is the following list with one space between fields and a final line feed.

```text
#148 1f331326ceb5f87e0ba874cd0026c1a6a79e617e
#160 66ae7ff94a41c55a31c43f553222ab40beef38c8
#161 4dec63cb1c3e5394bbd285723eb067e541562ef4
#171 f47f350f752e4d837e346f6b1702751f8d3ee9fc
#173 7bdbdc1f5d89157c68ca4b2e3e337c6f8864a148
#174 b4e56063b7601b8c604ddd621b47a4612949e8c2
#176 1d8c7495e3ab3e9b9c7f96da343c5b1b3dfd52ea
#177 6c3abe80d4a4efcb6fa7b557ad8dd8e12b61f8fe
#178 eebb4f0e1adc31109c20e2e368b8faf2fcfd1e91
#179 eaf219d16430e1f3b60cb894a3101fa9e69634c2
#180 81d81592758b3d026efd81417c9301a9ba87fcea
#181 3d3efec0cd49a12bae6ab535ef227bb43c73f434
#182 2b47e63f5bfb7da4d6bbc63dc10f6cfb0566373c
#183 2b42891162f44b8ffa2329f515edaad851eaf5b7
#184 0b5cdeda7a14b521114b93f2da454f2137403529
#185 6e4d047108cb96c250b6c46c4a80da9059945004
#186 8a5839e41a6fc6a40b6c19d7264c5be1c29883ad
```

## Offline install timing

These two operations used GitHub test merge `7c5bcd8c9fb65d304bd2c3b0331affe244375a45` alone. Its tree matched [the #148 head](https://github.com/guardtrellis/guardtrellis/tree/1f331326ceb5f87e0ba874cd0026c1a6a79e617e). The [installer probe](https://github.com/guardtrellis/guardtrellis/blob/1f331326ceb5f87e0ba874cd0026c1a6a79e617e/scripts/evidence/install.py) prepared each archive before timing. In a fresh home, the installer used locally pinned checksums and skipped attestation. The probe connected Claude Code, invoked the written prompt hook directly, checked that a synthetic secret was blocked without echo and confirmed no Python or uv executable was on PATH before or after.

| System | Seconds to block | Archive SHA-256 |
| --- | ---: | --- |
| macOS arm64 | 1.10 | `2f3a9aa8506e58834e95658db1704626726f8508dd5d1b1a2cce02f25b18e6ee` |
| Linux arm64 container | 1.43 | `2e32f798bd834da422a47c381698a2c5c550ad53c1531fe15e77e7bcec478fa2` |

Each producer report describes one operating system. Keep them separate. The timed portion excludes preparation, a public download and signature verification. This test did not exercise a real Claude Code session or a benign prompt control. Native Windows and the full clean-machine release journey remain open.
