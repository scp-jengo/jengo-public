---
title: Meeting server "crash loop" is the watchdog killing a frozen or still-booting server every 5 minutes (task 5956)
source: JengoWork task 5956 (board 6, Jengo Meet) refinement, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [ops, watchdog, jengo-live-meeting, dev-server, event-loop, node, restart-loop, diagnostics]
relevance_to_jengo: any "service keeps going down and restarts do not help" ticket on this dev server; the ticket's own causal story (stalls kill the process, fix = worker threads) was wrong, and the real loop was findable from two logs already on the box
---

## What the ticket claimed

"Event-loop stalls (2-36 s) under live transcription kill the service; restarts race each other." Proposed fix: move whisper/embedding off the main thread, add a single-instance lock, point the watchdog at a real health URL, check `npm install`.

## What the logs say (checked 2026-10-19, `C:\ops\watchdog\watchdog.log`, `C:\meeting\logs\server.log`, `C:\meeting\diagnostics`)

1. **The stall monitor never kills anything.** `lib/event-loop-monitor.js` only logs and writes reports ("nothing here may ever take the server down"). The 36 s freeze at 15:11 ended on its own and transcription continued.
2. **The watchdog does the killing.** `watchdog.ps1` (every 5 min, SYSTEM) probes `http://localhost:3221/` with a 10 s timeout; no answer = `hung (timeout)` = `schtasks /end` + `/run`. A freeze longer than 10 s that overlaps the probe turns a recoverable freeze into a kill, and the live meeting's in-memory state is dropped.
3. **The restart then fails its own check.** After the restart the watchdog waits 30 s and probes again. The server opens its port only after: open DB, `backfillAll` over every transcript, retention sweep, then `server.listen`. That can outlast 30 s, so the check says "STILL DOWN", and the next 5-minute pass sees `refused` and kills the half-booted instance again. Counts for this service since 9-9: 100 restarts (18 hung, 82 refused), 63 "STILL DOWN after restart", 37 recovered; 14 restarts on 19-10 alone.
4. **A manual `schtasks /run` can race the watchdog** (server.log starts at 15:22:50 and 15:23:08; watchdog restart at 15:23:06). There is no single-instance lock.
5. **The freezes are chronic and look host-side, not code-side.** Every run since the monitor shipped (4-10) logs freezes of 2-258 s, many with `0 live meeting(s)`. In the Node diagnostic reports: CPU use between two reports 52 s apart was only 1.8 s, the sampled main-thread stacks sit in trivial code (`formatTranscriptWindow`, a `statSync`), pageFaults.IORequired runs to 2.8 million per process, free RAM was 0.7 GB at one freeze. Windows logged NTFS corruption (events 55/98 on C:) at 12:00 on 19-10. Treat as a host starvation hypothesis to measure, not a fact.
6. **Two ticket items were non-issues:** `node_modules` matches `package-lock.json` for every dependency; the root URL answers 302 (any non-502/503/504 answer counts as alive), so the watchdog does detect freezes.

## Side finding: the alert close step is broken

`Close-Alert` in `watchdog.ps1` PUTs value/effort/intentConfidence but no urgency. Since the board now requires urgency (score gate), every close returns HTTP 422 (logged every 5 min), so "[hersteld] Service down: jengo-live-meeting" alerts stay in `needs input`. The task 4791 review already warned: "if the board's gates change, the close step will log ALERT failures and keep retrying". See [[jengowork-board28-alert-close-needs-scores-comment-then-move-plain-put-ignores-lane-4791]].

## Reusable technique

To tell a CPU-bound event-loop block from a starved process, diff `resourceUsage.userCpuSeconds` / `kernelCpuSeconds` / `pageFaults` between two `process.report` files of the same pid, and read `*-main-stack.json`: a long stall with ~zero CPU growth and a stack in a tiny sync call means the process was not running, so worker threads would not help.

Also: a liveness probe with a short timeout plus a post-restart wait shorter than the real boot time converts any transient stall into a restart loop. Probe policy needs (a) several failures over time before a kill and (b) a boot grace keyed on process age.

## Connections

[[meeting-502-dead-vs-hung-iis-win32-status-12029-vs-12030-and-watchdog-alert-gap-4791]], [[watchdog-reverse-proxy-gateway-error-masks-crash-as-alive]], [[dev-server-disk-maintenance-and-watchdog-versioned-in-registry-machine-ops-3832]], memory note on the dev-server bugchecks (host instability).
