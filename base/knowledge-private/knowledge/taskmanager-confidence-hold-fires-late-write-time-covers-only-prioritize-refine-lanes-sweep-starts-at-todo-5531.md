---
title: TaskManager confidence hold fires late - write-time hold only covers prioritize/refine lanes, the sweep only starts at to-do, and approvals are not remembered (task 5531)
source: JengoWork task 5531 refinement; meeting GF4ODY (live, 2026-10-14); timelines of tasks 4454, 5246; code on <github-org>/taskmanager origin/develop
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, advance-hold, confidence-monitor, intent-confidence, 5265, 5275, 5522, 5531, jengo-agi, dispatch, governed-board]
relevance_to_jengo: explains why a low intent score never stops the pipeline early, and why the owner approves the same hold repeatedly. Read before touching ConfidenceAutomationService.cs or the jengo-agi poll filter.
---

# What the owner saw

Meeting GF4ODY (14 Oct 2026): task 4454 sat in acceptance, held again for `intent_confidence 75 < 80`, after having passed refine, plan, build, review, deployment and (manual) testing. His words: it should have stopped when the intent score was low, so a human approves in an early step "and then we didn't need that approval later".

# Why (verified in code and in the 4454 / 5246 comment timelines)

1. **Write-time hold is narrow.** `ConfidenceAdvanceService.OnConfidenceSetAsync` only acts when the task sits in a lane whose `ConfidenceStages.StageOfLane` is prioritize, refine, execute(to-do/busy), review or testing. Schedule (`someday`/`soon`/`prioritized`), Quotation, Plan (`planned`), parking lanes (`needs input`, `feedback`, `blocked`), deployment and acceptance map to null, so a low intent score written there changes nothing. It also reads only the score of the CURRENT lane's stage (an intent write while in to-do is ignored).
2. **The sweep starts late.** `ConfidenceMonitorBackgroundService.SweepBoardAsync` skips every task before `ExecuteTodo`, so a low score on a `planned` task (4599, 5382, 5398 at the time) is only noticed once the task is in to-do or later. On 4454 and 5246 the first hold appeared in `review`, AFTER the implementation was done (PR #316 / #315 already built).
3. **The sweep re-holds after every approval.** Approve (and a human lane move) only clears `AdvanceHoldStage`; nothing remembers the accepted score, and the sweep skips only tasks with an ACTIVE hold. 4454: approved 08:58 -> held again 09:00; moved review->deployment 09:19 -> held again 09:20; moved ->testing 09:55 -> held again 09:59 (acceptance); approved 14 Oct 08:13 -> held again 08:16. Already tracked as task 5522 (planned) - which must cover the lane-move clear path too (comment left there).
4. **jengo-agi ignores the hold when dispatching.** The poll loop (`OrchestrationService.PollForWorkAsync`) has no hold check for to-do/review; only the testing lane has a confidence gate (task 5005: all four scores >= `TestingConfidenceThreshold`, opt-in per board). A held to-do task is therefore implemented in full, then loops in review (watchdog case 4454) because agents cannot move a held task forward (`CheckAdvanceHold`: to-do->busy is the same step and allowed, busy->review is refused).
5. **Board scope.** The whole mechanism is fenced to governed boards (`BackwardTransitionMap.IsGovernedBoardAsync` = a lane named "prioritization backlog" exists). Board 1 (Jengo AGI) has no such lane, so none of this ever applies there - a ticket on board 1 about "the AGI pipeline" is really a TaskManager change plus a small jengo-agi dispatch change.

# Decision taken in the 5531 spec

Hold at write time in every pre-execute lane (incl. someday/soon/planned/needs input), extend the sweep to those lanes for intent, make the AGI skip to-do dispatch for an intent hold, and gate on 5522 so one approval sticks. Making board 1 governed was left out as a separate the owner decision.

# Reuse

- Reading a hold timeline: the `[CONFIDENCE]` system comments (written by user "unknown") + `advance_hold_*` fields on `GET /api/v2/task/{id}` are enough; no DB access needed.
- Scanning all boards for held tasks hits HTTP 429 quickly - sleep and retry, do not parallelise.
- Related: `taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454.md`.
