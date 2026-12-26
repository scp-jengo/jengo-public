# a client project: WordPress's own `?ver=` cache-busting query string defeats an already-correct 1-year Cache-Control

**Task:** JengoWork 2209 (Repo consolidatie + PageSpeed fixes — deploy + vervolgacties)
**Date:** 2026-09-07

## Finding

The recurring "static assets only cache 4 hours, PageSpeed wants ~1 year" complaint on
a client project.com is usually diagnosed (including in this task's own original description)
as "needs server-side Cache-Control headers via Nginx/Apache config" — implying the origin/CDN
has no long-TTL policy at all. That diagnosis is wrong, or at least incomplete.

Live check on `assets/css/combined.css`:

```
curl -sI ".../combined.css"                    -> Cache-Control: public, max-age=31536000, immutable
curl -sI ".../combined.css?ver=1788742918"      -> Cache-Control: max-age=14400
curl -sI ".../combined.css?_cb=<random>"        -> Cache-Control: public, max-age=31536000, immutable
```

The origin/Cloudflare **already** sends a correct 1-year immutable Cache-Control for these
static asset paths — but only for requests with no query string (or an unrecognized one).
`wp_enqueue_style()`/`wp_enqueue_script()` append a `?ver=<version>` query string to every
asset URL by design (WordPress's own standard cache-busting mechanism), and that exact
query string is what routes the request to a shorter (4h) rule instead of the long one. The
webp/png image assets showed the same 4h Cache-Control (also served with a version-like
query string context via the theme, though images specifically don't carry `?ver=`).

## Why this matters

This flips the fix from "get someone to add server config" to "there's a real tradeoff to
choose between, and one option needs no new access at all":

1. **Add a Cloudflare Cache Rule / origin rule that ignores the query string** for cache-key
   and TTL purposes on these asset paths. Purely additive, doesn't touch how WP versions
   files, safest option — but needs Cloudflare dashboard/API access, which does not exist
   anywhere in this project's vault (see [[a client project-cloudflare-cache-masks-shipped-fixes-979]]
   — the matching, still-unresolved gap on the *edge-cache-purge* side of the same problem).
2. **Change how WordPress versions these specific files** (e.g. stop passing `?ver=`, or move
   to filename/path-based cache-busting) so the request naturally matches the already-correct
   long-TTL rule. Works with zero new access, but is a real tradeoff: any future edit to that
   file won't reach a returning visitor's browser until the cache naturally expires (up to a
   year) unless the filename/version scheme is remembered to change too. This is exactly the
   failure mode versioned cache-busting exists to prevent.

Given the risk asymmetry (browsers silently serving a year-stale stylesheet is a real,
hard-to-notice production bug if forgotten), this session did **not** unilaterally pick
option 2 — routed to `needs input` with both options named, recommending option 1.

## How to apply

On future a client project (or any Cloudflare-fronted WordPress site) "cache TTL too short"
tasks: don't assume "no Cache-Control policy exists" from a single plain curl. Test the SAME
path with and without its normal query string before concluding server config is missing —
the policy may already be correct and only shadowed by WP's own versioning query string.
