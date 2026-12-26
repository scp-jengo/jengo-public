---
title: TaskManager 5846 - two WaitingLaneApiTests are red on develop because the task-5453 condition auto-advance carries the resumed task on; the Waiting lane itself is correct, the fix is test seeding
source: JengoWork task 5846 (board 3, TaskManager), session agent-03c4e5, 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, waiting-lane, condition-auto-advance, 5453, 5544, test-seeding, develop-reds, prioritization-lane, score-first-triage, dotnet-sdk-10]
relevance_to_jengo: whoever schedules/implements 5846; anyone chasing the "N reds identical on plain develop" lines in AGENT_PROGRESS.md; any TODO-labelled dispatch at prioritization backlog
---

# 5846 - WaitingLaneApiTests: resume lands in the wrong lane

## What was red, and why (verified, not inferred)
- origin/develop `0195f81`, clean `dotnet build --no-incremental`, then `dotnet test --no-build --filter WaitingLaneApiTests`: 2 of 6 red (`WhenTheDirectBlockerFinishes_theWaitingTaskAutoAdvances_backToItsPreWaitingLane`, `ATaskWaitingOnTwoBlockers_advancesOnlyWhenTheLastOneFinishes`). Expected = `todo` lane id, actual = `deployment` (4 ids later). The ticket's "15 vs 19" is the same pair.
- A throwaway diagnostic test (SwimlaneTemplatesTestFactory + `TestItems.SeedAsync` + `ITestOutputHelper` dumping `db.TransitionEvents` for the waiting task) showed four audited hops:
  1. `todo -> waiting` (human move)
  2. `waiting -> todo` actor "Waiting lane auto-advance" - the resume DOES respect `WaitingResumedSwimlaneId`
  3. `todo -> review` actor "Condition-based auto-advance" ("implementation_confidence 90 >= threshold 80", task 5453)
  4. `review -> deployment` actor "Condition-based auto-advance" ("review_confidence 90 >= threshold 80")
- Mechanism: `TransitionEventService.RecordCoreAsync` runs the Waiting resume as a nested `RecordCoreAsync(... readyAdvanceDepth + 1)`; that nested call reaches `TryConditionAutoAdvanceAsync` like any entry into `todo`. The test helper `SeedAsync` gives every task implementation and review confidence 90, so the lane's exit conditions are "already met".
- Timeline: Waiting lane PR #441 (2975c02) merged 2026-10-16, entry-point condition auto-advance PR #480 (970b4ef) merged 2026-10-17. Each is right alone; the break is the combination (semantic merge conflict, no textual conflict, so neither PR's CI could see it).

## Fix (proven on a throwaway edit, then discarded - triage lane ships no code)
Seed the WAITING task without `implementationConfidence`/`reviewConfidence` (a `SeedWaiterAsync` next to `SeedAsync`, keep value/effort/urgency/intent 90) so it rests in `todo`: WaitingLaneApiTests 6/6 green, no production change. Add one test that pins the carry-on for a task whose stage conditions are already met (first hop by the Waiting lane, further hops by "Condition-based auto-advance"). Not recommended: suppressing the carry after a resume - skipping a redundant handler run for work that is already done is exactly what 5453 is for.

## Likely wider class (hypothesis, NOT verified)
The "39 reds identical on plain develop" in AGENT_PROGRESS.md may include more tests that seed `implementationConfidence: 90` / `reviewConfidence: 90` and then assert a task rests in `todo`/`review`. Cheap check for whoever fixes 5846: Grep the test project for those seeds next to lane assertions before assuming each red is its own bug. Sibling triage in the same family: the Phase3EndToEnd reds (see taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md).

## Triage mechanics seen this time
- TODO-labelled dispatch, live status `prioritization backlog`, 0 comments, creator scores V5/E3/U8/IC85 already set. Same dispatch-label trap as taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md: live status beats the label, so score and stand down, never implement.
- My scores: V3/E2/U5/IC92 (cause confirmed, Done-when unambiguous; nothing user-visible, so value and urgency came down). One `PUT {value,effort,urgency,intent_confidence}` returned 200 with no `err`, and the response body already showed `schedule backlog`: the server wrote "[CONFIDENCE] intent_confidence 92 >= threshold 80: auto-advanced to 'prioritized'" and then hopped on to `schedule backlog` within seconds. So at IC >= 80 the lane text "move the task to prioritized" is done BY THE SERVER and overshoots by one lane; sending your own status PUT is unnecessary. (Contrast taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md: below 80 it parks.) Rule that follows: write the scores, read the PUT echo, THEN write the comment so it states the real lane.
- Comments came out as 2 rows, the system `[CONFIDENCE]` row (id before mine) and my rationale; comment DELETE is still 405, so word it right the first time.

## Environment facts
- .NET SDK 10.0.300: `dotnet test ... --no-incremental` fails with `MSB1001 Unknown switch`. Use `dotnet build <proj> --no-incremental` then `dotnet test <proj> --no-build --filter ...` (this is the form the "rebuild no-incremental before judging tests" rule needs).
- `ls knowledge | grep` / `grep -l ... *.md` over jengo-knowledge-private/knowledge exceeds the 120 s Bash timeout and gets backgrounded; use the Grep tool or Read a known filename.
- The base taskmanager clone has untracked scratch (`44_refined-body.json`, `TaskManager.Api/_publish/`) that is not ours; leave it.

## Links
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md
- taskmanager-5838-phase-group-min-width-0-shrinks-group-lanes-overflow-overlap-triaged-v8-e2-u8.md (same "triage-lane session, no code" shape)
