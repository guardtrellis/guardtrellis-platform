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
