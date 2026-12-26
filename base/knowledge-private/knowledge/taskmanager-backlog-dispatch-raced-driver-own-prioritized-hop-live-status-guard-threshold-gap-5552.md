---
title: A BACKLOG dispatch for a scratch live-check task raced the driver's own prioritized hop - the live-status guard (orderindex >= refined) does not cover the score-first lanes between backlog and refined (task 5552)
source: JengoWork task 5552 (scratch live check for 5533), BACKLOG dispatch 2026-10-15
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, backlog-dispatch, live-status-guard, orderindex, score-first, prioritized, schedule-backlog, scratch-task, 5552, 5533]
relevance_to_jengo: a BACKLOG-workType dispatch can arrive after the task already left the backlog lane through a lane that sits BELOW `refined` in orderindex, so the "orderindex >= refined" guard says proceed while the work is already done.
---

# What happened

- Task 5552 is a scratch task used to live-check task 5533 (a task reaching `prioritized` on board 3 must hop to `schedule backlog`). It was already triaged once on 2026-10-14 (comment 24163, hop confirmed in the PUT response).
- 2026-10-15 14:22:06Z `jengo claude` moved it draft -> backlog (a second live check). That move queued a BACKLOG-workType dispatch. By 14:24:39Z (2.5 minutes later, no new comment) the task already sat in `schedule backlog`: the driver itself had PUT `prioritized` and the ready-lane hop fired.
- My first GET (within the first minute) still showed `backlog`; the second one, a few minutes later, showed `schedule backlog`. Nothing I did moved it.

# The guard gap

The BACKLOG prompt's LIVE-STATUS GUARD compares the live status' orderindex with `refined`'s and proceeds when it is STRICTLY LESS. On board 3 the statuses between `backlog` (2) and `refined` (10) are the score-first lanes: prioritization input 3, prioritized 4, schedule backlog 5, schedule approval 6, someday 7, soon 8, next 9. A task in any of them has already left the backlog lane (the exit this dispatch exists to perform), yet 5 < 10 reads as "still genuinely backlog". Followed literally, the agent would PUT `prioritized` again and move the task BACKWARD (5 -> 4) or re-run triage on a task another actor just finished.

# Handling used

- Re-GET before any write (the guard's own "recheck before every PUT" rule caught it), no PUT, no comment, no status move.
- Closing line stated the real evidence (status `schedule backlog`, orderindex 5, below refined's 10, but already past the backlog lane) plus the silent-exit phrase so the cooldown detector fires. The template's ">= refined" wording was not literally true here, so the numbers were quoted as they are instead of copied.

# Suggested prompt fix (not applied, needs a jengo-agi build and the owner's go-ahead for any deploy)

In `BuildBacklogTaskPrompt` (AgentCoordinator.cs) make the guard "proceed ONLY while the live status is one of the lanes this workType owns (backlog, needs input, draft/ready on a score-first board)", instead of an orderindex threshold against `refined`. An allow-list of entry lanes is robust to boards that insert lanes between backlog and refined; the threshold is not.

# Reuse

- Scratch/live-check tasks that a human or agent drives through lanes by hand are the likeliest source: the driver's PUT lands seconds after the dispatch is queued. Expect the race and re-GET first.
- Related: `taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533.md` (the hop itself and the board 3 lane typing), `backlog-livestatus-guard-missing-cooldown-trigger-phrase.md`.
