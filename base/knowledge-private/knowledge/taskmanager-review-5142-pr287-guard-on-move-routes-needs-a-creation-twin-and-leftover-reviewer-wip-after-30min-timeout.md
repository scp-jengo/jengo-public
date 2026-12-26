---
title: TaskManager 5142 / PR #287 (testing vs acceptance) review - a guard on the move routes needs a creation twin; a timed-out reviewer leaves uncommitted WIP in the worktree; a new test assertion must wait for the LAST write
source: JengoWork task 5142 (board 3, TaskManager), REVIEW dispatch 2026-10-09 (second review session; the first timed out at 30 min with nothing posted)
type: pattern
date_integrated: 2026-10-09
tags: [taskmanager, review, acceptance-gate, agent-guard, create-route, flaky-test, worktree, stacked-pr, jengowork]
relevance_to_jengo: any review in a worktree that already exists, any agent-restriction guard (move/create/update parity), any test that waits for one side effect and then asserts a later one
---

# 5142 / PR #287 - separate automatic TESTING from human ACCEPTANCE

PR #287 is stacked on #284 (task 5024, approved, waiting for the owner's go because merging the jengo-agi twin
self-deploys). Verdict: code APPROVED with two small reviewer fixes pushed on the branch; merge held (see "Merge"
below). Full suite 1270+ pass with exactly the 4 failures the clean #284 base has (MoveBoard DoR + 3
WorkflowPolicyEngine), vitest 355 pass + the 33 AppSidebar.test.tsx failures that also fail on the #284 base (proved
on a detached base worktree with node_modules junctioned in, junction removed with `cmd /c rmdir` BEFORE
`git worktree remove`).

## 1. A previous REVIEW session that timed out leaves its work UNCOMMITTED in the worktree

`agent-a7a1a4` (REVIEW, 30 min limit, "Timed out after 30 minutes") posted no comment and committed nothing, but
five files in `C:\projects\taskmanager-5142` were modified 5 minutes before my session started. `git status` in an
existing worktree is the first thing to read: those edits were a real review finding (below), not the implementer's
leftovers. Triage: read the diff, check the new test exists, run it, then adopt and commit it under your own verdict.
`GET http://localhost:8199/api/agents` shows the earlier session's `errorMessage` and times. The `POST .../worktree`
self-report needs a JSON body written without shell backslash mangling (Bash `-d '{"worktreePath":"C:\\..."}'` gave
`invalid JSON body`; use forward slashes or PowerShell).

## 2. Move-route guard without a creation twin (the real finding)

The PR's `CheckAcceptanceEntryAsync` stops an agent from handing a task to the human's acceptance lane except from
the automatically tested lane (so a task never reaches the human with no test run behind it). It was wired into all
five MOVE routes (Move, Action, MoveToBoard batch, ClickUp-v2 status PUT, legacy Tasks move) but not into the two
CREATE routes: `POST /api/items` and `POST /api/v2/list/{id}/task` accept a lane/status, so an agent could simply
create the task in `acceptance`. The done lane already had a creation guard (`CheckTerminalCreate`); acceptance did
not. Fix: `VerifyGateService.CheckAcceptanceCreateAsync` (agents only, only when the board opted into automated
testing; both routes; theory test for native + v2: agent 403, human allowed, opted-out board unchanged). The two
guards share `BoardHasAutomatedTestingAsync` now.

**Rule of thumb for any "agent may not put a task in lane X" guard:** list every place a WorkItem gets its
`SwimlaneId` (`grep "SwimlaneId = "` in Controllers/Services): Move, MoveToBoard, Action, ClickUp-v2 PUT, Tasks move,
workflow-approval execute, Create (native), Create (v2). System moves (sprint carry-over -> planned lane, deploy
confirm -> testing, check auto-revert) only go backwards and are fine. A guard that exists on N-1 of them is the bug.

## 3. A new assertion after "wait for the comment" must wait for whatever is written AFTER the comment

`AutoTestDispatcher` writes `AutoTestRun(Failed)` -> failure comment -> `QueueBlockerAsync`. The PR's updated test
waited for the comment (`WaitAsync(comments >= 1)`) and then `SingleAsync`-ed the blocker RoutingEvent: green 3/3 in
isolation, "Sequence contains no elements" once under the parallel full-suite load. Fixed by waiting for the notice
too. Reproduce a suspected race by running the single test alone 3 times (passes) AND inside the class filter (fails):
the difference is host load, not logic.

## 4. Merge

A stacked PR whose parent is "approved, waiting for the owner's go" is not merged into the parent branch (that would
change the content the owner is about to approve and make its approval stale) and cannot go to develop yet. Same shape
as 5052 / 5134: task to `feedback` with review_confidence, comment names the order (merge #284 + jengo-agi#253 with
the owner's go, retarget #287 to develop, merge develop into it - only AGENT_PROGRESS.md conflicts).

## Things checked and found sound (so the next reviewer does not redo them)

- Only three code paths write `HumanAcceptance`: `ApplyConfidenceUpdate` (native update + v2 PUT), the Accept action,
  and the reset in `ActivityLogger`. All three refuse agents/scoped keys (`MaySignOff`) and need Full board level.
- Self-heal: the two new WorkItems columns are `TryExec`'d at Program.cs ~714, before the first EF query on
  WorkItems (~722); `AutoTestRuns` is `CREATE TABLE IF NOT EXISTS` and only used at request time.
- Verdict is withdrawn on every entry into acceptance (one place: `ActivityLogger.Log`), so an earlier round's
  sign-off never carries over; the DONE audit line names the signer.
- Known minor, not blocking: in the v2 PUT a human's verdict is applied to the tracked entity before the status move,
  so a refused move (`LogViolationAsync` saves tracked changes) can leave the verdict recorded; the Accept action
  endpoint handles this properly with a preview and a rollback of the in-memory value.
