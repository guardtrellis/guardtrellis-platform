# Detector and engine integration trial, 4 December 2026

The local test checkout combined engine [7ff4f42](https://github.com/guardtrellis/guardtrellis-platform/pull/17) and detector [949cd6e](https://github.com/guardtrellis/guardtrellis-platform/pull/15) with the acceptance changes. The scanner import conflict was resolved by retaining the detector catalogue imports and the engine's cap-handling imports. The runner recorded local test revision `de92d1915b921a214c8bc78ae170cb71f78fc891`. The product was executed with CPython 3.12.0 on macOS 27.0.1 arm64. This result describes the pinned detector corpus, not an installed agent or a production release.

## A14 pinned distributions

From `sdk/`, run `python evaluation/readiness_v2/run.py --report /tmp/gt-readiness-report.json --out /tmp/gt-readiness-evidence.json`. The default-profile run exited 0, checked the hashes of 52 pinned public source distributions, and reported no corpus drift or triage problems.

| Measurement | Observed | Acceptance |
| --- | ---: | --- |
| Curated benign findings | 0 | Zero findings |
| Default blocking findings per 100,000 lines | 0.93 | At most one, every block triaged |
| Total selected lines | 3,224,735 | Retain denominator |
| False positives per 100,000 lines | 0.0 | Report separately |
| All optional detectors, blocking findings per 100,000 lines | 3.566 | Informational, outside the default gate |

The separate [application-repository slice](https://github.com/guardtrellis/guardtrellis-platform/issues/20) and the [dense benign URI case](https://github.com/guardtrellis/guardtrellis-platform/issues/19) remain open requirements.

## A10 surrounding text

The initial locally combined revision `d3635a66862d8b345ce7b843eed72ae87dee78b5` failed the existing fixed-seed engine property. A complete marked span at a chunk boundary consumed benign trailing text. The acceptance branch adds public-entry regressions for complete and incomplete envelopes, long and short bodies, and mixed delimiters.

## A09 and A12 together

On the candidate before the scanner correction, `be7b18725cef9db807bb9d36ae843b3ab99860e8`, the 255-finding control passed. At 256 and 257 findings the SDK omitted the partial-coverage notice. On `dee973fa2ff4edbc159fd2fc6c973036bbb322db` all three variants and all five A10 tests passed (eight passed, 19 deselected). The detector/engine candidate includes the scanner-side fix. The standalone engine branch skips the three cases when the new detection module is absent.

Run from the integrated checkout's `sdk/` directory:

```sh
python -m pytest -q tests/contracts/test_acceptance_policy.py -k 'a09_a12 or a10'
```

The tests specify the starting state, data, expected deliverable text and finding codes. They inspect the public SDK decision. User notices, tool invocations and model traffic were unobserved.

## Combined regression run

Tested `9377fb0b222e70dea044c3e302717fb7795e3653` on the local `fix/acceptance-integrated-candidate` branch. The full SDK suite reported **3,421 passed, three skipped and 23 expected failures**. The three skips are documented historical Stripe cases. The expected failures belong to the pending hook and version commands. The historical VS Code bridge comparison ran using guardtrellis-VScode commit `b9e0d2c2a44ac50023abf852241b8651b378f27a`. All **62 platform tests** passed, as did SDK Ruff checks, formatting and mypy.

The immediately preceding full combined run failed the detector catalogue's exact-code check. The combined candidate now explicitly classifies the engine's scan-budget and overflow findings and retains exact coverage of emitted codes. The corresponding catalogue and engine checks passed on the revision above.

Reproduce with the locked development, build and observability dependencies. Run `python -m pytest -q` in `sdk/` with `GT_REQUIRE_SPEC=1` and `GT_VSCODE_RUNTIME` set to the pinned bridge's `runtime/policy.py`. Run `python -m pytest -q tests/platform` at the repository root. The suite uses fabricated and local observations. Native packaged-hook timing, host enforcement, release-signing and store evidence remain outstanding.

A final A14 rerun on the same combined revision also exited 0. It reproduced zero curated benign findings and 0.93 default blocking findings per 100,000 lines across 3,224,735 lines, with zero triaged false positives per 100,000 lines.
