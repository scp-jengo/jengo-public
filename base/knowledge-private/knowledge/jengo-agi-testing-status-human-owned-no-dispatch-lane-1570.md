---
title: jengo-agi has no autonomous dispatch lane for tasks in "testing" status — it is deliberately human-owned
source: task 1570 (JengoWork board 1, "Agents must set value/effort/intent + stage confidences; handle TaskManager score-gate 422s"), PR #150
type: discovery
date_integrated: 2026-09-05
tags: [jengo-agi, orchestration, status-gates, confidence-scores, testing-lane]
relevance_to_jengo: explains why a "testing-lane AI test run sets test_confidence" acceptance criterion can only ever be satisfied by the REVIEWER agent's own optional live-test branch, not by a dedicated testing-status dispatch — reviewers should stop treating this as a gap to build.
---

# jengo-agi's "testing" status is human-owned; no agent is ever autonomously dispatched onto it

## Core Claims

1. `Program.cs`'s own seed-config code states this explicitly in a comment: "Human-owned statuses
   (testing/refined) must never be seeded into MonitoredStatuses. The Pipeline display queries
   them independently via `/api/task-counts/all`." `testing` and `refined` are excluded from the
   default `MonitoredStatuses` seed list (`backlog`, `todo`, `review` only) for any freshly-added
   board.
2. `AgentCoordinator.BuildDispatchPrompt` only has FOUR JengoWork/ClickUp-status-driven prompt
   builders: `BuildBacklogTaskPrompt` (backlog), `BuildTodoTaskPrompt` (todo),
   `BuildReviewTaskPrompt` (review), `BuildWatchdogPrompt` (watchdog-synthetic). There is no
   `BuildTestingTaskPrompt` and no `"testing" => "ClickUpTask_TESTING"` mapping anywhere in the
   codebase (`OrchestrationService.cs`'s `workType` switches only ever handle
   todo/review/backlog).
3. Even the explicit **on-demand** dispatch endpoint (`POST /api/tasks/dispatch`, "start it now"
   button) — which deliberately overrides the poller's own status filtering — falls through to
   `ClickUpTask_TODO` (the worker/implementation prompt) for a task sitting in ANY status other
   than todo/review/backlog, `testing` included. There is no code path anywhere that dispatches
   a session with instructions tailored to "this task is already in testing, go verify it."
4. The only place `test_confidence` is ever set by an agent is the REVIEWER's own optional branch
   inside `BuildConfidenceScoreStep(work, "review")` — i.e. a reviewer, while doing the normal
   review→testing transition, MAY also have exercised the change live and can report
   `test_confidence` alongside `review_confidence` in the same session. This happens BEFORE the
   task lands in `testing`, not while an agent is dispatched onto an already-`testing` task.

## Implications for Jengo

- A task's own Acceptance Criteria bullet reading something like "a testing-lane AI test run sets
  test_confidence + evidence comment and leaves the task IN testing" (task 1570's own AC #4) is
  NOT a gap to fix by building a new dispatch lane — it is fully satisfied by the existing
  reviewer-optional-test_confidence mechanism, given jengo-agi's deliberate architecture. Do not
  flag "no dedicated testing-lane dispatch" as a CHANGES REQUESTED finding on a PR that (like PR
  #150) correctly wires the reviewer's own optional test_confidence path and adds the "never move
  testing→done" reminder there.
- If the owner ever DOES want a genuine dispatchable testing-lane agent (one that fires
  autonomously when a task first lands in `testing`, exercises it live, and reports
  test_confidence), that is real, unbuilt scope: it needs (a) `testing` added to a project's
  `MonitoredStatuses` (removing its human-owned exclusion), (b) a new `BuildTestingTaskPrompt` +
  `"ClickUpTask_TESTING"` work-type mapping in `BuildDispatchPrompt`/`OrchestrationService`, and
  (c) careful interaction with the zero-tolerance "agents never move a task past testing" rule
  (the new prompt would need to hard-code the same "testing→todo/feedback on failure, never
  testing→done" language already present). This is a materially bigger change than a score-gate
  wiring task and should be its own explicitly-scoped task if ever requested.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — same repo, same
  "verify without booting the live orchestrator" verification discipline used to review PR #150
  (independent worktree rebuild + `dotnet test`, no live boot).
- [[jengo-agi-on-demand-dispatch-endpoint-bypasses-poller-guards-1182]] — the on-demand dispatch
  endpoint this doc's Core Claim #3 examines; confirms its own status-to-worktype fallback still
  routes a `testing`-status task through the TODO prompt, not a testing-aware one.

## Actionable Takeaways

- When reviewing a JengoWork/ClickUp task whose AC describes a "testing agent"/"QA agent"/
  "integration-testing agent" as a distinct actor, check this doc (or grep
  `AgentCoordinator.cs` for `Build.*TaskPrompt` methods) before assuming one exists or should be
  built — as of 2026-09-05 there are exactly four, and testing-status dispatch is not one of them,
  by design.
