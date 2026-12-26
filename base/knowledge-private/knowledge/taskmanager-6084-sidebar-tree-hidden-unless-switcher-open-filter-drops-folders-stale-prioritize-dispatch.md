# TaskManager 6084 - sidebar "boards disappear when typing": the cause is a 4104 design choice plus the filter

Date: 2026-10-21 (dispatch 2026-10-20 23:00 UTC). Board 3, meeting-sourced (Q55ZGI, file id `meeting-Q55ZGI-2026-10-20.md`).

## What the owner saw (transcript 16:21)
"I don't see the folders anymore ... a lot of boards are now just completely missing ... if I type it like this, now they are gone ... I can't even minimize ... only now I can see everything."

## Root cause on develop (frontend/src/AppSidebar.tsx)
- The whole boards/folders/projects tree is wrapped in `{switcherOpen && (...)}` (about line 1428). Task 4104 asked for "Boards section hidden while the switcher is closed", so a closed switcher shows no boards at all.
- With text typed, `BoardTree` keeps only boards whose NAME contains the text (`filteredBoards`, line 383), drops folders with no matching descendant board (`folderHasMatch`, lines 387 and 481), never matches folder names, and disables folder/project collapse (`onClick={() => !isFiltering && toggleFolder(f.id)}`, line 678, and the same in `ProjectsTree`, line 951). Root project rows stay, so a project can show empty.
- Fix shape (frontend only, effort about 3): draw the tree always, match folder names and keep the parents of every match, allow collapse while filtering, update the 4104 and `AppSidebar.test.tsx` expectations. It reverses a done acceptance item, so refinement should state that explicitly.

## Scope trap
The ticket's "Related: put the Jengo Work board in the right folder" is the move feature already tracked by the two refinement-backlog tickets "Fix: cannot move project to folder or board into project via sidebar" and "Board sidebar: enable moving a project into a folder via drag or UI". Keep it out of this ticket. A title scan of all 640 board-3 tasks (`GET /api/v2/list/3/task?include_closed=true&page=0..`) found no ticket for the typing/collapse part.

## Stale prioritize dispatch (second case after 5972, same night as 6044)
- Activity (`GET /api/items/6084/activity`): the ChatGPT connector, as the owner, set V8/E3/IC90 at draft, moved prioritize backlog -> prioritize ready -> schedule ready within 90 seconds. My dispatch (moved by "Ready lane auto-advance" at 23:00:26) was already behind; the first v2 GET showed `prioritize backlog`, the second (about 90 s later) `refinement backlog`.
- `GET /api/items/6084/handler-runs` showed run 220 (refinement) `failed`, attempt 2/3, `executor answered HTTP 503 ... already_running`: the live prioritize session holds the task slot, so the next lane cannot start until it exits. Finish fast, do not poll.
- Choice made: one findings comment (id 31010, TL;DR first, independent estimate V8/E3/U5/IC72 stated as an opinion), NO score or status write. 6044 instead sent an IC-only PUT (echoed, status untouched); both are defensible, but a lower IC on a task already in the next lane can set an advance hold (see 5972), so the comment-only route is the safer default when the human seeded the numbers.

Related: [[taskmanager-6044-a team member-ride-app-ticket-prefilled-scores-chain-advance-next-step-not-in-transcript-ic55]], [[taskmanager-5972-move-project-to-folder-stale-prioritize-dispatch-nested-projects-new-concept-comment-only]], [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]].
