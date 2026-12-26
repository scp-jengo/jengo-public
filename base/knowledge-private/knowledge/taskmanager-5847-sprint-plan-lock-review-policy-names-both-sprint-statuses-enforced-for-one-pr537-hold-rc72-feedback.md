---
title: TaskManager 5847 sprint plan-lock review - PR #536 merged 27 s after it opened, policy named planning AND active sprint but only one was enforced (fixed in PR #537), advance hold at review_confidence 72 parks the task in feedback
source: JengoWork task 5847 (TaskManager board 3), PRs <github-org>/taskmanager #536 + #537, 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [taskmanager, review-lane, merged-pr, sprint-plan-lock, policy-vs-implementation, baseline-set-diff, advance-hold, node-modules-junction, <github-org>-token]
relevance_to_jengo: a reviewer of an already-merged PR should still read the owner's policy text clause by clause - an implementer can keep an older permissive behaviour for one of two named variants, write a test that locks the deviation in, and every machine check stays green
---

# The case

Task 5847 reached `review` with PR #536 already MERGED (opened 08:18:24Z, merged 08:18:51Z by the
owner's token, one empty-body APPROVED review). The review therefore verified the merged diff
against the task text instead of gating a merge. Nothing was wrong with the lock itself; the gap was
in the assignment half.

# What was verified (so the next reviewer can skip it)

- Lock = `SprintPlanLock.CheckMoveAsync`, wired into native Move, batch Transition, the v2 PUT (= MCP)
  and `WorkflowActionService.EvaluateGatesAsync` (so quick actions are covered too). Cross-board
  `move-board` detaches the sprint, `reopen` / legacy Close are audited admin bypasses, sprint-end
  return passes `sprintEndReturn: true`. I grepped every `SwimlaneId =` assignment in `TaskManager.Api`
  (about 40 sites) and classified each: user/agent move, system auto-advance, or bypass.
- Live board 3 lanes (GET /api/boards/3/swimlanes): `planned` has laneType/phaseName/phaseId all null
  and resolves to Plan through the documented legacy bridge; `needs input` / `plan blocked` / `feedback`
  are parking lanes through `BackwardTransitionMap.IsParkingLane`. So the typed-first resolution does
  not wedge the real board.
- MCP already has `assign_task_to_sprint` and `unassign_task_from_sprint`, so an agent can obey
  "remove it from the sprint first".

# The finding: policy named two statuses, one was enforced

the owner's text: assignment accepts only planning-backlog tasks, "server-side for the assign endpoints
(planning- AND active sprints)". `SprintAssignRefusal` enforced it for a planning sprint, but for the
ACTIVE sprint it only refused pre-plan phases (rank < plan) - execution lanes and untyped lanes
(draft/custom, null phase rank) were still accepted via `POST .../sprints/{id}/tasks` and
`.../items/{id}/assign`. The implementer had kept the older mid-sprint adoption on purpose
(documented in the doc comment) and the new test asserted it (`okTodo` was a success assertion), so
build, tests and the PR body all agreed with the code. The web picker was already backlog-only, so
API/MCP could do what the screen could not.

Tell for next time: when the owner's sentence lists variants ("planning and active"), check each
variant's branch separately, and treat a test that asserts the permissive branch as the implementer's
statement of intent, not as evidence it matches the policy. Fixed in PR #537 (one rule for both
statuses, MCP tool text, test rewritten; red on the old controller, green on the new). Left on
purpose and flagged: the Plan action (`POST .../plan`) still moves a Refined task into the backlog
and assigns it in one step.

# Verification method that worked (cheap, repeatable)

- Failing-set diff, not pass counts: full backend suite 3037 pass / 39 fail on the merged tree; the
  same 39 re-run in isolation on the merged tree, then on base `6f83656` (checkout detached in the
  same worktree, `dotnet build --no-incremental`) gave the identical set, so none was added or fixed.
  The reds (SprintLifecycle/SprintManagement start-end tests expecting a lane id, TerminalWorkflow
  back-step tests) are pre-existing and DETERMINISTIC, not load-sensitive - but they sit exactly on
  the code a sprint change touches, so they cannot vouch for start/end flows; the new tests carry
  that. Frontend: `tsc -b` clean, changed vitest files 52/52, BoardView/TaskDetailPanel suites red
  identically on base (96 reds, a mock break unrelated to the PR).
- Frontend without disk for `npm ci` (5 GB free): `mklink /J node_modules` from a sibling worktree
  whose `package-lock.json` md5 equals the target commit's (here review-5807). Remove with
  `cmd /c rmdir node_modules` (never `rm -rf`, it would follow the junction and delete the donor's
  packages). `tsc -b` writes its tsbuildinfo through the junction into the donor's
  `node_modules/.tmp`: harmless but note it. Related: [[a client-platform-frontend-worktree-missing-node-modules-junction-fix]].
- Disk: the trx logger wrote a 347 MB file for one full run; use the console log and parse
  `Failed <name>` lines instead, then delete the trx.

# The hold

`review_confidence` 72 (honest: the "remove from sprint and move" button was not browser-tested,
the 39 old reds cannot vouch for start/end) is below the 80 threshold, so
`PUT status=testing` returned 403 (task 5265 advance hold, `advance_hold_stage=review`). Followed
[[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]]:
did all code-side work first (the fix is merged), tried the forward PUT once, did not raise the
score, posted a correcting comment (my first comment had said "moving to testing") that led with
`**What I need from you:**` (91 chars), then `PUT status=feedback` returned 200. Lesson: draft the
verdict comment AFTER the status move is known to land, or word it conditionally when the score is
under 80.

# Related

[[taskmanager-4823-review-redispatch-after-hold-approval-stacked-parent-unmerged-both-prs-conflict-same-files-feedback-gate-120-chars]],
[[taskmanager-5713-human-view-jengo-strip-home-drilldown-review-autoadvance-deployment-claim-noop-subtask-requirement-unbuilt]],
[[review-new-filter-copies-nonurl-pattern-misses-explicit-shareable-url-ac]].
