# JengoWork API: hung backend causes silent TLS-connects-but-never-responds outage (task 299)

## What happened

On 2026-08-27, while finishing task 299 (seo-god, Sprint Planner "Missing
websiteId in URL" fix), `<internal-url>` became
completely unresponsive for at least ~10 minutes of real wall-clock time
across 8+ separate `curl` attempts (varying `--max-time` from 10s to 60s,
spaced out with real waits in between, not a tight retry loop).

## Diagnostic signature — how to recognize this fast

A plain `curl -v` to the site's root shows the failure is **application-level,
not network-level**:

```
* Established connection to tasks.a client project.com (<server-ip> port 443) ...
* using HTTP/1.x
> GET / HTTP/1.1
> Host: tasks.a client project.com
...
> Request completely sent off
* Operation timed out after 10002 milliseconds with 0 bytes received
```

TCP connects, TLS/ALPN handshake completes, the HTTP request is sent — and
then nothing. No response headers, ever, no matter how long `--max-time` is
raised. This rules out DNS, TLS, firewall, and routing problems; it points
squarely at the backend web process being hung/deadlocked (or its worker
died without the listener releasing), so IIS (or whatever front-end) accepts
the connection but the app never answers.

Confirmed NOT a general host/network outage: general internet
(`https://www.google.com`, `https://api.github.com`) both returned 200
instantly the whole time, and plain `http://<server-ip>/` (no hostname,
port 80) answered a fast 404 — so the box itself is up and at least one
listener on it is healthy. Only the specific HTTPS site for
`tasks.a client project.com` was hung.

Notable: this IP is the **same IP** documented elsewhere as the
a client Insights test server (see CLAUDE.md repo-mapping table) — this
machine hosts multiple sites via IIS, and JengoWork/tasks.a client project.com
is one of them.

## Why this matters more than a single-task blocker

Every TODO/review/backlog agent session on every board depends on reaching
this exact API to fetch task state, post comments, and change status. If it
is hung, every concurrently-running orchestration session is silently
failing to report back at the same time, not just this one — this is a
systemic outage, not a per-task fluke. A session hitting this should not
spend its whole budget diagnosing/retrying past a couple of minutes once the
TLS-connects-but-no-response signature is confirmed.

## How to apply

1. Detect fast: a single `curl -v --max-time 10` against the API root is
   enough to distinguish "hung backend" (connects, sends, times out with 0
   bytes) from "DNS/network down" (fails to resolve/connect) or "normal
   slowness" (eventually responds, just slow).
2. Don't loop retries indefinitely burning session budget — 3-4 spaced
   attempts (a couple of minutes total) is enough to confirm persistence.
   This session spent far more than that before recognizing the pattern was
   stable, not transient.
3. The real implementation work (code fix, tests, git push, GitHub PR) is
   entirely independent of this outage — GitHub and local git operations are
   unaffected. Finish and push that work regardless; do not let a JengoWork
   outage block getting the code shipped.
4. Do not attempt to remotely administer the server (restart an app
   pool, etc.) without documented access/authorization in the session — this
   session had none. Treat it as an external blocker to report, not to fix.
5. Once the API is unreachable for a confirmed, non-transient stretch, stop
   trying to post the ClickUp/JengoWork comment or change status via the API
   — there is nothing else to retry into. State the situation plainly in the
   final report to the human instead of silently giving up or fabricating a
   "posted successfully" claim.
