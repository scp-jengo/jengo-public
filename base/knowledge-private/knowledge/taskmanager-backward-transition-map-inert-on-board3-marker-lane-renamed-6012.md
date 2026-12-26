# TaskManager: BackwardTransitionMap (and every IsGovernedBoard consumer) is inert on board 3 - the GKPQ0H marker lane was renamed

Date: 2026-10-20. Task 6012 (backward move needs no comment), refinement-handler dispatch that arrived AFTER another session had refined and implemented it (PR <github-org>/taskmanager#552). Superseded run, so I verified instead of refining.

## The finding
`BackwardTransitionMap.IsGovernedBoardAsync` is true only when the board carries a lane named `prioritization backlog` (`VerifyGateService.V2GenerationMarkerLaneName`, the GKPQ0H "v2 generation" marker). Board 3 (Jengo Work) was renamed to `prioritize backlog` by task 5738, so on the live board (checked via GET /api/boards/3/swimlanes: lane 1682 `prioritize backlog`, no `prioritization backlog`) the whole map is switched off:
- no edge restriction (acceptance may only go back to Plan),
- no back-step reason comment,
- and every other consumer of the same switch: `ConditionBasedAutoAdvance` (line ~78), `ConfidenceAutomationService` (~347, ~385), `WorkItemsController` skipped-stage preview (~1306, ~1336), the 5255 DoR fence and score gates in `VerifyGateService` (~896, ~986).

Board 3's lanes are also mostly `intake`/`ready` lane kind, and `StepOf` reads the stage from kind + name, so even if the marker came back the stage mapping is the old one. The typed phases (`WorkflowPhases`: Prioritize 10 ... Acceptance 100, Obsolete 110, Draft 5 = custom) are the board's real ordering now.

## Correction of my earlier triage note
`taskmanager-6012-backward-move-reason-gate-skips-admin-override-of-off-map-back-step.md` (comment 30318) assumed board 3 was governed and blamed the admin override of an off-map edge. Wrong premise: nothing was checked on board 3 at all, override or not. That doc's closing line ("legacy boards stay ungoverned by design") was true of board 3 and I did not test it.

## The fix as built (PR #552, not mine)
`CheckMoveAsync` gets a second branch: both lanes in typed phases of the same board, destination phase `SortOrder` lower, neither lane a parking lane (names feedback / blocked / plan blocked / needs input / prioritize input, feedback kind, `lane_type = human-input`), disposal lane (done / obsolete / accept obsolete / archive) or in a `custom` phase (Draft) -> same reason-comment check as the map (`ReasonCommentCheckAsync`, 422 gate `comment`, comment must be by the mover since the task entered its lane). The admin `req.Override` still waives it, like every comment gate. Sprint end writes its own comment before `BlockingFailuresAsync`, so the bulk return to planning still passes.

## Reuse
- Before designing anything that "applies on governed boards", GET the live board's swimlanes and look for the marker lane. Do not infer from the code that a board is governed.
- A rename of a lane that code keys on by name (marker lane, parking lane names) silently disables whole subsystems; grep `V2GenerationMarkerLaneName` / `IsGovernedBoardAsync` before renaming lanes.
- Follow-up candidate (not filed): decide whether board 3 should get the edge map on typed phases too, and whether the other IsGovernedBoard consumers (auto-advance conditions, confidence automation, DoR fence) should key on typed phases instead of the marker lane.

Related: [[taskmanager-6012-backward-move-reason-gate-skips-admin-override-of-off-map-back-step]], 5738 (canonical swimlane names), 5274 (back-step map), 5459 (admin override), 5958 (handler outcome has no correlation id).
