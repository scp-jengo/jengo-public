---
title: TaskManager 5415 - editing DefaultLanes in place ships to nobody (seed skips an existing template), and a new kind-none lane needs stage + rollup wiring
source: JengoWork task 5415 review of <github-org>/taskmanager PR #367 (bundle with 5438, 5448, 4599), 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, swimlane-template, default-board-factory, seed, lane-kind, workflow-stage, epic-rollup, review]
relevance_to_jengo: any TaskManager task that adds or reorders default lanes - the diff can build clean, look complete and still do nothing on the live instance
---

# What the PR did
PR #367 added a `ready` lane (draft phase) and a `plan blocked` lane to `DefaultBoardFactory.DefaultLanes`
(renumbering SortOrder), plus 5448 (DoD merged-version exemption for tasks without a linked PR) and
4599 (review-exit gate). Verdict: CHANGES REQUESTED, task 5415 -> todo, review_confidence 20.

# The four things worth remembering
1. **`DefaultLanes` is only the SEED of the template row, not the template.** `SeedTemplate`
   (Program.cs) returns early when a template with that name exists. The default template is
   "Code Project v2.2 (GKPQ0H)", already stored (live template id 5, 23 lanes), so an in-place
   lane edit changes only fresh databases, tests and the template-less fallback. New boards on
   the live instance keep the old shape. The repo's rule: a lane-shape change = a new template
   generation (freeze the old shape as `V22Lanes`/`V22Transitions`, bump `DefaultTemplateName`,
   seed all generations, update the frontend preference list in App.tsx). The test
   `TheV21Template_staysFrozen_withoutADeploymentLane` is that rule written down - it failed on the PR.
   Existing boards are a separate per-board rollout (BoardTemplateMigrationService comment).
   Cheap proof: `GET /api/swimlane-templates/{id}` on the live site shows the stored lane list.
2. **A kind-none lane resolves to NO workflow stage.** `WorkflowStageResolver.StageOf` maps lane NAMES
   first, then kind; `none` falls through to null. Consequences: no phase badge; and
   `HumanViewController.ColumnOf` does `if (chip == null) return null`, so a task parked in a new
   waiting lane vanishes from the default "needs human attention" view even when the lane was added to
   `LaneExecutionModes.WaitingLaneNames`. Add the name to the resolver (ready -> Draft, plan blocked -> Plan).
3. **`EpicRollupService.Classify` is name/kind keyed too.** A pre-triage staging lane that is neither
   intake-kind nor named "draft" falls through to `InProgress`. The PR patched Classify for the blocked-type
   lane and forgot the staging one.
4. **"ready-type" in a task text means `Swimlane.LaneType = ready` (task 5397 typed lanes), not `LaneKind`.**
   `ReadyLaneAutoAdvanceService` fires only for LaneType ready + a phase; `LaneSpec` and the template lane
   rows carry neither, so a default-template lane cannot be typed yet. An untyped manual staging lane is an
   extra drag, not a signal - the task's "auto-feeds the prioritization backlog" is not met.

# Also seen
- Implementer's evidence was "Builds clean." only; the full API suite (2088 tests, ~8.5 min) had 4 new
  failures that pass on develop. Run the suite, and re-run the failing ones on a develop worktree to
  separate "caused by the PR" from "already red".
- A bundled PR for four tasks that are all in review: post one PR comment grouping issues by task, move only
  the dispatched task, leave the siblings' statuses alone (they get their own dispatch).
- `gh` on this host: default tokens are all invalid; <ci-account> token = vault entry
  (`vault-api.py credential <project> <id>`, field `password`), confirm with `gh api user --jq .login`.

# Review check to reuse
When a diff touches `DefaultBoardFactory.DefaultLanes`: (a) GET the live template and compare; (b) grep
`WorkflowStageResolver`, `EpicRollupService.Classify`, `LaneExecutionModes`, `BackwardTransitionMap`,
`VerifyGateService.CommentGateLaneNames` for every new lane NAME; (c) grep tests for the old lane count.
