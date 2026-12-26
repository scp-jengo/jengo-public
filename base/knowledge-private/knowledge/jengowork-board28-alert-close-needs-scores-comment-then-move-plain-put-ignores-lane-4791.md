---
title: Closing a board-28 alert to acceptance needs scores + a same-account comment + POST /move; a plain PUT of swimlaneId is ignored. Also: unref'd interval kills a worker, report path is relative to report.directory
source: JengoWork board 6 task 4791 (jengo-registry-machine PR #5, jengo-live-meeting PR #90), 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [jengowork, board-28, watchdog, lane-gates, node-worker, process-report, powershell]
relevance_to_jengo: any machine that opens and closes JengoWork tasks must use the gated move sequence; the old buildagent watchdog.py helper (PUT swimlaneId) no longer moves anything
---

- Native API (`/api/items`, Bearer from vault): `PUT /api/items/{id}` accepts title/description/scores but IGNORES `swimlaneId`.
  Moving 420 (needs input) -> 430 (acceptance) took, in order: PUT with `value`, `effort`, `intentConfidence`, `implementationConfidence`,
  `reviewConfidence` set (gates: scores to leave needs input, review_confidence to enter a testing lane); a comment by the SAME account via
  `POST /api/v2/task/{id}/comment` with the Bearer token (`/api/items/{id}/comments` is 405); then `POST /api/items/{id}/move {swimlaneId}`.
  `C:\buildagents\_agents\watchdog.py` `tm_herstel_taak` still assumes the PUT moves the lane: likely broken the same way (not changed).
- The repo copy of the dev-server watchdog files was stale (4 services missing) and the JengoKnowledge entry used keys the script never reads
  (`healthUrl`/`type`/`restart`), logging `DOWN: JengoKnowledge ()` every 5 min. A services.json entry without `url` is a silent DOWN-flood.
- Node: in a worker thread an `unref()`'d `setInterval` is the only thing keeping it alive, so the worker exits at once; unref the Worker
  from the main side instead. `process.report.writeReport(file)` reads `file` as relative to `process.report.directory` once that is set
  (absolute path -> errno 22). `Debugger.enable` replays `scriptParsed`, collect scriptId->url or stack frames come back with empty urls.
  A worker can capture a blocked main thread's JS stack via `inspector.Session().connectToMainThread()` + `Debugger.pause`.
- PowerShell 5.1 watchdog testing: scratch folder via an env override (`WATCHDOG_BASE`), a listener that accepts and never answers = `hung`,
  an unused port = `refused`. Done on the real board with throwaway services, tasks left as `[hersteld]` (4808-4811).

Related: [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (same comment-before-move gate on agent moves).
