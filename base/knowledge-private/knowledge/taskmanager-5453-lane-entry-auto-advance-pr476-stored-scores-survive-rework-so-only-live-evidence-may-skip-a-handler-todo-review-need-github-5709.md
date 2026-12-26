---
title: TaskManager lane-entry auto-advance (5453, PR #476) - stored scores survive rework, so only live evidence may skip a handler
source: JengoWork task 5453 (epic 5403), taskmanager PR #476, session run-fc5afadf87b7
type: discovery
date_integrated: 2026-10-17
tags: [taskmanager, auto-advance, lane-entry, confidence-pipeline, transition-recorder, 5709, rework]
relevance_to_jengo: any future "skip the agent round when the work is already done" feature (5709 to-do/review provider, 5443 testing lane) hits the same stale-evidence trap and can reuse the same hook and gate cascade
---

# What shipped

One hook in `TransitionEventService.RecordCoreAsync` (the single post-commit hook every lane-changing path calls) asks the new `LaneEntryAutoAdvance.DecideAsync` two read-only questions before the executor contract is built: (1) is there positive proof the entered lane's work is already done, (2) does the WHOLE gate cascade to the next lane pass for an agent (`WorkflowActionService.EvaluateGatesAsync` + the async deploy-verified gate). Both yes: the system moves the task on as a SECOND audited transition (actor `Lane auto-advance`, `[AUTO-ADVANCE]` comment), no handler queued. Any error or "no" runs the handler as before. Kill switch `LaneAutoAdvance:Enabled=false`. Providers: prioritization backlog, deployment, automated-testing lane. Doc in the repo: `docs/lane-entry-auto-advance.md`.

# The structural insight (why to-do and review have no provider)

Nothing in TaskManager resets `implementation_confidence`, `review_confidence`, `test_confidence` or `merged_in_version` on a rework round (grepped: no code nulls them; a back-step only deletes the accepted-score markers, task 5522). So a stored score on entry can mean "done this round" OR "left over from the last round". A provider that trusts the stored score alone would skip exactly the rework a human or the review loop asked for. Rule used: a provider must pair the stored fact with LIVE, cheap evidence (deployment: the version URL answers a covering build; testing: the task's own check URL + non-empty assertion passes now, via the new read-only `TaskCheckService.ProbeAsync`; prioritization: the four triage scores set and intent clears the threshold, which only the triage handler writes). To-do and review have no such live signal without GitHub (PR merged/approved AFTER the round started) - that is follow-up 5709, with a freshness rule and fail-closed on any lookup error.

# Reusable pieces and traps

- Side-effect parity with `ConfidenceAutomationService.TryAdvanceAsync`: fill merged version on acceptance entry, `FillConfidenceScoresOnAcceptanceAsync`, `OnLaneChangedAsync`, fire the task check on a testing-kind target. Copy that list when writing another system hop.
- A system hop goes through `RecordCoreAsync(..., readyAdvanceDepth + 1)` so a chain (review -> deployment -> testing -> acceptance) happens in one move and stays depth-capped.
- `ConfidenceStages.AddCommentOnceAsync` only de-dups against the task's LATEST comment.
- Tests that seed intent_confidence 90 into the prioritization backlog now get auto-advanced past it; seed 60 when the test is about something else (4 tests changed).
- Long `dotnet test` (2767 tests, 7m39s): start it detached with output to a task-stamped log, then block on a foreground `until grep ... ; do sleep 10; done` with timeout 590000. Monitor notifications do not reach a headless session.
- Board 3: `todo -> review` is not an allowed transition, hop through busy. An honest implementation_confidence 68 (< 80) parks the task behind the advance hold; the owner approved it within a minute, 18 seconds before a status note I had just posted, which therefore went stale (JengoWork cannot delete comments - post a one-line correction).
- Adopted a dead session's worktree safely: `git worktree list | grep <id>`, newest file mtime vs `date -u` (> 1h old), and `curl localhost:8199/api/agents` showing only the current agent on the task. Then checkpoint-commit, merge develop, `dotnet build --no-incremental`, test.

# Connections

- [[taskmanager-5428-move-menu-valid-destinations-pr350-dead-session-wip-adopted-across-5417-restructure-and-confidence-hold-at-68]] - same dead-WIP adoption + hold pattern
- [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]] - the hold that parked this task
- [[taskmanager-5522-accepted-score-marker-stale-acceptance-after-rework-and-selfheal-index-name-drift]] - what a back-step does and does not reset
- [[taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531]] - the write-time confidence advance this hook complements (it catches the ENTRY case)
