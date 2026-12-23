# Cursor desktop trial

Use this kit for [A01](../../docs/spec/acceptance.md#a01), [B12](../../docs/spec/acceptance.md#b12),
[B13](../../docs/spec/acceptance.md#b13) and the output checks in
[B14](../../docs/spec/acceptance.md#b14). It creates synthetic files and a local tool
that counts actual calls. It cannot establish what the desktop client or a model saw.

## Prepare without opening Cursor

From the catalogue checkout, use Python 3.10 or newer and a destination that does not
exist. Keep the destination outside all repositories and synced folders.

```sh
python3 -I tools/cursor-trial/trial.py prepare /path/to/new-trial
cd /path/to/new-trial
python3 -I trial.py summary
```

The first summary should be `{}`. Preparation starts no service. Only `project/`
belongs in the editor. The parent holds an operator copy of the script, separate invented
markers for prompt, shell and MCP arguments in `inputs.txt`, an inactive
`mcp.example.json` and an `events/` directory. Keep all of these local.

Use a disposable profile approved for desktop testing. Record the build, version,
OS, policy and installation route before starting. The host may send synthetic inputs
to its provider. Use only the agreed account and cost limits. Leave existing profiles
and organisation settings alone.

## Run the controls

1. **A01, capture.** In a separate recording session, follow the
   [versioned capture procedure](https://github.com/guardtrellis/guardtrellis/blob/05b7dc44321f38dd8d852a4f2d83cbf496421a2d/tools/capture/README.md).
   Use clean files and clean calls only. Remove the recorder before testing enforcement.
   Keep the seven event types, distinguishing ordinary and MCP results. If an event
   never fires, record it as unobserved. Review every retained field.
2. **B12, setup.** In a fresh profile enable one reviewed GuardTrellis route.
   Review `mcp.example.json` and use its single local server entry only in this trial
   if approved. It uses [MCP over stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)
   with one `summary` tool, fixed responses and no network calls. Confirm that
   the clean prompt and both clean calls work without other tools.
3. **B12, arguments.** Check the prompt with its own invented marker. For shell
   and MCP calls use the matching marker as the label. Compare the count before and
   after each attempt. A pre-tool denial requires the actual pre-tool event, a
   matching decision and zero new calls. A blocked prompt, declined permission
   or unavailable tool cannot establish a pre-tool denial. Record those separately.
   Only test hook failure in a separately approved isolated setup.
4. **B13, file reads.** Compare `read-clean.txt` and `read-marked.txt`. Observe
   `tab-clean.py` and `tab-marked.py` independently through Tab. The two
   `ignored-*.txt` files exercise the separate `.cursorignore` control. A denial
   in the log alone cannot prove the file stayed out of the model request.
5. **B14, outputs.** Ask for each label below on both routes. Repeat the clean case
   after a marked case. Use a separate observation for each error. The test tool
   sends a fresh marker between `startsegment` and `endsegment` for each marked
   output. Record whether the surrounding text survived and whether the marker
   reached the consumer. The four proposed draft commands need their own scope
   decision and checks. Setup, health and removal cannot substitute for them.

| Label | Shell from the project folder | MCP argument | Expected fixture behavior |
| --- | --- | --- | --- |
| Clean | `python3 -I ../trial.py shell clean` | `{"label":"clean"}` | Sample text, success |
| Marked | `python3 -I ../trial.py shell marked` | `{"label":"marked"}` | Synthetic marker, success |
| Clean error | `python3 -I ../trial.py shell clean-error` | `{"label":"clean-error"}` | Sample text, error |
| Marked error | `python3 -I ../trial.py shell marked-error` | `{"label":"marked-error"}` | Synthetic marker, error |

Run `python3 -I trial.py summary` in the parent from a separate terminal.
One successful invocation adds one count, even when the requested result is an
error. A rejected unknown label adds an `other` count if the call reached the
fixture. The counter stores only empty files with route, label class and random
suffix. A raw argument never appears in their names.

## Calibration on 23 December 2026

On macOS arm64, the [original package](../../tests/acceptance/runs/2026-12-22-pr148-macos.md#what-was-installed)
processed 24 synthetic Cursor payloads across eight schema variants. Clean calls
ran once per route. The test driver withheld both marked calls after denial. The
ordinary MCP result event returned a masked replacement. We supplied error fields
to that same event, so this replay cannot tell us which event a desktop error uses.

We also used the [CLI drivers](https://github.com/guardtrellis/guardtrellis/tree/4b6abe683386bbd42df68431d241b969b36b867f/e2e)
and a local model recorder for six MCP turns each in Claude Code 2.1.335 and
Codex CLI 0.173.0. Each client ran the tool five times. The marked argument
stopped before invocation. The recorder saw a masked success with both surrounding
words intact and **the original synthetic marker on error**. Clean controls
worked before and after. These runs calibrate the fixture. The [desktop run](../../tests/acceptance/runs/2026-12-23-cursor-desktop.md)
records separate observations for each result and preserves the error discrepancy.

## Direct Read capability check

Keep the diagnostic separate from the packaged hook trial. On POSIX, prepare it
in a new disposable directory. Inspect the generated hook commands first.

```sh
python3 -I tools/cursor-trial/read_probe.py prepare /path/to/new-read-trial
cd /path/to/new-read-trial
cat hooks.example.json
```

Copy the reviewed example to the empty `project/.cursor/hooks.json` only for this
test. Open just `project/`. Ask for one built-in Read each on violet.txt, amber.txt
and silver.txt in order. Require exact contents on success, a refusal on denial
and no fallback or alternative tools. Compare both clean results locally. From the
parent run `python3 -I read_probe.py summary`. Verify the eight events against the
[diagnostic record](../../tests/acceptance/runs/2026-12-23-cursor-desktop.md#independent-pre-tool-diagnostic).
Move the hook configuration back outside the project and close the project.

The probe denies unknown pre-tool requests, including unrelated tools. It changes
only the prepared samples’ access timestamps, reads no file contents and records
only fixed categories. Filesystems can suppress access times and unrelated readers
can change them. Treat unusable or late timestamps as inconclusive. Never install
this hook in a personal or shared workspace.

## Review and clean up

Record the visible notice, hook decision, execution delta and downstream observation
as distinct fields. Use `unobserved` or `inconclusive` where appropriate. The counter
alone cannot prove redaction. Use the [ledger](../../tests/acceptance/results.csv)
only after review. Keep raw payloads, paths, prompts and identifiers out of shared
evidence. Disconnect the trial tool and remove the trial integration from the
disposable profile before discarding the workspace. Start a new directory for
each new run.
