# GuardTrellis website

The public site for [GuardTrellis](https://github.com/guardtrellis/guardtrellis): one static
page (`index.html`) plus `assets/`, published to GitHub Pages by `.github/workflows/pages.yml`
on every push to `main`.

## Run it locally

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

## Custom domain

Add a `CNAME` file containing the domain and point DNS at GitHub Pages (an apex domain gets
GitHub's four A records, a subdomain gets a CNAME to `guardtrellis.github.io`). Then turn on
"Enforce HTTPS" in Settings › Pages.

The three earlier design directions (Interceptor, Redacted, Lattice) are in git history.
