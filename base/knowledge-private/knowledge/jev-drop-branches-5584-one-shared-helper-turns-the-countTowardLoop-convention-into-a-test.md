---
title: Jev drop branches (task 5584) - one shared helper turns the "no agent spawned => countTowardLoop:false" convention into a test
source: JengoWork task 5584 TODO dispatch, jengo-agi PR #279 (2026-10-16)
type: pattern
date_integrated: 2026-10-16
tags: [jengo-agi, orchestration, jev, loop-detection, auto-block, testing, reflection]
relevance_to_jengo: closes the gap named in the 3760 note (convention enforced only by a reviewer's eye); a future "don't spawn an agent" branch can be added to one switch and is covered by the same tests.
---

# One shared helper for the Jev drop verdicts (task 5584)

Follow-up to [[jev-preflight-classifier-reintroduces-zero-work-loop-count-bug-3760]] and
[[jev-5398-script-backend-wins-over-apikey-merge-comment-claimed-timeout-test-and-3760-loop-bug-still-live]].

## What was wrong (develop, ProcessWorkQueueAsync, Jev block)
- `skip-already-done` and `blocked-on-dependency` used the default (counted) `RecordTaskProcessed` call:
  a task Jev kept skipping reached the watchdog, then `[AUTO-BLOCKED]`, with no agent ever working on it.
- `needs-human-review` set no cooldown at all: Jev (a paid OpenRouter call) was asked again on every ~60 s poll.

## Fix shape (PR #279)
`OrchestrationService.TryDropOnJevDecision(work, workStatus, decision)`: one `switch` over the three
drop verdicts, one shared `RecordTaskProcessed(..., countTowardLoop: false, url: work.Url)`; call site is
`if (TryDropOnJevDecision(...)) continue;`. `dispatch-now`, null and off-menu return false and spawn as before.
Three copy-pasted branches is how the first two drifted; a single path cannot drift per verdict.

## Testing OrchestrationService without its DI graph
The service needs ~12 constructor dependencies, and every older test avoids it by testing static helpers.
That left the drop-path convention untestable. What worked (OrchestrationServiceJevDropTests, 21 tests):
- `RuntimeHelpers.GetUninitializedObject(typeof(OrchestrationService))`, then set only the three fields the cooldown
  path reads (`_taskCooldowns`, `_loopTracking`, `_logger`) by reflection (`Activator.CreateInstance(field.FieldType)`
  copes with the private record types). Reflection can set `readonly` instance fields.
- Assertions use the real code: private `IsTaskInCooldown` (what the poll loop asks) invoked by reflection, and
  the public `GetLoopTracking()` / `GetCyclingTasks()` for the loop counter.
- Teeth: seed two counted dispatches (threshold is 3) and assert a drop leaves the count at 2; 15 repeated
  drops stay un-looped (auto-block is 10). Mutation (`countTowardLoop: true`) fails 9 of 21.
- Side effect to know: cooldown/loop persistence writes `task-cooldowns.json` / `loop-detection.json` into
  `AppContext.BaseDirectory` (the test bin dir); the test class deletes them in Dispose.
- Brittle if those three fields are renamed - the failure is loud (null field lookup), not silent.

## Watch for
- `CollectBatchMatesAsync` runs BEFORE the Jev call and dequeues batch mates; every Jev drop `continue`s without
  putting them back (the spawn-refused path does). They come back on the next poll since they are not on cooldown.
  Pre-existing, left alone in 5584.
- Open PR #274 (Jev prioritization) adds another no-spawn-ish branch right below this block with the default counted call.
- A sibling session posted "Implementing synchronously ... branch task/5584-..." on the task under the shared
  API key while this one was mid-flight; no such branch ever reached origin. Check `git ls-remote` before standing down.
