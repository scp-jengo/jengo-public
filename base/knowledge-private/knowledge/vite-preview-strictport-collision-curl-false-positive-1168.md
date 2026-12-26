---
name: vite-preview-strictport-collision-curl-false-positive-1168
description: A local dev-server verification step on the shared orchestration host can silently hit a DIFFERENT concurrent session's server on the same port, even with --strictPort set, because curl checks the port not the process.
---

# vite preview --strictPort collision with a concurrent session's server (task 1168, PR #61)

When independently verifying a PWA service-worker's caching behavior for a review
(owner/passwordmanager, task 1168), the launch sequence was:

```
nohup npx vite preview --port 4173 --strictPort > log 2>&1 &
sleep 3
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4173/   # → 200
netstat -ano | grep ':4173' | grep LISTENING                       # → some PID
```

The `curl` 200 looked like confirmation the server started. It was not: `--strictPort`
had actually failed with `Error: Port 4173 is already in use` (visible only in the
log file), because a **different concurrent session** already had a a client Insights
`vite preview` server bound to that exact port. `curl localhost:4173` doesn't care
which process answers — it happily returned 200 from the OTHER session's app. A
Playwright script driving that URL fetched the wrong app's `manifest.json`
(`"name": "a client Insights"` instead of `"Password Manager"`) and hit repeated
`framenavigated` events (that app's own SW `clientsClaim()`/reload behavior), which
would have been a very confusing false failure if not traced back to its root cause.

**Root cause pattern**: on a shared orchestration host, any command that "picks a
port and starts a server" is racing every other concurrent session doing the same
thing. `curl <chosen-port>` returning 200 proves *a* server answered on that port —
never that *your* server bound it. `--strictPort`/equivalent flags fail loudly, but
only in the launching process's own stdout/log, which nothing forces you to read
before moving on to using the URL.

**Fix applied**: before trusting a port as "my server, ready to use," read the
launching command's own log for an actual bind-success line (or an explicit error),
not just a `netstat`/`curl` check against the port number. If the log shows the port
was already in use, pick a free port (checked via `netstat` beforehand) and relaunch
— don't touch the pre-existing process, since it belongs to a different concurrent
session (same non-negotiable rule as the VERIFICATION GATE's PID-tracking guidance:
only ever kill a PID you yourself launched and confirmed).

**Generalizes to**: any local dev-server spin-up on this shared dev-server host used
for live verification (`npm run dev`, `dotnet run`, `vite preview`, etc.) — the
existing VERIFICATION GATE protocol already says "capture its specific PID at launch"
for the *kill* side; this is the matching gap on the *verify-it-actually-started*
side, before the PID is even meaningful.

See [[dev-server-ip-is-localhost]] for the related shared-host identity
gotcha, and [[clickup-curl-vs-powershell-cross-task-contamination]] for the sibling
"cheap health-check tool answers from stale/unrelated state, not what you think it
checked" failure shape.
