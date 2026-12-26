---
title: TaskManager 5428 - move menu shows only valid destinations (PR #350); a dead session's finished WIP adopted across the 5417 header restructure; the 68 confidence score parks the task in busy
source: JengoWork task 5428 (board 3), TODO dispatch 2026-10-14, PR <github-org>/taskmanager#350
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, frontend, react, workflow-action-zones, wip-adoption, merge-restructure, playwright, scratch-instance, confidence-hold, status-gate]
relevance_to_jengo: Three things not written down together - the rule the move menu uses (server state decides, hidden vs locked), how to adopt a fully written but uncommitted WIP when develop has since moved the very component it edits, and the exact status path a below-80 implementation_confidence takes on board 3.
---

# What shipped (PR #350, frontend + one API test class, no backend code)

- The move menu = `WorkflowActionZones` (the Prioritize/Schedule/.../Needs input row). `validDestinations()` in
  `frontend/src/workflowZones.ts` keeps `available`, `requires_approval`, `gated`; **hides** `blocked`, `unavailable`,
  `current`. No transition table in the client: the server's `GET /api/items/{id}/actions` already folds in the gate stack,
  the 5274 backward map and the agent envelope, so a board's `TransitionPolicy` rows keep driving the menu.
- `gated` stays visible, locked, on purpose: task 5276 (move ahead on purpose, the dialog collects scores/comment/skip-ahead)
  and 5430 build on it. The task text's own example ("a task without scores can't go to execute") reads the other way; the
  PR body flags it as the one decision to confirm (dropping `gated` from the filter is a one-line change).
- `Needs input` is offered on every non-terminal, non-input lane (`ValidDestinationsApiTests` walks every lane of a default
  board). `Force move...` -> `ForceMoveDialog` (nothing preselected, confirm names the lane) calls the host's normal
  `changeLane`, so refusals and comment gates still come from the server.
- Left alone deliberately: dragged-card zones (`BoardActionZones` keeps every zone, a drop on a hidden zone would fall
  through to the lane below), the Swimlane dropdown, the bulk Move-to bar, the lane's one-click "Move to:" buttons.

# Adopting the dead session's WIP

- Dispatch found worktree `taskmanager-5428` with a complete, uncommitted implementation + tests + doc + verify script, a
  draft PR #350 with one "Started" comment, file mtimes 4 h old and no build process: stale, not live. A single
  `git status` is not proof; the mtimes (`ls --time-style=full-iso`) against `date` are the cheap discriminator.
- Commit the WIP as a checkpoint FIRST, then `git merge origin/develop`. Develop had meanwhile merged 5417, which moved
  `WorkflowActionZones` out of `.task-detail-sticky-header` into `.task-detail-actions`: the only conflict in
  `TaskDetailPanel.tsx` was my one added line sitting in a block that had moved. Resolution: `git checkout --theirs` the
  whole file, re-apply the one-line wiring at the new location, delete nothing else. Same for `AGENT_PROGRESS.md`
  (take theirs, append own entry; the dead session's "in progress" stub is superseded).
- A clean textual merge is not enough: the prior session's `scripts/verify-5428-*.py` selected the zones through
  `.task-detail-sticky-header`; after the merge the selectors had to be retargeted (`.task-detail-actions`) and the docs
  sentence ("in the sticky header") fixed. Re-run tsc + the three affected test files + the real-browser script after the
  merge, not before.

# Status path on board 3 (what the PUTs answered)

- `PUT {status: review}` from `todo` -> `transition from 'todo' to 'review' is not in the allowed transitions configured for
  this lane` (200 body with `err`). Hop `busy` first (that PUT also accepted `implementation_confidence`).
- `busy -> review` with `implementation_confidence` 68 -> `held for human approval (68 < threshold 80)`, and the server posts
  a `[CONFIDENCE]` comment itself. The task stays in `busy`; the PR is ready. That is the gate working as designed (task
  5265), not a failure: do not raise the score to get past it, say what the uncertainty is in the comment (done) and let a
  human approve or move it.

# Connections

[[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]] (same hold),
[[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]],
[[taskmanager-5418-phase-lane-badge-shared-panel-covers-every-entry-point-live-check-patches-lane-fields-squash-parent-merge-take-ours]]
(same "take theirs, re-apply" merge shape), [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]]
(scratch instance recipe used for the 26/26 run: `dotnet publish -o C:/temp/<id>-api`, start the DLL by PID, kill only that PID).
