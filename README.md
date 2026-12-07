# GuardTrellis website

The public site for [GuardTrellis](https://github.com/guardtrellis/guardtrellis). It's static
HTML, published to GitHub Pages by `.github/workflows/pages.yml`.

The site is in review right now. There are three design directions, each a self-contained page:

| Path | Direction |
| --- | --- |
| `/a/` | Interceptor: a security console with a live hook audit log |
| `/b/` | Redacted: a declassified case file |
| `/c/` | Lattice: the woven shield as a live threat map |

`/` links to all three. Every page carries `noindex` until a direction is chosen.

## Run it locally

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

## Publishing

1. One-time setup by an admin: Settings › Pages › Source: **GitHub Actions**.
2. Push to `main`. The `pages` workflow publishes the site.
3. Custom domain: add a `CNAME` file with the domain, and point DNS at GitHub Pages (an apex
   domain gets the four A records, a subdomain gets a CNAME to `guardtrellis.github.io`).
   Then turn on "Enforce HTTPS" in Settings › Pages.

## After the review

- Keep the chosen direction and delete the other two.
- Remove `noindex`, and add social preview images and a sitemap.
- Pin the workflow's actions by commit SHA, as the main repo does.
