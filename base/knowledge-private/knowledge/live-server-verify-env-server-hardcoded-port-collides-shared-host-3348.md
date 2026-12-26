---
title: Live-verify via a repo's .env.server hardcoded PORT can silently hit a different already-running process on this shared dev box
task: 3348
repo: <github-org>/jengo-web
date: 2026-09-14
---

## What happened

Reviewing task 3348 (jengo-web robots.txt + X-Robots-Tag + CORS fix), I wanted to
independently live-verify the PR's own claimed curl results rather than just trust them
(per the review protocol's verification-gate spirit). I copied `backend/.env.server` into
the PR worktree (`<jengo-root>-web-3348`) and started the built server with
`node dist/server.js`.

`.env.server` hardcodes `PORT=3220`. My server bound successfully (log showed the full
startup sequence, DB seed, "Jengo Web http://localhost:3220"), and `netstat` confirmed a
`node.exe` process with the exact right command line (`backend\dist\server.js` from my
worktree path) LISTENING on 3220.

Curling `localhost:3220/robots.txt` returned the OLD behavior — the SPA `index.html`
shell, no `X-Robots-Tag` header, `Access-Control-Allow-Origin: *` — i.e. exactly what the
PR was supposed to have fixed. For a moment this looked like a real regression: the PR's
own code (which I'd already read line-by-line and confirmed correct) appeared to not be
taking effect at runtime.

Re-running against a different, deliberately scratch port (edited `.env` to `PORT=39351`,
confirmed free via `netstat` first) produced exactly the expected NEW behavior — real
robots.txt text, the header present, CORS restricted to the pinned origin. The 3220
result was stale/wrong; the 39351 result was correct.

## Root cause (partially confirmed, not fully)

After killing my first server, `netstat` showed 3220 was *already* re-occupied by a
DIFFERENT PID than mine moments later — i.e. something else on this shared orchestration
host independently uses port 3220 for jengo-web (very plausibly another session's own
worktree test run, or a leftover process from the automated deploy-watchdog / a colleague
session's dev instance). It's unclear whether my first `node.exe` actually bound 3220 at
all, or whether Windows/Node let two processes coexist briefly (SO_REUSEADDR-style
behavior) and the pre-existing listener answered my curl requests first. Either way, the
practical lesson holds regardless of the exact OS mechanism.

## Lesson

When live-verifying ANY repo whose `.env`/`.env.server`/config hardcodes a PORT, do not
trust results from that port on this shared dev host without first confirming via
`netstat -ano | grep :<port>` that nothing else already owns it, or — cheaper and more
reliable — just override PORT to an obviously-unused high port (e.g. 39xxx) in a scratch
`.env` copy before starting the server for verification. Getting the OLD/wrong behavior
back is not proof the fix is broken; it may mean you're talking to someone else's already-
running process on the same port. Always re-verify PID ownership (`tasklist`/command line)
AND use a scratch port for anything you intend to treat as ground truth for a review
verdict, the same discipline already established for shared `/tmp` paths in
[[shared-tmp-curl-output-race-on-orchestration-host]].

## How this generalizes

Any task requiring "boot the app locally and curl it" on this dev server should:
1. Never trust the repo's own default/committed dev port blindly.
2. `netstat -ano | grep :<port>` before AND after starting your own instance.
3. Prefer a scratch port explicitly, especially for repos (like jengo-web) that are also
   part of Jengo's own live self-hosted stack and may already have a persistent instance
   running on this exact box.
