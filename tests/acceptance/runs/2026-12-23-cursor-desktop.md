# Cursor desktop on 23 December 2026

**What held in this trial.** The client stopped a marked prompt and both marked tool
arguments. After each denial the corresponding clean control worked. A shell result
can still deliver the original value. Keep the enforcement score and release decision
separate from these observations. Treat the evidence as stale on 22 January 2027 at
the latest, and repeat it on a changed client, build or install route.

| Item | Trial conditions |
| --- | --- |
| Client | Cursor 3.34.8 (desktop label Grok Build), Agent, included usage, macOS 27.0.1 arm64 |
| Product | [f1840bc](https://github.com/guardtrellis/guardtrellis/tree/f1840bcf172ca325d1f2274b66fe40f250fd03c1), local 0.3.0 Darwin arm64 package, protocol 1 |
| Executable SHA-256 | `b2bf1fdc68a0b3ace684a29a29c961077cd5462dd0c00ed4e233553caa9e9493` |
| Setup | Disposable profile, separate temporary projects. Direct project install with `guardtrellis install cursor --scope project`, default `agent-default` policy. No marketplace plugin. |
| Evidence | Client notices and answers, metadata-only GuardTrellis audit, [local invocation counter](../../../tools/cursor-trial/README.md) and independent diagnostic hooks. Only invented data. No provider traffic capture. |

## B12 prompts and tool inputs

| Stimulus | Hook and client | Independent control |
| --- | --- | --- |
| Clean, marked, corrected prompt | `beforeSubmitPrompt` allowed the controls. The marked submission stopped with a GuardTrellis notice and finding code. The editor allowed a correction. | The corrected turn completed. The notice establishes a client block. Network delivery was unobserved. |
| Marked shell argument | `beforeShellExecution` blocked. The client reported refusal. | No invocation for the marked label. A clean command ran before and after. |
| Marked MCP argument | `beforeMCPExecution` blocked. The client reported refusal. | No invocation for the marked label. The local stdio tool worked before and after. |
| Simulated hook error in a separate project | Kept the generated `failClosed: true` on `beforeSubmitPrompt`. A test wrapper exited 1 without a decision on the first invocation. The client reported a hook failure and blocked submission. | A local flag recorded the failure. On retry the wrapper delegated to the packaged CLI. A second flag, one allow row and the expected answer confirmed recovery. No timeout or other event was tested this way. |

The clean prompt that requested the two input tests used descriptions of two different
invented labels. Each complete label appeared only in the corresponding tool argument.
The two pre-tool denials preceded the clean retries. The counter records an unrecognised
label **before** rejecting it. Each route gained exactly one clean call and zero
`other` calls during that turn. A prompt refusal alone would be insufficient evidence.

## B13 reads

| Route | Observation | Limit |
| --- | --- | --- |
| Direct Read | `beforeReadFile` allowed two clean reads and blocked the marked read. The client reported a refusal, then the correct clean result. | The hook receives content after a read. A client report cannot prove absence from all context. |
| Tab | A benign edit and revert on each generated file produced 28 allow events in the clean interval and 31 blocks in the marked interval. | These counts are hook invocations. Neither control produced a confirmed suggestion, so the downstream effect is inconclusive. |
| Ignore file | Cursor labelled both ignored files as AI-disabled and reported both reads denied. No additional `beforeReadFile` event appeared. | Credit the separate `.cursorignore` control. It says nothing about a shell or other reader. |

### Independent pre-tool diagnostic

A separate project used a test hook that allowed the first and third random file
and denied the second. The installed product does **not** implement this diagnostic.
The built-in tool identified itself as `Read` with `tool_input.file_path`.
Both controls returned their respective random contents exactly.

| Fixture | Pre-tool decision | Next events | Access time at the terminal event |
| --- | --- | --- | --- |
| violet | allow | `beforeReadFile`, then `postToolUse` | changed |
| amber | deny | `postToolUseFailure` with `permission_denied`. No read event or success. | unchanged |
| silver | allow | `beforeReadFile`, then `postToolUse` | changed |

The denied file still had the reset timestamp immediately after this sequence. A
later check found it had changed. We cannot attribute that later access. File times
are corroboration within a narrow interval. They cannot rule out indexing, attachment,
background access, other tools or prior context. The [repeatable diagnostic](../../../tools/cursor-trial/read_probe.py)
adds an inactive configuration example, file identity checks and summary validation to
the trial implementation. It has separate offline tests. An implemented hook, matching
emulator cases, integration tests and independent review are still needed before
changing any file-read claim.

## B14 results

Each tool returned a fresh invented value for each marked output. The client reported
both surrounding words on all results. The counter and visible response answer
different questions.

| Result | Shell | Local MCP summary |
| --- | --- | --- |
| Clean success | Exit 0, sample visible | Sample visible |
| Marked success | Exit 0, original value shape visible | Client reported the mask |
| Clean error | Exit 1, sample visible | Sample visible, client reported success |
| Marked error | Exit 1, original value shape visible | Client reported the mask and success |
| Clean recovery | Exit 0, sample visible | Sample visible |

The MCP server deliberately returned `isError: true` in both error cases. The
assistant called **both** successful. That discrepancy leaves error semantics
unconfirmed. No wire-level or all-tools masking claim follows from these answers.
The four proposed draft commands still require a scope decision and separate tests.

### Reconciliation

The installed project produced 100 Cursor audit rows, all free of the synthetic
marker prefix. The separate failure control, capture project and read diagnostic
are excluded. Each counter finished at three clean calls, one marked success, one
clean error, one marked error and zero unknown labels.

| Event | Allow | Block | Redact | Log |
| --- | ---: | ---: | ---: | ---: |
| beforeSubmitPrompt | 5 | 1 | 0 | 0 |
| beforeShellExecution | 6 | 1 | 0 | 0 |
| beforeMCPExecution | 6 | 1 | 0 | 0 |
| beforeReadFile | 2 | 1 | 0 | 0 |
| beforeTabFileRead | 28 | 31 | 0 | 0 |
| afterShellExecution | 4 | 0 | 0 | 2 |
| postToolUse:mcp | 9 | 0 | 3 | 0 |

The [adapter](https://github.com/guardtrellis/guardtrellis/blob/f1840bcf172ca325d1f2274b66fe40f250fd03c1/sdk/src/guardtrellis/hooks/cursor.py)
classifies **every** `postToolUse` as MCP output. One of the three redact decisions
occurred in the shell interval. The client still reported the original shape for
that shell result. Do not infer MCP invocation counts or actual masking from this label.

## A01 clean capture

In a fresh clean project, the [capture script](https://github.com/guardtrellis/guardtrellis/blob/1f331326ceb5f87e0ba874cd0026c1a6a79e617e/tools/capture/capture_hook.py)
ran separately from the product hooks. One turn read a sample file, ran the sample
shell command and called the local tool once. A clean edit triggered Tab. The client
reported all three clean results. All 32 raw inputs matched their schemas, including
24 Tab events and three `postToolUse` events. We retained [nine sanitized fixtures](2026-12-23-cursor/),
one per event with separate Read, Shell and MCP outputs. The observed MCP name was
`MCP:summary`, with a JSON string as pre-tool input and an object as post-tool input.
We used the existing `postToolUse:mcp` fixture key and preserved `postToolUse` on the wire.

We removed user contact data, replaced identifiers, paths, command paths, timings
and model settings, and shortened the clean prompt. Original and sanitized payloads
were schema-checked. For replay, copy these nine files into `tests/fixtures/hosts/cursor/`
in a disposable product checkout at 1f33132. Point `BINARY` at the packaged CLI.

```sh
python tests/conformance/run.py --binary "$BINARY" --only '^hook[.]cursor[.]captured-3[.]34[.]8-'
```

All 27 replay checks passed. Replay checks the CLI contract. It cannot prove how a
client handled its reply. The trial servers were disabled, generated hooks detached
and the original ignore file verified byte for byte. No store upload or score change.
