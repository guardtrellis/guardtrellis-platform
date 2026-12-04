# Acceptance coverage of the platform review

Use this index with [the acceptance catalogue](spec/acceptance.md) and [per-variant evidence](../tests/acceptance/results.csv). The IDs refer to the 28 November platform plan, pp. 30–34. Every item below is assigned for verification. A mapping alone leaves the finding open for acceptance. The gate reviewer links the actual run or owner decision before recording a disposition in C06.

## Platform review

| Finding | What the reviewer needs to establish | Acceptance cases |
| --- | --- | --- |
| F1 | Each policy acts correctly on ordinary PII, mixed findings and overflow. | [A02](spec/acceptance.md#a02), [A03](spec/acceptance.md#a03), [A12](spec/acceptance.md#a12) |
| F2 | Supported mixed versions retain protection during staged publishing. | [D05](spec/acceptance.md#d05) |
| F3 | A desktop install can find the verified binary with no shell setup. | [A16](spec/acceptance.md#a16), [A20](spec/acceptance.md#a20), [B15](spec/acceptance.md#b15) |
| F4 | Codex result replacement, trust and native/hosted tool limits are independently observable. | [B06](spec/acceptance.md#b06)–[B08](spec/acceptance.md#b08) |
| F5 | Claude read paths, successful results, original errors and timeouts have separate evidence. | [B02](spec/acceptance.md#b02)–[B05](spec/acceptance.md#b05) |
| F6 | A change to what grades the work needs independent review and the appropriate code owner. | [A22](spec/acceptance.md#a22), [D09](spec/acceptance.md#d09) |
| F7 | Source licence, retained notices and pinned squashed imports have owner evidence. | [A22](spec/acceptance.md#a22), [D10](spec/acceptance.md#d10) |
| F8 | Changes to shared code pass on a combined revision. | [A10](spec/acceptance.md#a10), [A12](spec/acceptance.md#a12), [A22](spec/acceptance.md#a22) |
| F9 | Protocol v1 correctly handles new codes, positions and limits. | [A05](spec/acceptance.md#a05), [A13](spec/acceptance.md#a13), [B20](spec/acceptance.md#b20) |
| F10 | A missing measurement prevents a wave gate from advancing. | [C07](spec/acceptance.md#c07), [D09](spec/acceptance.md#d09), [D12](spec/acceptance.md#d12) |
| F11 | Measured latency includes a real packaged process start. | [A21](spec/acceptance.md#a21), [C05](spec/acceptance.md#c05) |
| F12 | Host claims reflect the actual observation available for that surface. | [C02](spec/acceptance.md#c02), [C07](spec/acceptance.md#c07) |
| F13 | Weak values, documented examples and benign identifiers retain useful behavior. | [A06](spec/acceptance.md#a06), [A07](spec/acceptance.md#a07), [A14](spec/acceptance.md#a14) |
| F14 | Supported representations, known misses and partial coverage are reported accurately. | [A08](spec/acceptance.md#a08), [A09](spec/acceptance.md#a09) |
| F15 | Cursor ordinary reads, Tab reads and shell output have separately evidenced limits. | [B13](spec/acceptance.md#b13), [B14](spec/acceptance.md#b14) |
| F16 | Copilot crash, timeout and shared collaborator/cloud setup each have a result. | [B10](spec/acceptance.md#b10), [B11](spec/acceptance.md#b11) |
| F17 | Managed controls survive changes covered by the protected-file policy. | [A17](spec/acceptance.md#a17), [A18](spec/acceptance.md#a18) |
| F18 | The imported prototype and every source revision can be reconstructed. | [A22](spec/acceptance.md#a22), [D10](spec/acceptance.md#d10) |
| F19 | The longest supported value survives chunking and span conversion. | [A08](spec/acceptance.md#a08), [A10](spec/acceptance.md#a10) |
| F20 | The SDK upgrade explains new defaults and the release has a verified publisher. | [A04](spec/acceptance.md#a04), [D04](spec/acceptance.md#d04), [D10](spec/acceptance.md#d10) |
| F21 | Native Linux arm64 and the glibc floor are exercised and Windows signing prerequisites have an owner. | [A20](spec/acceptance.md#a20), [C08](spec/acceptance.md#c08) |
| F22 | Store rehearsal establishes the publisher identity and end-user install route. | [B20](spec/acceptance.md#b20), [D04](spec/acceptance.md#d04) |
| F23 | Counts can be reproduced from pinned inputs on clean environments. | [A06](spec/acceptance.md#a06), [A22](spec/acceptance.md#a22), [C05](spec/acceptance.md#c05) |
| F24 | Pinned representative files and non-ASCII cost cases contribute real measurements. | [A14](spec/acceptance.md#a14), [A21](spec/acceptance.md#a21) |
| F25 | User diagnostics, rotated logs and host transcript claims describe their respective boundaries. | [A19](spec/acceptance.md#a19), [D07](spec/acceptance.md#d07) |
| F26 | Installation routes and scopes produce exactly one invocation. | [A16](spec/acceptance.md#a16), [A18](spec/acceptance.md#a18), [B11](spec/acceptance.md#b11) |
| F27 | Current Copilot surfaces are named and evidenced independently of the retired harness. | [B09](spec/acceptance.md#b09), [B18](spec/acceptance.md#b18), [D07](spec/acceptance.md#d07) |
| F28 | The structure guard detects a planted duplicate in an arm, including TypeScript. | [A22](spec/acceptance.md#a22), [B20](spec/acceptance.md#b20) |
| F29 | The owner can see cost, blockers and the correct decision deadline at a gate. | [A22](spec/acceptance.md#a22), [D08](spec/acceptance.md#d08), [D09](spec/acceptance.md#d09) |
| F30 | Old issues, project links, listings and upgrades lead users to the successor. | [D11](spec/acceptance.md#d11) |
| F31 | Background editor scans honour defaults and size limits and clear stale findings. | [B17](spec/acceptance.md#b17) |
| F32 | Published diagrams, listings and security-model descriptions agree with event-level evidence. | [D07](spec/acceptance.md#d07) |

## Prototype review

P01–P18 index the original review rows in source order. P01–P14 cover code. P15–P18 cover tests and packaging. Each needs a linked regression run or an explicit owner disposition.

| ID | Regression to verify | Case |
| --- | --- | --- |
| P01 | Exhausting the encoded pass reports incomplete coverage. | [A09](spec/acceptance.md#a09) |
| P02 | The approved wrapped-text fixture has the recorded detection and spans. | [A08](spec/acceptance.md#a08) |
| P03 | Supported combining and control character fixtures retain original positions. | [A08](spec/acceptance.md#a08) |
| P04 | The normalised view and its eligibility check agree on the supported escape forms. | [A08](spec/acceptance.md#a08) |
| P05 | Literal and interpreted JSON escapes have distinct, correct outcomes. | [A08](spec/acceptance.md#a08) |
| P06 | Weak JWT-like and Google-key-like cases receive the documented action. | [A07](spec/acceptance.md#a07) |
| P07 | Ordinary assignments, environment lookups and prose stay usable. | [A07](spec/acceptance.md#a07), [A14](spec/acceptance.md#a14) |
| P08 | Contextual vendor findings keep their benign lookalike unflagged. | [A07](spec/acceptance.md#a07) |
| P09 | PII uses the same source-span guarantees across supported representations. | [A08](spec/acceptance.md#a08) |
| P10 | Payment-context controls distinguish a card from an ordinary bare identifier. | [A06](spec/acceptance.md#a06), [A07](spec/acceptance.md#a07) |
| P11 | The 257th finding produces the surface-specific overflow outcome. | [A12](spec/acceptance.md#a12) |
| P12 | Scanner errors have a defined delivery outcome on default and opt-in paths. | [A15](spec/acceptance.md#a15), [C03](spec/acceptance.md#c03) |
| P13 | An incomplete key envelope cannot consume unrelated following text. | [A08](spec/acceptance.md#a08), [A10](spec/acceptance.md#a10) |
| P14 | The connection scanner's input limit and the engine's chunked path remain distinguishable. | [A10](spec/acceptance.md#a10), [A11](spec/acceptance.md#a11) |
| P15 | BOM and CRLF regressions remain in their historical group when reporting new coverage. | [A04](spec/acceptance.md#a04), [A08](spec/acceptance.md#a08) |
| P16 | A representative lockfile with real-world hash shapes passes through the public engine. | [A11](spec/acceptance.md#a11), [A14](spec/acceptance.md#a14) |
| P17 | Non-ASCII and ASCII workloads are measured against the published budget. | [A21](spec/acceptance.md#a21) |
| P18 | Package version and changelog describe the release that changes defaults. | [A04](spec/acceptance.md#a04), [D01](spec/acceptance.md#d01) |
