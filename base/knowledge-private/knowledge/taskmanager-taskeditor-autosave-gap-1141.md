---
title: TaskEditor.tsx has no debounce/autosave/beforeunload precedent anywhere in taskmanager, and onClose has two non-unload entry points
source: JengoWork task 1141 refinement (board 1), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, frontend, autosave, refinement, taskeditor]
relevance_to_jengo: gives the exact shape of the manual-save gap and the (zero) existing
  autosave/leave-warning precedent in this repo, for whoever implements task 1141
---

# Task 1141: TaskEditor's six manual-save fields, and the missing autosave/leave-warning precedent

## Core Claim

`C:\projects\taskmanager\frontend\src\TaskEditor.tsx` (490 lines, the fullscreen task detail
view) has a SPLIT persistence model that isn't obvious from the UI alone: Project/Swimlane
(`changeBoard`/`changeLane`), Assignees (`toggleAssignee`), and Attachments/Comments already
call their API immediately on change — only Title, Description, Priority, Due date, Value, and
Effort are gated behind one manual "Save" button (`save()`, ~line 147, one PUT via
`api.updateItem(item.id, {title, description, priority, value, effort, dueDateUtc})`, ~line 475).
A ticket asking to "auto-save task details" is scoped to just these six fields — the rest of the
screen needs no change.

Grepping the whole `frontend/src` tree for `debounce`, `autosave`, `beforeunload`, and `isDirty`
returns zero hits anywhere — there is no existing debounce/autosave/leave-warning pattern in this
codebase to reuse; any such feature has to be built from scratch. No toast/snackbar component
exists either; `ConnectionBanner.tsx` (a persistent top banner driven by a subscribable status)
is the closest existing shape to model a Saving/Saved/Save-failed indicator on.

`onClose` (prop, ~line 49) is not just a page-navigation event — it's called directly by the
in-app "Close" button (~line 270) AND by Previous/Next task navigation (`onSelect`, which changes
`activeId` within the same SPA session, no real browser navigation). A "warn before leaving
mid-save" feature that only wires `window.onbeforeunload` misses both of these — they need their
own guard.

## Related surface, deliberately out of scope

`BatchReview.tsx` is a separate, independent "view one task" surface with its own save flow
(plainer: `<textarea>` description, no attachments panel). Task 1135 (refined, not yet built)
plans to unify `TaskEditor`/`BatchReview` into one shared component — see
`taskmanager-1135-consolidation-ticket-fixes-parity-gap-structurally.md`. Until 1135 ships, an
autosave feature built only into `TaskEditor.tsx` correctly does NOT reach `BatchReview.tsx` —
that's expected, not a gap to also fix under this ticket.

## Connections to Existing Knowledge

- `taskmanager-1135-consolidation-ticket-fixes-parity-gap-structurally.md`
- `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` (confirms this
  ticket, despite living on JengoWork board 1 "Jengo AGI", is a pure taskmanager UI ask — an
  Explore pass against jengo-agi's own frontend, a single-file Vue SPA ops dashboard, correctly
  found no task-detail-editing UI at all)

## Outcome (refinement, this session)

Refined with Problem/Solution/Done-when/How-to-test/How-to-review/Technical notes scoping the
fix to `TaskEditor.tsx`'s six manual-save fields, naming both leave-vectors (in-app close/nav and
real tab close/reload) in Done-when, and excluding `BatchReview.tsx` explicitly. Moved to
`refined`.
