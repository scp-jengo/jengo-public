---
title: New "no agent spawned" drop branches must pass countTowardLoop:false / set a cooldown — a well-documented convention gets missed by new code
source: JengoWork task 3760, jengo-agi PR #206 (review session, 2026-09-19)
type: pattern
date_integrated: 2026-09-19
tags: [jengo-agi, orchestration, code-review, loop-detection, auto-block, recurring-bug]
relevance_to_jengo: jengo-agi's OrchestrationService.cs has TWO documented production incidents (2026-07-10, 2026-07-30) from exactly this bug class, with an established fix convention already in the file — new code can still reintroduce it because the convention isn't enforced by any test or lint, only by a reviewer noticing the pattern.
---

# Jev pre-flight classifier reintroduces the zero-work loop-count bug (task 3760, PR #206)

## Core Claims

1. `OrchestrationService.ProcessWorkQueueAsync`'s per-task loop has an established convention: any code path that decides NOT to spawn an agent for a task must call `RecordTaskProcessed(..., countTowardLoop: false)` — never the default `countTowardLoop: true`, which is reserved for paths that actually spawned an agent (or genuinely allowed dispatch to proceed).
2. This convention exists because of two prior incidents in the same file: a 2026-07-10 incident where "stale-dispatch drops plus spend-limit no-ops pushed 21 healthy tasks into AUTO-BLOCKED" (fixed in commit `f89d3ca`), and a 2026-07-30-era comment about the same class of false-positive AUTO-BLOCK.
3. PR #206 (Jev pre-flight classifier, task 3760) added three new "don't spawn an agent" branches and got the convention wrong in two different ways:
   - `skip-already-done` and `blocked-on-dependency` called `RecordTaskProcessed(work.Id, workStatus, work.Title, url: work.Url)` — the default `countTowardLoop: true` — instead of passing `countTowardLoop: false`.
   - `needs-human-review` didn't call `RecordTaskProcessed` at all, leaving no cooldown entry.
