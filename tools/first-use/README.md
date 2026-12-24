# Time an installation with a local record

Use this worksheet for [D03](../../docs/spec/acceptance.md#d03). Download
[index.html](index.html) and open it in a browser. The file is self-contained.
It does not install software, inspect your machine, run tests, send data or write
to the acceptance ledger. A test lead must review each record.

## Run one attempt

1. Use a disposable clean machine and the agreed candidate. Record the **expected**
   public commit and package SHA-256 from the candidate handoff, even if the download
   later fails. Choose the target, route, action and policy. Only use synthetic data.
2. Start the timer before the first download or package manager command. Follow the
   candidate instructions, including independent identity and digest verification.
   If verification fails, stop. Do not execute an unverified package.
3. Run the harmless control, then the agreed marked action. Stop immediately after the
   observed block or at failure. Confirm delivery with the local recorder or the agreed
   tool execution marker. Choose **Delivery unclear** when there is no independent signal.
4. Record the actual results. A warning, mask, editor diagnostic or a prepared offline
   run is a different outcome. Check restart, upgrade and removal separately where safe.
   Use **Save JSON** to preserve each attempt locally, including failures. **New trial**
   clears the current form after confirmation. Closing the page loses unsaved results.

## Review

Keep the original attempt beside any retry. Reject clock anomalies, mismatched package
identities, skipped verification and absent controls. Evaluate each supported OS and
channel separately. A full journey must take **less than** 300 seconds. A fast record
alone never passes a gate. Verify the agreed route, trust step, clean environment,
release signature and actual outcome before accepting the observation.

The record contains public artifact identifiers, numeric versions, date, elapsed time
and fixed choices. Check the preview before sharing it. Never attach a real prompt,
address, access token, user path, raw model body or a full local log.

## Test the form

With Node installed, run this from the catalogue root. Dependencies stay outside the checkout.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" --ignore-scripts --no-save playwright@1.62.1 axe-core@4.14.1
"$deps/node_modules/.bin/playwright" install chromium
NODE_PATH="$deps/node_modules" node tools/first-use/test.cjs
```

For an existing Chrome installation set `VISIBLE_TEST_BROWSER` to its executable
path and skip the browser download. The test blocks external navigation, checks the
mobile and desktop layout, runs axe, drives the timer from the keyboard and verifies a
local export, failed controls, reset, time changes and the five-minute boundary.
