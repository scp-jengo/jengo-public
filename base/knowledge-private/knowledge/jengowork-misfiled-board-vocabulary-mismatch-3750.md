---
name: jengowork-misfiled-board-vocabulary-mismatch-3750
description: A JengoWork task's auto-assembled "KNOWN PROJECT CONTEXT" board->repo mapping can be wrong when the ticket was filed on the wrong board; the description's own UI vocabulary is a stronger signal than the board mapping.
---

# JengoWork task filed on the wrong board - trust description vocabulary over the board->repo header

Task 3750 was dispatched under JengoWork board 42 ("Maa Ride (a client)"), with the
session's own auto-assembled "KNOWN PROJECT CONTEXT" header pointing at
`C:\projects\a client-ride`. The task's actual content ("the all tasks screen where i
can see all the tasks and filter per board per lange and human/ai action and then
open them in batch review mode") does not describe a ride-hailing app feature at
all - it describes TaskManager's own UI (the internal tool used to manage all these
boards): a Tasks view with board/swimlane/handling filters and a Batch Review mode.
This vocabulary is specific enough to TaskManager (confirmed via `grep` - zero
matches for "batch review"/"all tasks"/"human/ai" anywhere in a client-ride) that it
overrides the board-derived project context.

Root cause confirmed via git history: TaskManager's PR #100 ("Jengo Work UX
overhaul", commit 6df196b, merged 2026-09-14 to both `develop` and `main`) replaced
`frontend/src/Sidebar.tsx` (had a one-click "All tasks" button) with
`frontend/src/AppSidebar.tsx`, and the new nav list never got an equivalent entry -
`AppSidebar.tsx` has zero calls to `onSelectView('tasks')`. The screen itself
(`TasksView.tsx`, `BatchReview.tsx`, wired at `App.tsx:442,445`) was never removed,
only its one-click sidebar entry point; the profile-dropdown "My Work" item and the
command-search overlay still reach it.

**How to apply:** before trusting a session's auto-assembled project-context header
(board -> repo mapping), read the ticket's own description for vocabulary specific
to a DIFFERENT known project (a named screen, a named feature, terms that don't fit
the mapped repo's domain at all). If it clearly belongs elsewhere, investigate the
actual target repo instead of the mapped one - do not let the header override plain
content. There is no established JengoWork mechanism to move a task between
boards/lists (no documented endpoint, not covered by the refinement skill) - the
safe resolution is to refine the ticket in place on its original (wrong) board, but
put the correct repo/board name explicitly in the Technical notes section AND in a
comment, so a future TODO-dispatch session (which will get the same misleading
auto-assembled header) has a clear, hard-to-miss correction to follow instead of
re-discovering the mismatch from scratch.
