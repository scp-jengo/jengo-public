---
title: Epic dispatched as TODO = drive the children (unblock stale-blocked tasks), and the blocked->todo PUT needs a comment FIRST
source: JengoWork task 3629 (JCW commercial control-plane epic, board 31), TODO dispatch 2026-09-21
type: pattern
date_integrated: 2026-09-21
tags: [jengowork, epic, umbrella-task, status-gate, comment-gate, board-31, jengo-cloud-plane]
relevance_to_jengo: any epic/umbrella dispatched as TODO whose children sit in blocked with "resume once X lands" comments
---

# Epic 3629 dispatched as TODO: the job is coordination, and two traps

## Core Claims
1. Epic 3629 had one comment (the letter-graph) and was moved `planned` -> `todo` by the owner two minutes
   before dispatch (check `GET /api/items/{id}/activity`, not only comments). A human moving an epic to
   `todo` means "drive it now". Do not implement the epic as a leaf task and do not silent-exit; read the
   children (3630-3647), verify each blocked child's documented blocker against the live repo, and re-queue
   the ones whose blocker is gone. Extends `umbrella-task-contract-pattern.md` (contract doc already existed
   here: ARCHITECTURE.md).
2. Nothing un-blocks a blocked child automatically. L (3641) and Q (3646) sat `blocked` for 3 days with
   "will resume once K / H reach review/testing" although K (PR #15) and H (PR #14) had merged on
   2026-09-19. The epic dispatch is the only place that notices. Verify merge state with `gh pr view` (use a
   token that is authorised for that org: the default keyring gh cannot see that private repo), not with the
   child status alone.
3. TRAP: `PUT status` out of `blocked` (an explanation lane) without a prior comment does NOT return `err`
   and does NOT change status. The body is `{"gate":"comment","missing":["comment"],"taskId":N,"reason":"this
   task needs a comment explaining the move from 'blocked' to 'todo' ..."}` - no `id`, no `status`. A
   `.get("err")` check reads it as success. Order: POST the explaining comment first, then PUT, then re-GET the
   status. Same lane set as the jengo-agi COMMENT GATE (needs input, feedback, review, blocked).
4. Chain unblocking is one hop at a time: with L -> M -> {N, O} -> R, only re-queue a child whose direct
   predecessors are all merged. Re-queuing M while L is still `todo` just makes M re-block itself.

## Epic own status
Epic with un-started children cannot go to `review`. Used `blocked` + a roll-up comment + honest low
`implementation_confidence` (20) and told readers how to re-arm ("move back to todo"). Trade-off: a blocked
epic is not re-dispatched, so the next roll-up needs a human or a finishing child to re-queue it.

## Reuse
Roll-up recipe: GET all child tasks (status only), GET each blocked child's last comment, `gh pr view` for the
named predecessor PRs, unblock (comment -> PUT -> re-GET), one epic comment with counts + what needs a human.
