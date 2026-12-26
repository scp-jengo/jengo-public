---
title: TaskManager 5407 - human-input lane as a static holding lane (PR #349); entering it drops the agent assignee from the central transition hook; 78 < 80 is held again; API-test gate traps
source: JengoWork task 5407 (board 3, epic 5403), TODO re-dispatch 2026-10-14, <github-org>/taskmanager PR #349
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, typed-lane, 5397, human-input, static-hold, assignee, transition-event-service, confidence-hold, comment-gate, scores-gate, xunit, vitest, 5407]
relevance_to_jengo: where a "lane X changes who owns the task" rule belongs (one central hook), what "static" means in code for a human-input lane, and four traps hit while verifying (move gates in API tests, dotnet test flag, vitest/xunit under load, 78 vs 80).
---

# What "static holding lane" means in the code (PR #349)

A lane typed `human-input` (`LaneTypes.IsStaticHold`) is:
- never planning backlog (`SprintLifecycleService.IsPlanningLane`: sprint assign 400s, sprint Start skips it, Sprints screen leaves it out);
- never touched by the confidence monitor (no back-step, no advance hold);
- collapsed by default on the board with a dashed amber style (own open/close choice remembered).
Round 1 built those three. The assignee line of the spec ("set to the human responsible, not Jengo") was left out first because nobody can be chosen automatically.

# Round 2: the assignee half that CAN be done safely

`HumanInputLaneEntry.ApplyAsync`, called from `TransitionEventService.RecordCoreAsync` (the one post-commit hook every lane-changing path already calls: drag/drop, REST, v2 PUT, agent moves): entering a human-input lane from a non-human-input lane drops `User.IsAgent` assignees, keeps any person, and posts one `[HUMAN-INPUT]` system comment when no person is left. Moving between two human-input lanes does nothing. The v2 call `PUT status + assignees.add [person]` survives the rule (add happens first). Choosing the person automatically stays open (per-lane default, or #5398 Jev routing) - the owner's call.

Rule of thumb: a rule about what a lane transition does to ownership goes in the central hook, never in a controller - there are 8+ move paths.

# Traps hit while verifying

1. **API tests that move a task through the real endpoint hit the move gates.** Seed scored (`value/effort/urgency/intentConfidence`) or the scores gate 422s on leaving the intake lanes; and moving into/out of an "explanation lane" (e.g. `prioritization input`) needs a comment from THE MOVER first (`POST /api/v2/task/{id}/comment` by the same client) or the comment gate refuses. Neither shows in the lane name.
2. **`dotnet test --no-incremental` is not a valid switch** (MSB1001, whole run dies). Use `dotnet build --no-incremental` then `dotnet test --no-build`.
3. **Two heavy runs at once give false results.** The full xunit suite next to a full vitest run: vitest reported 528 tests / 10 worker errors (real: 769/769 alone) and an xunit retry-window test (`AutoTestDispatchApiTests...afterTheRetryWindow`) failed (17/17 alone). Run them one after the other, and re-run the lone failure in isolation before calling it a regression.
4. **Score 78 is held exactly like 72.** The server refused `busy -> review` with a 403-style body ("held for human approval (implementation_confidence 78 < threshold 80)") and `todo -> review` is not an allowed jump at all. Parking in `feedback` needs its own explanatory comment first (comment gate), with the score in the same PUT. Do not nudge the score to 80 to get through; say what is unsettled and let a human approve (see `taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454.md`, `taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121.md`).

# Reuse

- Re-dispatch of a finished PR: `gh pr view --json mergeable` live (it had gone CONFLICTING), merge develop (only AGENT_PROGRESS.md clashed, keep both entries), then look for the one gap behind the low score and close it, instead of re-asking.
- Related: `taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533.md` (same typed-lane vocabulary, same central hook).
