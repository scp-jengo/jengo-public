# TaskManager 6057 - phase-structure edits are an unguarded bypass of every phase-keyed gate

Triage pass 2026-10-20 (board 3, prioritize lane, score-first): scored V5 / E5 / U3 / IC75, comment 30483, landed `schedule backlog`. No worktree, PR or code.

## What is true on develop (verified, read-only)
- Since WF-4 (5808) the score, DoR/DoD, sprint, version gates and (with PR #564 / task 5943) the commercial checkpoint resolve a lane through its phase row: `PhaseTypeGates.GateKind` / `StageOf` / `ExitsPhaseForward` (type + SortOrder).
- Every write that changes that structure checks only `RequireFullAsync`: `BoardsController.CreatePhase`, `UpdatePhase`, `DeletePhase`, `ReorderPhases`, `PutWorkflow` (retype / reorder / delete a phase, move a lane), and `UpdateSwimlane` with `PhaseId`. Structure edits and gate-protected moves are therefore not tied together by any rule.
- The existing lane-name guards (`TransitionGraphGuard.CheckLaneWriteAsync`, `CommercialGate.CheckLaneWriteAsync` / `CheckLaneKindWriteAsync`) only see names and kinds, never phase rows. The override primitive is `IamAuthorization.MayOverrideDataGates` (admin human, never an agent).

## Design shape for the follow-up
Snapshot each lane's classification (gate kind, stage, relative order of typed phases) before and after the write, and demand the admin override only when it changes on a board where a phase-keyed gate is on. For single-row endpoints compute the after-state from the tracked entities; for `PutWorkflow` the cheapest correct route is snapshot, apply writes inside the existing transaction, snapshot again, roll back on a violation. A new phase with an early SortOrder is a reorder (it moves the exit-forward anchor); purely additive or cosmetic edits stay free.

## Sequencing trap
`docs/phase-typed-gates.md` (the file whose "Not covered here" paragraph the ticket must remove) does NOT exist on `origin/develop` or in `git grep` of the remote branch: it lives only in the local WIP worktree of PR #564 (`C:\projects\taskmanager-5943`, branch `feature/5943-phase-keyed-commercial-gate`). #564 also edits `BoardsController`, `TransitionGraphGuard`, `CommercialGate`. Start the guard only after #564 merges; otherwise the doc edit and three files conflict.

## Reusable bits
- Judge "is the gap still there" from `git show origin/develop:<path>` into a task-stamped temp file; a worktree of a sibling task can hold uncommitted WIP that is not on any branch (never edit or commit there).
- Triage PUT order that worked: scores alone (echo read back, no snapping for 5/5/3/75), then the rationale comment, then `status=prioritize ready` which auto-advances to `schedule backlog`; no gate fired.
- Related: taskmanager-6012-backward-move-reason-gate-skips-admin-override-of-off-map-back-step.md (same override flag, different gate).
