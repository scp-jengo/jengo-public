---
title: Python urllib.request silently follows redirects, defeating a 301-redirect-chain verification check
source: task 2983 review session (seo-god, example.com WordPress duplicate-post cleanup)
type: pattern
date_integrated: 2026-09-09
tags: [verification, python, urllib, redirects, wordpress, review-protocol]
relevance_to_jengo: Any review or implementation task that requires machine-verifying "old URL A now 301-redirects to canonical URL B" (SEO cleanup, slug migration, dedup) is a recurring task class — this is the specific tool trap that silently defeats that exact check.
---

# Python urllib.request silently follows redirects, defeating a 301-redirect-chain verification check

## Core Claims
1. `urllib.request.urlopen(url)` (and `requests.get(url)` with its default `allow_redirects=True`) transparently follows HTTP redirects and returns the FINAL response — `r.status` after the call is the status of the page the browser would end up on, not the status of the URL you actually requested.
2. When batch-verifying a redirect chain ("does old URL A correctly 301 to canonical URL B, and is B itself 200?"), this default makes every correctly-redirecting URL indistinguishable from a URL that was never a redirect at all — both report `status == 200`.
3. `curl -I` (no `-L` flag) does NOT follow redirects by default and reports the true first-hop status — the discrepancy only appears when someone reaches for a Python script (for batch/loop convenience) after having correctly used curl for a one-off spot check.

## Key Concepts
- **First-hop status vs. final status**: the status code of the exact URL requested, vs. the status code after the HTTP client's redirect-following logic finishes walking the chain. Nearly every high-level HTTP client library defaults to reporting the latter.
- **Redirect-chain verification**: a specific, common review/QA task shape — confirm N old/duplicate URLs each redirect (301) to one canonical URL, and that the canonical URL itself is live (200). This requires the FIRST-hop status per URL, not the final one.

## Architecture / Mechanism
`urllib.request.urlopen()` internally installs an `HTTPRedirectHandler` in its default opener chain, which intercepts any 301/302/303/307/308 response and re-issues the request against the `Location` header, recursively, until it reaches a non-redirect response or a redirect loop is detected. The caller never sees the intermediate hop's status or headers unless they inspect `r.url` (the final URL) after the fact and infer a redirect happened by comparing it to the URL they originally requested — but even that inference breaks down for a HEAD request through `urlopen`, since the redirected-to URL's OWN status is also 200, collapsing the distinction between "A redirects to B" and "A never redirected, it just happens to serve the same content as B."

`http.client.HTTPSConnection` (the lower-level stdlib client `urllib.request` is built on) has no such behavior — `conn.request("HEAD", path)` + `conn.getresponse()` returns exactly the first-hop status and `Location` header, with zero follow-up requests issued.

## Implications for Jengo
- Never use `urllib.request.urlopen()` or `requests.get()` with default settings to verify a redirect-chain claim. Use one of:
  - `http.client.HTTPSConnection`/`HTTPConnection` directly (`conn.request("HEAD", ...)`, read `r.status` and `r.getheader("Location")`)
  - `requests.get(url, allow_redirects=False)`
  - `curl -I` (no `-L`) — fine for a one-off spot check, but slower to batch-script than the above
- This bug produces a FALSE POSITIVE for "something is broken" (a batch of 26 correctly-redirecting URL families all appeared to have "2 live posts" instead of "1 live + 1 redirect"), not a false negative — so the failure mode is "wastes review time chasing a phantom bug," not "misses a real one." Still worth catching immediately: a wrong diagnosis here could have wrongly sent a fully-correct task back to `todo`.
- General principle this reinforces: when a scripted verification check produces a result that CONTRADICTS an earlier, simpler manual check (in this case, `curl -I` without `-L` had already shown correct 301 behavior for 2 sample URLs before the Python batch script was written), trust the simpler/lower-level tool and treat the higher-level one as suspect — re-derive the higher-level script using the same underlying mechanism as the tool that was already trusted, rather than assuming the batch script's broader coverage makes it more authoritative.

## Connections to Existing Knowledge
- Sibling to the large "headless verification" pattern library already indexed in `jengo-system-private/CLAUDE.md` (the `Browser MCP / Playwright` section) — same family of "don't trust a convenient default, verify what the tool is actually doing" lessons, just for redirect-chain checks specifically rather than browser rendering.
- Relevant to any future SEO/WordPress dedup or URL-migration task review (see `jengo-knowledge-private/knowledge/live-test-env-synthetic-drift-reproduction-verify-sync-fix.md` for the broader "verify live data claims against ground truth, not prior comments" pattern this sits inside).

## Actionable Takeaways
- When writing a Python script to verify "does URL A redirect to URL B", start with `http.client` or `requests.get(..., allow_redirects=False)`, not `urllib.request.urlopen()`/`requests.get()` defaults.
- If a batch script's result contradicts an earlier spot-check with a lower-level tool (curl, `http.client`), suspect the batch script's tool defaults first before concluding the spot-check was unrepresentative.
