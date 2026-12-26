---
title: A task's own "assigned to an interactive Jengo session, don't pick up via pipeline" marker is superseded once a human explicitly asks for the remaining work
source: JengoWork task 1333 (TaskManager board 3, "Mobiel-optimalisatie JengoWork")
type: pattern
date_integrated: 2026-09-05
tags: [jengowork, orchestration, todo-dispatch, human-override, status-gate]
relevance_to_jengo: This is a variant of the existing AUTO-BLOCKED HUMAN-OVERRIDE EXCEPTION pattern (BuildTodoTaskPrompt Step 0), but the marker here is self-authored prose in the task description rather than a watchdog's "[AUTO-BLOCKED]" tag, so the exact matching logic in that exception doesn't literally fire on it — worth naming explicitly so a future dispatch doesn't stall on a stale hand-off note.
---

# Self-authored "don't pick up via pipeline" note is not permanent

## Core Claims

1. Task 1333's own description carried the line "**In uitvoering door Jengo (interactieve
   sessie) — NIET oppakken via de pipeline (toegewezen aan Jengo).**" — written by an
   interactive Jengo session that was actively working the task directly with the owner, as a
   signal to stop the autonomous TODO-dispatch pipeline from double-working it.
2. A later autonomous TODO dispatch (comment 4222) correctly honored this marker, verified
   the code state live, found one small unfixed gap (a touch-target CSS rule), and set
   status to `blocked` rather than fixing it itself — reasoning that "the interactive session
   is likely still mid-flow."
3. the owner later posted directly on the ticket: "can you solve that remaining css issue"
   (comment 4454) — an explicit, unambiguous request for exactly the gap the blocked-status
   comment had named. The task's status was reset to `todo` (by the owner or an adjacent
   process) after that comment, and the NEXT TODO dispatch picked it up.
4. The marker text itself never changed (the description still reads "NIET oppakken via de
   pipeline" verbatim) — what changed was a later, chronologically-newer HUMAN comment
   directly asking for the specific remaining piece of work. The correct read is: the
   marker's *purpose* (avoid duplicating the interactive session's live work) was satisfied
   the moment a human confirmed that session was done and something concrete remained
   undone — the marker's literal text staying in the description is a stale artifact, not a
   standing instruction to keep refusing.
5. This is structurally identical to the existing AUTO-BLOCKED HUMAN-OVERRIDE EXCEPTION
   (BuildTodoTaskPrompt Step 0: "if a comment from a HUMAN posted AFTER the [AUTO-BLOCKED]
   marker explicitly overrides it... the block is superseded") except the marker here is
   free-text prose embedded in the description at task-creation time, not a watchdog tag
   inserted into a comment — so a dispatch scanning specifically for the literal string
   "[AUTO-BLOCKED]" would not connect the two, even though the underlying reasoning is
   identical.

## Implications for Jengo

- When a task description (not just a comment) contains a self-referential "don't pick
  this up automatically, a human/interactive-session owns it" note, treat it the same way
  STEP -1's marker check treats an explicit human-only marker for the FIRST dispatch that
  sees it (stand down, don't implement) — but on every subsequent dispatch, always check
  whether a comment POSTED AFTER that marker's own timestamp is a human directly asking for
  the remaining work. If so, the override applies exactly like the AUTO-BLOCKED case: proceed
  with the normal implement/PR/review flow on the specifically-named remaining gap, not the
  whole task from scratch (the bulk of the task was already done under the interactive
  session — re-diagnosing it here would waste a full implementation pass rederiving what a
  single prior `blocked`-status comment already answered precisely, file:line and all).
- A stale description marker should not need editing to "release" the task — a dispatch
  should be able to reason past it using the comment timeline alone, same as it already does
  for AUTO-BLOCKED.

## Connections to Existing Knowledge

- `[[taskmanager-touch-target-fix-reintroduces-360px-overflow-1333]]` — the actual CSS fix
  this override unblocked.
- The existing AUTO-BLOCKED HUMAN-OVERRIDE EXCEPTION text in BuildTodoTaskPrompt (Step 0) —
  this doc extends that same reasoning to a self-authored description marker rather than a
  watchdog-inserted comment tag.

## Actionable Takeaways

1. Don't treat a "don't pick this up via the pipeline" marker in a task's own description as
   permanent once real, specific work has already been diagnosed and a human has since asked
   for it by name — re-read the FULL comment timeline (not just the description) before
   deciding whether the marker still applies today.
2. When resuming after such an override, reuse the most recent prior diagnosis's file:line
   findings directly rather than re-running a full from-scratch investigation — the point of
   an interactive session having already done that work is to save the next dispatch from
   redoing it.
