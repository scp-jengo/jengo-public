---
title: meet.example.com 502 - telling a dead backend (host reboot) from a hung one with the IIS sc-win32-status, and why the watchdog never alerted (task 4791)
source: JengoWork task 4791 (board 6, Jengo Live Meeting), investigation 2026-10-02
type: discovery
date_integrated: 2026-10-02
tags: [ops, iis, arr, 502, watchdog, jengo-live-meeting, dev-server, diagnostics]
relevance_to_jengo: any "X on this dev server shows 502" ticket; the report's own theory ("the hosting provider", ".NET app") was wrong and the real cause was findable in minutes from logs already on the box
---

## The question the ticket asked

"502 mid-meeting: .NET crash or the hosting provider proxy? Is the watchdog covering it? Add alerting." Both premises were wrong: jengo-live-meeting is a **Node.js** (Express + better-sqlite3) app at `C:\meeting`, started by scheduled task `Jengo-Meeting-Server` -> `run-server.cmd`, and `meet.example.com` resolves to this machine (IIS site 8, ARR rewrite -> localhost:3221). the hosting provider is not in the request path. See [[maendeleo-meeting-502-two-webconfigs-and-unregistered-service]] and [[dev-server-is-localhost]].

## The discriminator: IIS log `sc-win32-status` on the 502.3 lines

`C:\inetpub\logs\LogFiles\W3SVC<siteId>\u_exYYMMDD.log` (UTC timestamps, buffered - the tail can lag by many minutes). Every ARR 502 is `502 3`; the win32 column says which kind:

| win32 | meaning | what it was |
|---|---|---|
| 12029 `CANNOT_CONNECT` | nothing listening on 3221 | host rebooted (bugcheck 0x1A/0x3F) or process not started yet; requests fail in 4-10 s |
| 12030 `CONNECTION_ERROR` | connection accepted, then dropped abnormally | node was **hung** (alive, never answering); every pending request died at the same instant - the moment the watchdog killed node. `time-taken` up to 230 s gives the true start of the hang |

On 2026-10-02 the 22:59-23:03 outage was 12030 (all failures stamped 21:03:24 UTC = the `schtasks /end`), the 12:09-12:14 one was 12029 (box rebooted 12:08:36). `server.log` agrees: a hang shows normal output, then silence, then `^C` + `=== server start ===` from the watchdog; a crash shows an error + `=== server exited N ===`; a reboot shows neither (cmd died with the box).

Cross-check recipe: `Get-WinEvent System 41/1001/6008` for reboots, then line each watchdog `DOWN:` timestamp up against them. Of 24 DOWN events 23 Sep - 2 Oct, 15 followed a bugcheck reboot (16 bugchecks in 10 days, see memory dev-server-bugcheck-0x1a-3f-crashes), 1 was a deploy (`MODULE_NOT_FOUND`, exit 1), 4 were reboot-free silent stalls. The hang cause is unproven; better-sqlite3 is synchronous and `jengo.db` had a 71 MB WAL next to an 86 MB DB.

## Watchdog coverage - what is and is not true

- `jengo-live-meeting` IS in `C:\ops\watchdog\services.json` (url `http://localhost:3221/`, taskName `Jengo-Meeting-Server`); the 5-min SYSTEM task `Jengo-Service-Watchdog` restarts it. "Recovered on its own in ~2 min" was this watchdog.
- It only **logs**. Nothing reaches board 28 (Infra & Deploy Alerts). The only thing that does is `C:\buildagents\_agents\watchdog.py` (build agents, not services): creates a board-28 item in lane 420 (needs input) and moves it to lane 430 (acceptance) with a `[hersteld]` title prefix on recovery, plus a WhatsApp to the owner, state in `_watchdog.json`. That is the pattern to reuse.
- The post-restart check waits a fixed 15 s; node needs 20-30 s here (WAL + re-index of 69 meetings), so a healthy restart is logged `STILL DOWN` and the next pass logs `RECOVERED` (or nothing).
- The `JengoKnowledge` entry uses `type`/`healthUrl`/`restart` keys that `watchdog.ps1` does not read (it reads `url`/`taskName`/`serviceName`). `Test-Alive $null` throws -> DOWN every 5 minutes, "restart" is a no-op. Any alert hooked on DOWN must fix that entry first or it floods.
- Data loss window = the outage itself: the transcript is persisted per segment (`liveRooms.persistRoom`), so only the audio uploaded while the server was unreachable is gone (22:59:02 -> 23:04:19). Clients do not buffer/retry audio.

## Process lessons

- The ticket body was written by the meeting extractor from a spoken remark ("problem in Vimex"); a spoken guess about the layer at fault is a hypothesis. The logs already on the box settled it without touching anything.
- The refinement description cap (2485 chars) forces the evidence into a comment; put the diagnosis in the comment and keep the description a spec.

Outcome: task refined (not fixed) - alerting + post-restart wait + stall diagnostics specced, value 8 / effort 5 / intent 78 / risk 30; no live changes made, because the watchdog runs as SYSTEM for every service and deserves review.

## Connections

[[maendeleo-meeting-502-two-webconfigs-and-unregistered-service]] - same server, earlier incident (service unregistered)
[[watchdog-reverse-proxy-gateway-error-masks-crash-as-alive]] - the 502/503/504 handling already in Test-Alive
[[dev-server-disk-maintenance-and-watchdog-versioned-in-registry-machine-ops-3832]] - where the watchdog scripts are versioned
[[whatsappbridge-watchdog-self-alert-blind-spot-853]] - same "watchdog can only log" class
