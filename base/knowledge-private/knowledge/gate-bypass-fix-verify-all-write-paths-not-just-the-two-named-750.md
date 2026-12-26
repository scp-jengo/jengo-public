---
name: gate-bypass-fix-verify-all-write-paths-not-just-the-two-named-750
description: "When fixing a confirmed gate-configuration bypass (task 750, PR #120 round 4), grepping for every write path to the gated field surfaced a THIRD path (SwimlaneTemplatesController.Apply) the reviewer never named - it turned out not to be exploitable, but only after reasoning through why. Generalizes review-gate-configuration-write-path-unprotected-taskmanager-task2: not every write path to a gated field needs a guard, only ones that can mutate an EXISTING row already holding protected state."
metadata:
  type: project
  originSessionId: taskmanager-750-todo-fix-2026-09-18
---

## What happened

Task 750's PR #120 had a CHANGES REQUESTED review (comment #14336/#14337, see
`[[taskmanager-comment-gate-name-based-swimlane-rename-750]]`): any actor with ordinary
board access could rename a comment-gated swimlane (e.g. "review") away via `UpdateSwimlane`,
move a task out with zero comments, then rename the lane back - defeating the gate with no
trace, since `IsCommentGateRequired` matches by literal `Swimlane.Name`.

Fixed it by mirroring the existing `CheckLaneKindWrite` pattern with a new
`VerifyGateService.CheckNameWrite`, wired into both `AddSwimlane` and `UpdateSwimlane` (the two
endpoints `CheckLaneKindWrite` itself already guards). Before calling it done, re-ran the
review's own stated methodology - "grep the property name across the whole controller layer,
not just the files the PR's diff touches" - for `Swimlane.Name` writes specifically. That surfaced
a THIRD write path the reviewer never mentioned: `SwimlaneTemplatesController.Apply`, which can
create a brand-new `Swimlane` row with an arbitrary `Name` (from a template) with zero guard at
all, reachable by any actor with `Full` board access.

## Why it turned out NOT to be a real gap

Traced through `Apply`'s full logic before assuming it needed the same guard:
- For a template lane whose name matches an EXISTING lane, `Apply` only refreshes
  Color/WipLimit/Automated/AutomationInstructions on the match - it never touches `.Name` or
  reassigns any `WorkItem.SwimlaneId`. A gated lane already holding tasks is left completely
  alone.
- For a template lane with no existing match, `Apply` creates a brand-new `Swimlane` row - but
  a freshly created row holds zero `WorkItem`s by construction, so there is no existing
  protected state for the "bypass" to defeat. Naming a new, empty lane "review" doesn't remove
  any protection from anything; it just adds one more lane that will itself require the gate
  going forward.
- Existing empty lanes not named by the template get deleted (`DeleteSwimlane`'s own guard -
  `WorkItems.Any(...)` - has an analogue here: `laneIdsWithTasks` keeps any lane holding tasks
  untouched), so there's no delete+recreate path to sneak a rename past the guard either.

Conclusion: `Apply` was correctly left unguarded. Adding `CheckNameWrite` there would have cost
real functionality (blocking template application for any board whose template includes the
canonical gated lane names, which is the common case) while closing nothing.

## The generalized lesson

`[[review-gate-configuration-write-path-unprotected-taskmanager-task2]]`'s takeaway ("find every
endpoint that WRITES the gated attribute, not just every endpoint that reads it") is necessary
but not sufficient on its own - it doesn't yet distinguish two different write shapes:

1. **A write that can mutate a field on an EXISTING row already holding protected state**
   (`UpdateSwimlane` renaming a lane with tasks in it) - this is the actual attack surface and
   always needs the guard.
2. **A write that only ever CREATES a brand-new row** (`AddSwimlane`, template `Apply`'s
   creation branch) - this cannot by itself strip protection from anything that already existed,
   because nothing was pointing at the new row before it existed. It only needs the SAME guard
   defensively (matching an existing sibling pattern like `CheckLaneKindWrite`, for consistency
   and to close a hypothetical future path), never because leaving it unguarded reproduces the
   CONFIRMED live exploit.

When sweeping a controller layer for every write path to a newly-gated field, sort each hit into
one of these two buckets before deciding it needs a fix - a creation-only path found during the
sweep is a "worth noting, probably skip" result, not an automatic CHANGES REQUESTED, and treating
it as one risks proposing a fix that trades away legitimate functionality for no real security
gain.

## Related
[[taskmanager-comment-gate-name-based-swimlane-rename-750]]
[[review-gate-configuration-write-path-unprotected-taskmanager-task2]]
