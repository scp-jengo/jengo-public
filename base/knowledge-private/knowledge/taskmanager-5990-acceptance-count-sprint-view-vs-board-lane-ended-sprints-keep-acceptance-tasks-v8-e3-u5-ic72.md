# TaskManager 5990: acceptance count 7 (sprint view) vs 23 (board) - triaged V8 / E3 / U5 / IC72

Date: 2026-10-20. Board 3 (Jengo Work), prioritize-backlog handler pass. No code written, no PR.

## Finding (hypothesis, not confirmed)
- Board `Lane` header (`frontend/src/BoardView.tsx`, `lane-count`) shows `items.length` for ALL tasks in the lane.
- Sprint views (`SprintsView.tsx` info bar, `SprintInspector.tsx`) only count tasks with a membership in THAT sprint.
- `SprintLifecycleService.cs` (~line 333, "decision B"): on sprint end, tasks that reached acceptance-or-beyond KEEP their
  SprintId; only earlier-stage tasks are returned to the plan lane. So acceptance tasks of ended sprints stay in the
  board's Acceptance lane forever (until a human accepts them) but are invisible to the current-sprint count.
- Likely gap 23 - 7 = 16 = old acceptance work still waiting for a human. Not a data bug; an unlabeled scope difference.
- NOT found: the exact widget that shows "7" in the sprint view. Verify on the live board before building.

## Open fork for the implementer
Label only ("7 this sprint / 23 total") vs also surface the stale acceptance tasks (a filter or a count of older-sprint
acceptance work). Related: the "on sprint end, auto-return non-acceptance tasks" feature ticket (5988).

## Trap re-confirmed (see taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md)
- `PUT status=prioritized` on board 3 -> HTTP 400 with body `status 'prioritized' does not exist on this list` (not JSON).
- `PUT status="prioritize ready"` works and cascades straight to `schedule backlog` (the real Prioritized lane); an
  intent_confidence of 72 (< threshold 80) did NOT leave an advance hold this time.
