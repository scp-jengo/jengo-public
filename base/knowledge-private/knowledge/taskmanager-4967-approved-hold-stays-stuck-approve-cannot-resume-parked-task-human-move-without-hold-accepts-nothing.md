---
title: TaskManager - why an APPROVED confidence hold still leaves a task stuck (task 4967): approve cannot resume a parked task, a human move without a hold accepts nothing, prompts never say "stay put"
source: JengoWork task 4967 (TODO re-dispatch after the owner's "its approved but it gets stuck every time"), PR <github-org>/taskmanager#429, follow-ups 5668 / 5669 / 5670, 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, advance-hold, confidence-monitor, approve, needs-input, parking-lane, scores-gate, urgency, agent-prompt, 5265, 5522, 5540, 5546, 5666]
relevance_to_jengo: an agent that gets a 403 "held for human approval" decides, on its own, where to leave the task. Moving it to needs input silently turns the human's later Approve into a no-op. Read before parking any held task, and before touching ConfidenceAdvanceService.OnHoldApprovedAsync.
---

# The case (task 4967, all times 16 Oct, from GET /api/items/4967/activity)

- 12:28 the owner moves blocked -> todo (admin override of the comment gate). Intent confidence is 55.
- 12:30:26 the confidence monitor holds the task for that same 55 ("no backward-map edge from to-do back to Prioritize"). 12:31 the owner approves (approval number 1).
- 13:15:21 the agent moves todo -> busy and the hold appears in the same second, in the write-time format ("advance hold set: implementation_confidence 78 < threshold 80 (stage execute)", the monitor's rows append "; <why>"). Inferred, the request body is not logged: the PUT carried `implementation_confidence=78`, the hook ran after the lane change, stage = execute, 78 < 80, so the task is parked ON the hold in busy.
- 13:15:41 the agent cannot go busy -> review (403), so it moves busy -> needs input (the orchestration prompt lists "score-gate failure" as a needs-input reason).
- 13:20 the owner approves (approval number 2). Recorded, but the task does not move: it sits in needs input.
- 13:24 the owner moves needs input -> todo by hand; the `scores` gate refuses (missing: urgency) and he needs an admin override. A new agent session is then dispatched and re-discovers everything.

# Mechanism (three separate holes)

1. **Approve only advances a task that sits in the held stage's own lane.** `ConfidenceAdvanceService.OnHoldApprovedAsync(heldStage...)` returns `Outcome.None` when `StageOfLane(lane) != heldStage`; needs input / blocked / feedback have no stage. The acceptance row IS written (AcceptScoreAsync) but nothing moves. There are two `OnHoldApprovedAsync` overloads on develop after the 5546 / 5540 squash merges; the one without `actorIsAdmin` is dead code.
2. **Leaving needs input re-runs the intake score gate.** `VerifyGateService.CheckScores`: `fromIntake` is true for the intake lane kind, which includes needs input, so ANY task leaving it needs value, effort, urgency and intent_confidence. Refinement sets value / effort / intent but this task never had urgency, so a task that left intake weeks ago is stuck behind a gate it cannot pass without an admin.
3. **A human forward move with no active hold accepts nothing.** `TransitionEventService.RecordTransitionAsync` only records an acceptance inside `if (!isAgent && AdvanceHoldStage != null)`. the owner moved the task on twice with intent 55 (5 Oct refined -> todo, 16 Oct blocked -> todo); the monitor sweep (judges PRIOR stages of any task at to-do or later) held it again minutes later because no acceptance existed. Same family as 5522 / 5540, but not covered by them.
4. (prompt side) `BuildTodoTaskPrompt` in jengo-agi never mentions the hold. It says "send the score in the SAME PUT as the move" and offers needs input as the fallback. Only the watchdog prompt (STEP 1.5 D) handles the 403, and it says "park on feedback". Result: 4967 -> needs input, 4454 -> feedback, 4489 -> stayed in busy. Staying in the stage lane is the only variant where Approve carries the task forward.

# Live proof of the designed path (same session)

After the owner's approval the accepted score (execute, 78) is stored. This session did: `PUT status=busy` WITHOUT any score field (no write-time hook, no hold), one comment (the busy -> review move needs a comment written by the mover since entering busy), `PUT status=review` -> HTTP 200, no hold, `implementation_confidence` still 78. So: once a score is accepted, do not re-send it; a different value revokes the acceptance (RevokeChangedAsync) and re-holds.

# Agent recipe (until 5668 / 5669 ship)

- Hold parks the task in its stage lane (busy): leave it there. One comment with the PR link and evidence, say you wait for the approval of the hold. Do NOT move to needs input.
- If the task is already in needs input with an approved hold: expect a human to move it; the move out needs all four triage scores (check urgency; fill it honestly via PUT only if it is null and the 422 `missing` names it).
- Never raise a score to clear a hold; never re-send an unchanged accepted score.

# Board 3 task creation traps (hit while filing the follow-ups)

- `POST /api/v2/list/3/task` with `status: backlog` -> 400 text/plain "status 'backlog' does not exist on this list" (board 3 lanes: draft, ready, prioritization backlog, ...). `ready` -> 422 gate `scores` (creation past intake needs value/effort/urgency/intent). `draft` -> 200. Board 1 (Jengo AGI, list 1) accepts `backlog`.
- The 400 has an empty-looking body for a JSON parser: `curl -i` shows the plain-text reason.

# Follow-ups

- 5669 approval must resume a task parked in needs input / blocked / feedback; leaving a parking lane back to where it came from must not re-run intake scores.
- 5670 a human forward move must accept below-threshold scores even without a hold (coordinate with 5531).
- 5668 (Jengo AGI board) prompts: leave a held task in its lane; also check the unstick sweeps skip a busy task with advance_hold_stage.
- Related, already open: 5666 (Accept dead-ends on the done DoD "test confidence is scored" after an approved hold).

Related notes: [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]], [[taskmanager-5540-approved-hold-not-remembered-accepted-score-per-field-fix-pr344]], [[taskmanager-5522-accepted-score-marker-stale-acceptance-after-rework-and-selfheal-index-name-drift]], [[taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531]], [[taskmanager-5510-draft-ready-hop-live-verified-by-probe-todo-to-review-goes-through-busy-plus-comment]].
