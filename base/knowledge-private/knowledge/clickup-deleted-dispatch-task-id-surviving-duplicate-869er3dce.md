---
title: A backlog dispatch can name a task ID that's already been deleted from ClickUp — the surviving relocation duplicate is the real work, not a reason to stop
source: a client Insights task 869er3ckt/869er3dce refinement session, 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [clickup-refinement, duplicate-tasks, relocation-race, deleted-task, jengo-agi-dispatch]
relevance_to_jengo: third same-day occurrence of the JengoWork-863 relocation-race family — this is the sub-case where the race has already RESOLVED (one duplicate deleted) by dispatch time, which needs a different response than the still-conflicting case
---

# Task 869er3ckt: dispatch target was already deleted; a sibling duplicate with matching content and a stale forward-link was the real live task

## Core Claims

1. The orchestrator dispatched a BACKLOG refinement for ClickUp task ID `869er3ckt`
   ("Scroll to top on page navigation"). `GET /api/v2/task/869er3ckt` returned
   `{"err":"Task not found, deleted","ECODE":"ITEM_013"}` — a clean, unambiguous "this task
   existed and was deleted" response (distinct from a custom-task-id-format error).
2. Searching the target list (`901211620065`, a client Insights) for the same title surfaced a
   LIVE sibling, `869er3dce`, with identical title and original description, still sitting in
   `backlog`. Its own description contained a stale forward-link: `Moved to the a client Insights
   ClickUp board: https://app.clickup.com/t/869er3ckt` — i.e. it self-identified, at creation
   time, as pointing at what is now the deleted task.
3. This is the SAME relocation-race mechanism documented the same day in
   `jengowork-863-duplicate-relocation-race-conflicting-canonical.md` (JengoWork task 863: a
   meeting-action-item gets manually "moved" to the real ClickUp board, sometimes twice,
   producing duplicates whose boilerplate text points at each other) — but a DIFFERENT resting
   state. In 863's case both duplicates were still live and disagreed about which was canonical,
   which correctly routed to `needs input` (no way to resolve from code alone). Here, only ONE
   duplicate remains live — the other was cleaned up (likely by the owner, the creator of the
   surviving task per its `creator` field) before this dispatch fired. There is no live conflict
   to adjudicate; the dispatch ID is simply stale.
4. Distinguishing the two cases is a single API call: does the dispatched ID 404/"deleted", or
   does it return real content? If it 404s and exactly one sibling with matching title/content
   exists in the target list, that sibling IS the task — refine it, don't stop.
   If the dispatched ID resolves fine AND a second live sibling also exists, that's 863's case —
   stop and route to `needs input` instead.

## Implications for Jengo

- A dead dispatch task ID is not automatically a "can't proceed" signal the way a live-status
  guard trip is — those guards (AUTO-BLOCKED marker, orderindex-past-refined) all assume the
  task still exists. A 404/deleted response needs its own branch: search the list by title
  before concluding there's nothing to do.
- Don't silently guess a replacement ID from vague similarity — verify concretely (exact title
  match in the SAME list, and ideally a same-day `date_created` plus a forward/back link between
  the two IDs) before treating a different task as "the same work."
- Post one comment on the surviving task explaining the ID substitution (what was dispatched,
  what's actually live, why) so a human reviewing the ClickUp history isn't confused later —
  same spirit as 863's reconciliation comments, just simpler since there's no conflict to flag.

## Connections to Existing Knowledge

- [[jengowork-863-duplicate-relocation-race-conflicting-canonical]] — same root mechanism
  (manual cross-tracker "move" creates ClickUp duplicates with self-referential boilerplate),
  the other branch of the same decision tree (still-conflicting vs. already-resolved).
- `jengo-knowledge-private/knowledge/clickup-api-task-id-mismatch-verify-before-act.md` —
  general "assert response.id matches the requested ID" discipline; this note extends it to the
  specific case where the response is a clean 404 rather than a silently-wrong task.

## Actionable Takeaways

- On any `Task not found, deleted` (ECODE ITEM_013) response for a dispatched task ID, before
  treating the task as gone: search the target list for an exact title match. A relocation
  duplicate that already got cleaned up is a strong candidate explanation, especially if the
  candidate's own description references the dead ID or was `date_created` the same day.
- Only route to `needs input` for THIS pattern when TWO OR MORE live tasks with matching
  content genuinely disagree about which is canonical (863's case). A single surviving live
  task with a dead forward-link is not a conflict — it's a resolved state; refine it normally.
- Worth encoding as a dispatch-prompt shortcut (`BuildBacklogTaskPrompt` in
  `jengo-agi/Services/AgentCoordinator.cs`) alongside the existing "already-shipped"/"external
  self-report"/"test artifact" shortcuts, since this is now a same-day recurring class (863,
  the 869er3chc/869er3d84 pair, and this one — three occurrences in one day).
