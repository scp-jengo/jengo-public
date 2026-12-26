---
title: jengo-agi's /api/intake/task has no board field at all - silent default is real but currently dormant
source: task 3835 backlog session, 2026-09-23, TaskManager
type: discovery
date_integrated: 2026-09-23
tags: [jengo-agi, task-intake, board-routing, taskmanager, jengowork]
relevance_to_jengo: answers a recurring "why do tasks land on the wrong board" question with a code-verified mechanism, not a guess.
---

# jengo-agi's /api/intake/task has no board field - silent default is real but currently dormant

## Core Claims

1. `TaskIntakeService.IntakeRequest` (jengo-agi/Services/TaskIntakeService.cs) has no
   listId/board field at all. A caller of the raw HTTP endpoint `POST /api/intake/task`
   cannot specify a target board even if it wanted to.
2. `CreateTaskAsync(request, targetListId)` falls back, when `targetListId` is null, to
   `TaskIntake:ClickUpListId` config, and if THAT is empty (confirmed empty in the live
   `appsettings.json`), falls back further to `ClickUp:ListIds[0]` - one hardcoded board,
   silently, with zero error or warning field in the response.
3. Every INTERNAL caller inside jengo-agi (AutoDeployService, VersionTrackingService,
   SecurityScanService, BranchReconciliationService) already passes `project.ListId`
   explicitly as `targetListId` - none of them can hit the silent default. The only path
   that can hit it is a caller of the bare HTTP endpoint with no per-call target.
4. The one confirmed live consumer of the endpoint (jengo-live-meeting's ClickUp filing
   path, `fileDraftTask` in server.js) already knows about this gap - its own code
   comment names it - and deliberately leaves `JENGO_AGI_INTAKE_URL` unconfigured so the
   path is opt-in/unused today. Its PROVEN path is JengoWork filing instead, which does
   take a per-item `boardId` (task 3049, shipped).
5. So the gap is real and would silently misroute the moment anything else calls the
   endpoint without a board - but it is not actively firing right now.

## Implications for Jengo

- The fix the owner independently proposed on this task ("a mechanical restriction that
  prevents this unless absolutely required") maps directly onto making the board
  mandatory: add a listId/boardId field to `IntakeRequest` and reject (400) instead of
  defaulting when no target exists anywhere (no request field, no config).
- This is a different bug class than the JengoWork-side concurrency cross-contamination
  bug (task 3065, see `jengowork-task-create-put-concurrent-cross-contamination.md`) -
  that one is a TaskManager/JengoWork server bug under concurrent load; this one is a
  jengo-agi client-side missing-parameter design gap. Both can produce the same visible
  symptom ("task landed on the wrong board") but need separate fixes.

## Connections to Existing Knowledge

- Extends the original task 3835 technical note's candidate B (was "checked 2026-08-12",
  now code-confirmed with the exact call chain and the fact all internal callers are
  already safe).
- Sibling to `jengowork-task-create-put-concurrent-cross-contamination.md` (candidate C,
  same task's technical notes).
