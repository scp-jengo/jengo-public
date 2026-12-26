---
name: taskmanager-comment-gate-name-based-swimlane-rename-750
description: "TaskManager comment gate (task 750, PR #120) matches by Swimlane.Name, which UpdateSwimlane lets any Full-access actor rename with zero guard - a live, confirmed bypass. Same class of gap as the existing LaneKind guard (CheckLaneKindWrite, JengoWork task 2), but on a different field."
metadata:
  type: project
  originSessionId: taskmanager-750-review-2026-09-18
---

## What happened

Reviewing PR #120 (<github-org>/taskmanager, JengoWork task 750 - real-time comment gate for
needs input/feedback/review/blocked transitions), the implementation itself was solid and
well tested (37 new backend integration tests, 2 new frontend tests, correctly mirrors
jengo-agi's own 3-round-reviewed acceptance-source-only exemption). But `VerifyGateService.
CommentGateLaneNames`/`IsCommentGateRequired` match by literal `Swimlane.Name` (case
insensitive), not `Swimlane.LaneKind`. `BoardsController.UpdateSwimlane` lets any actor with
the same "Full" board-access level `Move` itself requires rename a lane's `Name` field with
**zero restriction** - there is no `CheckLaneKindWrite`-equivalent guard for `Name`.

Confirmed live with a throwaway xUnit test (added, run, removed before finishing review):
rename the "review" lane to "review-renamed", then move a task out of it with zero
comments - the move succeeds (200) instead of the expected 422. Rename it back afterward and
the gate is fully defeated with no trace beyond an ordinary `UpdateSwimlane` PUT, reachable by
exactly the actor class (any agent/human with Full board access) the whole feature exists to
constrain.

## Why this matters beyond this one task

`[[taskmanager-verify-gate-step1-task2-review]]` (JengoWork task 2) already found and fixed
the identical bypass SHAPE for `LaneKind`: an agent could relabel a done/closed lane's
`LaneKind` to "none" via `UpdateSwimlane` and defeat `CheckTargetLane` entirely -
`VerifyGateService.CheckLaneKindWrite` is the fix, called from both `AddSwimlane` and
`UpdateSwimlane`.

Task 750's comment gate introduced a SECOND swimlane-identity field (`Name`) as a gate key,
without extending the same write-protection pattern to it. The lesson generalizes: **whenever
a new gate is keyed off ANY swimlane identity field (Name, LaneKind, or any future one),
`UpdateSwimlane`/`AddSwimlane` need their own guard for THAT field** - having a guard for one
identity field does not imply the other is protected too, since they're independent DB
columns with independent write paths through the same endpoint.

## Fix direction proposed (sent back to `todo`)

Add a guard alongside `CheckLaneKindWrite` that blocks a rename to/from a
`CommentGateLaneNames` member unless the actor can override data gates
(`IamAuthorization.MayOverrideDataGates`) - reusing the same permission class the comment
gate's own admin-override already uses. Must cover every actor, not just agents (unlike
`CheckLaneKindWrite`, which is agent-only because only agents are blocked from done/closed by
permission - the comment gate is supposed to bind ALL actors, per the owner's own human-UI
report that triggered this task).

## Related
[[taskmanager-verify-gate-step1-task2-review]]
[[review-gate-configuration-write-path-unprotected-taskmanager-task2]]

## Update 2026-09-18 (same day, round 5 review) — fix merged; independently re-derived the
## same adjacent-endpoint sweep before trusting it

PR #120's follow-up commit (364006e, squash-merged as `ddbf1569`) added
`VerifyGateService.CheckNameWrite`. Independently rebuilt and re-tested clean (Debug + Release,
0 warnings, 280/280 tests) before merging, then independently swept the other three
swimlane-management endpoints (template `Apply`, `ReorderSwimlanes`, `DeleteSwimlane`) for the
same bypass shape without yet having read the implementer's own analysis — arrived at the same
conclusion (none of them can rename or vacate an occupied gated lane) before discovering
`[[gate-bypass-fix-verify-all-write-paths-not-just-the-two-named-750]]` already documents this
exact sweep in full, written during the fix itself. That doc is the canonical writeup; this
entry just confirms the reviewer's independent pass matched it, which is the useful signal —
an implementer's own "I checked the other write paths" claim is worth re-deriving once, not
inheriting.

## Related (cont.)
[[gate-bypass-fix-verify-all-write-paths-not-just-the-two-named-750]]
