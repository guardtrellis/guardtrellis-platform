# GuardTrellis website

This is the static preview for [the platform review](https://github.com/guardtrellis/guardtrellis/pull/148).
The Python SDK quickstart is usable now. The agent guides describe a candidate. Keep each
claim tied to a host version, operating system, action and [observed result](https://github.com/guardtrellis/guardtrellis-platform/blob/609d25b/tests/acceptance/runs/2026-12-22-pr148-macos.md).

## Review locally

Open `index.html` directly or run `python3 -m http.server 8000 --bind 127.0.0.1`
and open [the local site](http://127.0.0.1:8000). No build, external fonts or analytics
are required. The three examples use fixed, fictional data. Core content and all
installation commands remain accessible without JavaScript.

Run `python3 -B -m unittest discover -s tests` to check local links, fragments, assets,
sitemap, metadata and the public draft form. The Pages workflow runs these checks before
staging the site. Run the optional browser suite with Node and a temporary test directory.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" --ignore-scripts --no-save playwright@1.62.1 axe-core@4.14.1
"$deps/node_modules/.bin/playwright" install chromium
NODE_PATH="$deps/node_modules" node tests/browser.cjs
```

To use a local Chrome installation, set `VISIBLE_TEST_BROWSER` to the executable path
and skip the Chromium download. The browser suite blocks external requests and uses a
mock clipboard. It checks layout at ten widths, runs axe at two sizes and exercises the
examples, filters, copy controls, selection of an operating system and the public draft.
Also inspect the pages with a keyboard and a screen reader before publication.

## Before publishing

- A push to `main` publishes through GitHub Pages. Keep this change in review until the
  site, support route and scope are approved. A preview is not a beta invitation.
- Compare the version in `sdk.html` with the published package and run the example
  in a clean environment. Recheck commands, removal and the limits in `integrations/`
  against the exact packages being offered. Revisit `releases.html` and `privacy.html`.
- Refresh the compatibility rows, evidence dates, `assets/site.js` examples, `llms.txt`,
  `sitemap.xml` and social preview together when support changes.
- `preview.html` offers a local copy or a link to a **public** issue draft. GitHub receives
  the selected options when the link is opened. A visitor must submit the issue separately.
  The site has no mailing list, private inbox, customer database or automatic submission.
- Keep the staging allowlist in `.github/workflows/pages.yml` narrow. Do not put reports,
  local test profiles or private feedback in the published folders.

The IBM Plex Latin font subsets are served locally. Their SIL Open Font License texts
are included in `assets/fonts/`. The site uses IBM Plex Sans and Sans Condensed from
Fontsource 5.3.1 and Mono from 5.3.2.
