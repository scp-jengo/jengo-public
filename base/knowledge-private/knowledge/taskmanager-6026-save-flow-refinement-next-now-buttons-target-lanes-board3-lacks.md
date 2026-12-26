# TaskManager 6026: Save-flow refinement - Next/Now buttons target lanes board 3 does not have

Date: 2026-10-20. Task 6026 (board 3, "Priority/confidence score screen: simplify save flow"), refinement-backlog handler run 169, TODO template. Code base: <github-org>/taskmanager origin/develop 28aa8a2a.

## What was found

- The Needs-human-attention card's "Quick triage" section (`QuickTriage.tsx`) maps its four scheduling buttons to lane NAMES in `TRIAGE_TARGETS`: someday, soon, **next**, **todo** (Now). The v2 `PUT /api/v2/task/{id}` resolves `status` with an exact lower-case, space-stripped name match (`ClickUpV2Controller`, "status '...' does not exist on this list" -> 400, no aliasing).
- Board 3's lane list (`GET /api/boards/3/swimlanes`) has no `next` and no `todo` lane. Its schedule choices are `someday`, `soon`, `schedule ready` (labels "much later", "later", "now"). So on board 3 two of the four buttons are always refused; the fastest check is the lane list, not the code.
- "Save scores only" (`triageSaveScores` in `HumanAttentionView.tsx`) sends no status: the card stays and the list reloads. That is the loop the owner described in meeting A8NAKO ("it just keeps giving us that response screen").
- Who gets the section: `showSchedule = c.kind === 'schedule' || c.chip === 'prioritize' || c.chip === 'refine'`. On board 3 `kind 'schedule'` never occurs (it needs a lane literally named `prioritized`); the schedule decision is the generic `approval` card on `schedule approval`.
- The prioritize-stage human lanes have one-way graphs: prioritize input -> prioritize backlog ("input given", an agent lane), prioritize approval -> prioritize ready / prioritize backlog, prioritize ready -> schedule backlog. Humans are not bound by `CheckAllowedTransitions` (agents only), so a human Save can jump straight to prioritize ready.

## Decision recorded in the refined spec

One "Save" = scores + forward move in ONE quick-triage PUT; the forward lane comes from the server on the card payload (no client lane literals); schedule-decision buttons are derived from the card's own lane transitions. The twin task 6002 (hide the section outside prioritization) owns visibility; the two touch the same files and should share one branch.

## Reuse

- Before specifying any UI that sends a lane NAME to the v2 route, list the target board's lanes: a name that works on one board (`todo`, `next`) is a hard 400 on another. Prefer server-provided targets.
- A "save but stay" button on a queue screen reads as a no-op; on a work queue the save action should remove the card.
- Handler-session mechanics: see knowledge `jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md` (outcome endpoint 404 with the `run-...` id; outcome goes in a comment, task not moved, no scores written).
