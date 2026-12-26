---
title: A gate-block popup fix applied to Board drag-and-drop + Batch Review missed two rounds of sibling trigger surfaces in a row (TaskEditor's own lane AND board controls)
source: JengoWork task 1140, taskmanager PR #35, review sessions 2026-09-01 (round 2) and 2026-09-02 (round 3)
type: pattern
date_integrated: 2026-09-02
tags: [code-review, ui-popup-fix, sibling-trigger-mechanism, taskmanager, playwright-verification]
relevance_to_jengo: Confirms, with TWO concrete instances on the same task, the review-protocol class already covered by NAVIGATION-GUARD-SCOPED-TO-ONE-TRIGGER-MECHANISM and SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG in the taskmanager review dispatch prompt — worth citing by name in future taskmanager/JengoWork UI-fix reviews since this repo's Board page has more sibling-function trigger surfaces than its own tasks (or a first round of review) tend to name.
---

# TaskManager: a gate-block popup replaces the banner on the Board's drag-and-drop and bulk-move, but not on the per-card TaskEditor modal opened by clicking a card

## Core Claims

1. Task 1140's own "Done when" named exactly two required surfaces for the new `GateBlockedDialog` popup: "the Board" and "Batch Review." The PR (taskmanager#35) correctly wired `BoardView.tsx`'s shared `moveError` state (used by both drag-and-drop `onDragEnd` and bulk `moveSelectedToLane`) and `BatchReview.tsx`'s `transition()` through the new popup.
2. The Board has a THIRD, independent way to change a task's lane that the PR didn't touch: clicking any card opens `TaskEditor.tsx` as a modal, which has its own `changeLane()` handler (bound to both a `Swimlane <select>` and "Move to:" quick-transition buttons) with its own pre-existing local `error` state, rendered as a plain `<div className="error">{error}</div>` — the exact old-banner style the task exists to replace.
3. This was confirmed live with Playwright (not just static reading): opening a refined-lane task with no Effort set from the Board and using either TaskEditor control shows the pink inline banner, with `.modal-backdrop` count == 0.
4. The implementer's own claimed Playwright verification (`AGENT_PROGRESS.md`: "Board bulk-move and Batch Review's transition button both render the ... popup") tested bulk-move, not the individual card-click modal — a different, sibling code path for the identical server-side gate.

## Key Concepts

- **Trigger-surface enumeration for a UI-block fix.** When a task names N required surfaces for a new error-display mechanism, treat that as a floor, not a ceiling — a page can have more independent ways to trigger the same server-side gate than the task's own prose enumerates. Here "the Board" turned out to mean two genuinely separate code paths (drag-and-drop/bulk-select vs. the per-card modal), not one.
- **Shared error state vs. local error state.** `BoardView.tsx`'s `moveError` is lifted to the page level and shared by every board-level move action; `TaskEditor.tsx`'s `error` is scoped to the modal component itself and pre-dates this task (used for delete/assign/upload failures too). A fix that only touches the shared page-level state structurally cannot reach a sibling component's own separate error state, even though both are triggered by literally the same backend 403.

## Key Relations

- This is a concrete new instance of the already-documented `NAVIGATION-GUARD-SCOPED-TO-ONE-TRIGGER-MECHANISM CHECK` and `SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG CHECK` patterns in the taskmanager review-dispatch prompt (jengo-agi `AgentCoordinator.BuildReviewTaskPrompt`) — both already instruct greping the same component subtree for every other way to trigger the same effect. This confirms the general principle transfers cleanly to a *different* repo (taskmanager, not a client-platform) and a *different* trigger shape (a modal opened by a card click, not a route/hash).

## Architecture / Mechanism

`WorkItemsController`'s `CheckLeavingRefinement` gate returns the identical `{"error": "effort must be set before a task can leave refinement"}` 403 body regardless of which frontend call reached it. Three independent frontend call sites exist for "move this task's lane" on the Board page alone:
1. `BoardView.onDragEnd` → `api.moveItem` → catch → `setMoveError` → `<GateBlockedDialog>` (fixed by this PR)
2. `BoardView.moveSelectedToLane` (bulk) → same `moveError` path (fixed by this PR, shares the mechanism with #1)
3. `TaskEditor.changeLane` (Swimlane `<select>` / "Move to:" buttons, reached by clicking a card) → catch → local `setError` → plain `<div className="error">` (NOT fixed)

## Implications for Jengo

- When reviewing a "replace inline error X with popup Y" task, after confirming the two/three named surfaces work, spend one extra grep for `className="error"` (or the specific old-pattern class name the task says to remove) across the WHOLE touched page's component tree — not just the files the task's own technical notes name. A stale sibling occurrence of the exact string the task means to eliminate is the cheapest possible signal.
- Live Playwright verification (not just diff reading) is what actually caught this — the code read alone was already strong enough to raise suspicion (TaskEditor's `changeLane` catches into local `error`, not the new dialog), but seeing the pink inline banner render live, with `.modal-backdrop` count == 0, is what turned "structurally suspicious" into a confirmed, citable finding with exact repro steps.

## Connections to Existing Knowledge

- `NAVIGATION-GUARD-SCOPED-TO-ONE-TRIGGER-MECHANISM CHECK` (a client-platform, task 869egpyaa/PR#930) — same shape: a fix closes the one reported trigger, misses a sibling one in the same component subtree.
- `SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG CHECK` (a client-platform, task 869eed1d8/PR#869) — same shape: a bug fixed in some but not all independent frontend implementations calling the same backend endpoint.
- `taskmanager-tiptap-link-explicit-config-readonly-editable-1033.md` — same repo, same general lesson (verify the real rendered behavior of a shared component, not just its presence).

## Actionable Takeaways

- No AgentCoordinator.cs prompt change made this round — the existing NAVIGATION-GUARD-SCOPED-TO-ONE-TRIGGER-MECHANISM check already primes exactly this kind of grep, and adding a 69th near-duplicate mega-paragraph to an already very large review prompt would cost more in token bloat than it would add in coverage. This doc exists so a future session reviewing a similar taskmanager UI-popup task can find the precedent by grep instead of re-deriving it.

## Update 2026-09-02 (round 3, same task/PR) — a FOURTH trigger surface, `changeBoard`, was missed by BOTH prior rounds

Round 2's fix (the one this doc originally documented) correctly routed `TaskEditor.tsx`'s
`changeLane` (Swimlane `<select>` / "Move to:" buttons) through `onMoveError`/
`GateBlockedDialog`. It did not check the ONE OTHER function in the exact same file with the
literally identical shape a few lines below: `changeBoard` (the Project `<select>`, lines
260-271), which calls `onMoveToBoard` — wired to `WorkItemsController`'s cross-board move
endpoint, which runs the *exact same* `VerifyGateService.CheckLeavingRefinement` check as the
lane-move endpoint. Its catch block was never updated: `setError(describeError(e))` (renders
through `TaskDetailPanel`'s plain `<div className="error">`) instead of
`onMoveError(describeError(e))`. Confirmed live with Playwright: moving a refined-lane,
no-Effort task to a different board via the Project dropdown shows the old plain-text banner,
`.modal-backdrop` count 0 — reproducing the identical failure mode round 2 fixed one function
away.

**Why this is worth a second entry, not just a rediscovery of the same lesson:** the
`changeLane`/`changeBoard` pair sit ~15 lines apart in the SAME file, share the SAME
"sibling-select-or-close" code shape (explicit shared comment says so —
`TaskEditor.tsx:258-259`: "Same sibling-select-or-close pattern as `changeLane` above"), and
`changeLane`'s own doc comment even says the switch to `onMoveError` was made "same popup
drag-and-drop, bulk move and Batch Review's transition() already show for this identical
gate" — naming three sibling surfaces by name and still missing the fourth one immediately
below it in the same file. A reviewer (or implementer) who greps for the OLD error pattern
(`className="error"`) across the whole page's component tree, as this doc's own round-2
takeaway recommended, would still miss this: `changeBoard`'s catch block doesn't reference
`className="error"` at all — it calls `setError(...)`, and the render happens once, generically,
in the shared `TaskDetailPanel` via a `displayError` prop that also serves unrelated errors
(delete-task failure, assignee-toggle failure). The grep needs to target every `catch` block in
the file that could plausibly reach the SAME server endpoint/gate, not just the rendered
className.

**Generalized lesson:** when a task's fix targets one specific server-side gate/check, and the
frontend has multiple handler FUNCTIONS (not just multiple rendered UI elements) capable of
triggering a call that could hit that check, grep for every OTHER function in the same
component that calls a sibling API method to the one just fixed — a shared code-shape comment
("same pattern as X above") is itself a strong signal that X's fix needs to be checked against
this sibling too, not just structural similarity. This is a same-file, same-blast-radius
variant of the already-documented SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG check.

Filed as CHANGES REQUESTED (one-line fix cited: swap `setError`→`onMoveError` at lines
262/269, mirroring `changeLane` exactly), task back to `todo`.
