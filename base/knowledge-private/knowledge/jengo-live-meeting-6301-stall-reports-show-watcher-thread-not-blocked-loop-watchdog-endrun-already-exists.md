# Jengo Meet stalls (task 6301): the stall reports cannot show the root cause, and the watchdog already does end + run

Date: 2026-10-23. Refinement pass on JengoWork board 28 (Infra & Deploy Alerts), host <dev-server-ip> (= the dev server itself, so it was diagnosable live).

## What the ticket assumed, and what the dev server showed

| Ticket claim | Reality (read live) |
|---|---|
| Root cause is "visible in the javascriptStack of the diagnostic reports" | It is not. `C:/meeting/lib/event-loop-monitor.js` writes the report from a **worker thread** (`process.report.writeReport` at line ~102), so `javascriptStack` is the watcher's own `Timeout._onTimeout` frame in every report. The blocked main thread is never in it. |
| The main-thread stack is saved separately | Only when `inspector` `Debugger.pause` is answered, and V8 only honours a pause at the next JS statement, i.e. AFTER the block ended. The 3 sets that have a `*-main-stack.json` show `processTimers` / the monitor's own `console.warn`, not the blocking call. 10 of 13 sets have no stack file and no note at all (worker never reached the note write). |
| Watchdog treats "task running but port dead" as UP and only does run | `C:/ops/watchdog/watchdog.ps1` (since the 4791 work) already classifies `hung (timeout)` / `refused` as DOWN and does `schtasks /end` then `/run`, then re-checks after 30 s. |

## What actually failed on 2026-10-23 (watchdog.log, server local time = UTC+2)

- 11:23:12 `DOWN ... hung (timeout) - restarting`; 11:23:53 `STILL DOWN after restart`. `server.log` has **no** `=== server start ===` at 11:23, so the first `/run` never launched the server. The task has `MultipleInstancesPolicy=IgnoreNew` and `/end` returns before the old instance is fully gone, so a `/run` straight after `/end` can be ignored. Unproven: Task Scheduler operational history is disabled on this host (`Get-WinEvent` finds nothing).
- 11:28:07 second attempt: a start is logged at 11:28:09 but it never printed `[db] ... indexed` or `Jengo Meet draait`; a manual end/run at 11:30:18 replaced it and booted fully.
- Total outage ~7 min, ~10 min of transcript lost (`rooms rehydrated 1 live meeting(s)` shows the room survived the restart).

## Stall population (server.log since 2026-09-09)

1,766 `[stall]` lines, 420 of 10 s or more. 111 of the long ones report `rss` under 20 MB with 0 live meetings (up to 66 s): a working set that small on a process with a 36 MB heap means it was paged out, i.e. host pressure, not application code. Same window: C: at 1.5% free (KRITIEK flag), ~30 node + 5 claude processes, 12 of 24 GB RAM free. The other 309 long stalls have a normal rss and coincide with a live meeting (better-sqlite3 is synchronous; jengo.db 177 MB + 71 MB WAL).

## Lessons (reusable)

1. A diagnostic report written from a watcher thread documents the watcher. To catch a synchronous block you need either timing wrappers around the suspect calls (slow better-sqlite3 statements with SQL text + duration) or a CPU profile that spans the block; `Debugger.pause` after the fact does not work.
2. Before taking a ticket's "the watchdog only does run" at face value, read the deployed script (`C:/ops/watchdog/watchdog.ps1`) and the log lines around the incident. The deployed copy is byte-pinned to `jengo-registry-machine/ops/dev-server/watchdog`.
3. `schtasks /end` followed immediately by `/run` on a `MultipleInstances=IgnoreNew` task is a race; wait for the old process and the port to be gone first.
4. `process.memoryUsage().rss` in a stall log line is a cheap host-pressure signal on Windows (it is the working set): 1-6 MB next to a 20-40 MB heap = paged out.

## Side finding (not fixed here)

The watchdog alert-close step fails with HTTP 422 for `jengo-live-meeting` and `lango` on every 5-minute pass (watchdog.log ~1 MB of `ALERT: close failed`), so `[hersteld]` alert tasks stay in `needs input` (e.g. board 28 tasks 5356, 5442, 5925, 5971, 6250).

Related: board 28 task 4791 (event-loop monitor + alert, done), `dev-server-disk-maintenance-and-watchdog-versioned-in-registry-machine-ops-3832.md`.
