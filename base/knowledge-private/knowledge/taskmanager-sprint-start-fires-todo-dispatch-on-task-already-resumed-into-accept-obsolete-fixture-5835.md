---
title: TaskManager 5835 - sprint start fires a TODO dispatch for a task that is resumed into "accept obsolete" 77 ms later
source: JengoWork task 5835 (board 3), get_task_activity + get_available_actions read-only
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, sprint-start, todo-dispatch, misfire, accept-obsolete, human-lane, board-3]
relevance_to_jengo: a TODO dispatch can name a transition (plan backlog -> execute backlog) that is no longer the task's live state; the live lane decides whether there is any work at all
---
# TaskManager 5835: dispatch names "execute backlog", live lane is "accept obsolete"

Date: 2026-10-22. Task 5835 "[test 5802] create-in-ready-lane drain verificatie (coordinator)", board 3.

## What the task is
A throwaway fixture. the owner created it on 2026-10-18 straight in the draft ready lane to prove the drain fix (PR #522, live v699, passed). Empty description, no branch, no PR, no worktree. a team member a team member proposed obsolescence on 10-20 (comment + move to `accept obsolete`, "waiting for a human to approve").

## Why it was dispatched anyway (activity log, UTC)
- 10-21 20:36 sprint 25 ended: `accept obsolete` -> `plan backlog`.
- 10-22 03:48:14.507 sprint 35 started: `plan backlog` -> `execute backlog` (this is the transition in the dispatch prompt).
- 10-22 03:48:14.584 same sprint start: `execute backlog` -> `accept obsolete` ("resumed in accept obsolete"), 77 ms later.
- The same thing happened at sprint 25 start (10-20 11:26): the fixture was pulled into `execute backlog` and an agent run was queued.

So the dispatch is correct about what happened and wrong about where the task is by the time the session reads it. A sprint start restores each task's previous lane, and the TODO trigger fires on the first hop.

## What to do (done here)
1. Read the live lane first (`GET /task/{id}`), then `get_task_activity` when the prompt's transition and the live lane disagree. Two moves less than 100 ms apart are the signature.
2. `accept obsolete` is a human-approval lane. `get_available_actions` lists `approve_obsolete` as "available" to the agent token, but the action text says "Human only" and the lane exists so a human signs the proposal off. Do not self-approve; obsolete is a terminal status like done.
3. No comment (the lane already says it; an earlier Jengo comment and three human comments cover it), no status move, no scores, no worktree. Emit `HUMAN_ONLY: <reason>` on stdout so the cooldown extension stops the next sprint start from re-queuing it.
4. `report_handler_outcome` is for Refinement/Quotation handler runs; an execute-backlog TODO dispatch is not one, so it was not called.

## Left for a human
Approve the obsolescence of 5835 (or drop it from the sprint). Until then every sprint start will re-dispatch it.

Related: [[taskmanager-5541-bump-confidence-on-approve-already-covered-by-accepted-score-propose-obsolete-not-build]] (obsolescence is proposed by agents, approved by humans).
