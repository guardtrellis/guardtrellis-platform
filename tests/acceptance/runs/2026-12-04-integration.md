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