4. Both are real, concrete production bugs, not style nits: (a) a task Jev repeatedly classifies as `blocked-on-dependency` accumulates `ProcessCount` each poll cycle it stays at the same status (since `isForwardProgress` is false when the status doesn't change), crossing `LoopThreshold` (3) within a few hours and `AutoBlockThreshold` (10) within roughly a day — silently `[AUTO-BLOCKED]`-ing a task the classifier itself judged as "may clear soon, re-queue don't drop"; (b) a task classified `needs-human-review` has zero cooldown, so the queue-eligibility filter (`!IsTaskInCooldown(item.Id, item.Status)`) re-admits it on literally the next poll (~60s later or sooner on signal), causing an unbounded tight loop of real `jev.py` subprocess + OpenRouter API calls until a human manually changes the task's status.

## Key Concepts

- **`RecordTaskProcessed(taskId, status, taskName, countTowardLoop=true, url="")`** — the one helper in `OrchestrationService.cs` that (a) sets a cooldown entry (`_taskCooldowns`, consulted by `IsTaskInCooldown`, backoff schedule `{30,60,120,240,480}` minutes) and (b) optionally increments a loop/auto-block counter (`_loopTracking`, `ProcessCount`, `LoopThreshold=3` fires a watchdog re-check, `AutoBlockThreshold=10` posts `[AUTO-BLOCKED]` and is treated as terminal by every downstream review/todo prompt in this codebase).
- **`countTowardLoop`** — must be `false` whenever the call site did NOT actually dispatch an agent. The loop counter's whole purpose is "how many times has an agent tried and failed to move this task forward" — a drop/skip is not a failure to make progress, it's a deliberate decision not to try, and conflating the two is exactly what caused the 2026-07-10 incident.
- **Zero-cooldown drop paths** are a second, distinct failure mode from the loop-counter one: skipping `RecordTaskProcessed` entirely (rather than calling it with `countTowardLoop:false`) leaves the task fully eligible for immediate re-pickup, since the ~60s poll loop's only gate on re-admission is cooldown, not loop count. This was ALSO already incident-documented in the same file (task 869e36xjd, "redispatched 3x same-day") — the fix there was likewise "always call `RecordTaskProcessed`, just with `countTowardLoop:false`," never "skip the call."

## Key Relations

- New "drop without dispatch" branch in `ProcessWorkQueueAsync` → must call `RecordTaskProcessed(..., countTowardLoop: false)`, always, no exceptions — this closes BOTH failure modes (loop-count false-positive AND zero-cooldown tight loop) with the one existing call.
- A classifier/gate that produces a "this will probably resolve on its own soon, don't drop it permanently" verdict (blocked-on-dependency, rate-limited, human-assignee-holds-it, etc.) is semantically the SAME shape as every prior documented drop-path incident — always check it against this convention specifically, since a fresh implementer has no reason to already know about the two historical incidents.

## Architecture / Mechanism

`OrchestrationService.cs`'s main poll loop runs every ~60s (or immediately on `_pollSignal`). Each iteration:
1. Selects one eligible work item via `SelectPrimaryFromBusiestBoard(..., item => !IsTaskInCooldown(item.Id, item.Status) && ...)` — cooldown is the ONLY gate on re-admission to the eligible set.
2. Runs a sequence of rule-based / classifier drop checks (human-assignee guard, human-owned-status guard, stale-live-status guard, and now Jev pre-flight) — every one of these that decides not to spawn an agent is expected to call `RecordTaskProcessed(..., countTowardLoop: false)` before `continue`-ing.
3. Only the actual `SpawnAgentAsync` success path calls `RecordTaskProcessed` with the default `countTowardLoop: true`.

## Implications for Jengo

- When reviewing (or writing) any new branch inside `ProcessWorkQueueAsync` that ends in `continue` without calling `_agentCoordinator.SpawnAgentAsync`, always check whether `RecordTaskProcessed` is called, and if so, whether `countTowardLoop: false` is passed. This is now a standing review checklist item for this specific file — the existing 70-item numbered-check list in the review prompt doesn't yet have a general-purpose version of this ("new drop path in this file skips the established cooldown/no-loop-count convention"); this doc + the reviewer's own CHANGES REQUESTED comment on PR #206 is the record until/unless that checklist gains its own numbered entry.
- The bug is currently DORMANT: `jev.py` doesn't exist yet at the default `Jev:ScriptPath`, so `JevPreflightService.ClassifyAsync` always short-circuits via the `File.Exists` check and returns `null` before ever reaching the buggy branches. It becomes live the moment `jev.py` is deployed and starts returning real classifications — worth flagging to whoever deploys `jev.py` even after the code fix lands, in case the fix PR and the `jev.py` deployment happen out of order.

## Connections to Existing Knowledge

- Sibling incident already referenced inline in `OrchestrationService.cs` itself: commit `f89d3ca` ("spend-limit long backoff + no loop-count on zero-work dispatches"), and the in-file comment at the "stale-dispatch drop" branch citing task 869e36xjd ("redispatched 3x same-day" — the zero-cooldown variant).
- No prior jengo-knowledge-private doc captured this convention explicitly as a named, reusable pattern before this one.

## Actionable Takeaways

- Verdict on task 3760 / PR #206: CHANGES REQUESTED, sent back to `todo`. Fix is a one-line change at 2 call sites (`countTowardLoop: false`) plus adding the missing `RecordTaskProcessed(..., countTowardLoop: false)` call to the `needs-human-review` branch — no new mechanism needed, matches the pattern already used at lines 1737/1757/1772 in the same file.
- Future PRs touching `OrchestrationService.ProcessWorkQueueAsync`: grep for every new `continue;` in that method and confirm the drop is either (a) genuinely a "let it be re-picked-up next poll with no memory" case (rare, and should say so explicitly in a comment) or (b) calls `RecordTaskProcessed(..., countTowardLoop: false)`.

## Update 2026-10-14 (task 5398 review)

- The convention fix this note asked for is still NOT on develop: `OrchestrationService.cs` ~1987-2005 still calls `RecordTaskProcessed(...)` with the default `countTowardLoop: true` for skip-already-done / blocked-on-dependency, and has no cooldown for needs-human-review.
- `jev.py` now exists at the default path (jengo-system-private `1573755`, committed 2026-10-14), so the bug is no longer dormant because of a missing script; it is dormant only because no OpenRouter key is reachable by the script or by `Jev:ApiKey`. Setting a key wakes it up.
- Follow-up filed as task 5584 (must land before Jev is enabled). See [[jev-5398-script-backend-wins-over-apikey-merge-comment-claimed-timeout-test-and-3760-loop-bug-still-live]].
