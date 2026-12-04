# guardtrellis-platform

GuardTrellis keeps secrets and personal data out of what AI coding agents read and send.
This repo holds the whole platform: the Python SDK that does all detection, and thin
integrations ("arms") for VS Code, Cursor, Claude Code, Codex and GitHub Copilot that call it.

The repo is private while it is built in four waves, and goes public in Wave 4.

| Path | What it is | Status |
| --- | --- | --- |
| `sdk/` | The `guardtrellis` Python package and CLI: the only place detection logic lives | Imported from guardtrellis/guardtrellis v0.2.1 |
| `arms/` | Editor and agent integrations; UI, packaging and host config only | Wave 2 |
| `docs/spec/` | Host capabilities, decision table, protocol schema, hook CLI | Wave 1 |
| `gates/` | Thresholds and baseline every gate checks | Wave 1 |
| `scripts/` | Readiness score, protected-path and version checks | Wave 1 |

Use the [user acceptance catalogue](docs/spec/acceptance.md) to find each workstream's
user journeys, expected outcomes and evidence requirements.

### Run the acceptance tests

For a fresh checkout of the test branch, run:

```sh
git clone --branch test/platform https://github.com/guardtrellis/guardtrellis-platform.git
cd guardtrellis-platform
```

After each change, run the acceptance checks from the repository root with Git, uv and Python 3.9 or newer available.

```sh
python3 scripts/acceptance.py
```

Open the report path printed at the end, or open `acceptance-reports/latest.md`. Each case shows its local result and any outstanding app trial or operational check. Exit code 0 means the local commands and report checks succeeded. Exit code 1 calls for reviewing the failed or incomplete run. [Reading the report](docs/spec/acceptance.md#run-after-each-change)

To reproduce the separate GuardTrellis 0.3.0 candidate trial, follow [the PR #148 run instructions](docs/acceptance-pr148.md).

Start with [docs/runbook.md](docs/runbook.md) for how work flows, and
[docs/provenance.md](docs/provenance.md) for where each part came from.

```sh
python scripts/readiness_score.py            # today's readiness score
cd sdk && uv sync --group dev && uv run pytest
```

Licensed under Apache-2.0.
