# TaskManager 5981: the "501" next to a board name is the board-title count badge (code map + triage)

Task 5981 (prioritize backlog -> scored V3 / E2 / U2, intent confidence 82, hopped on to schedule backlog on 2026-10-20).
the owner, live meeting A8NAKO (07:25): "Why does this say 501? Oh, it's number of tasks." He had just moved the Jengo Work (Task Manager) board into the Jengo Work project; the sibling "Jengo Work Epics" board sits right under it.

## Where the number comes from (<github-org>/taskmanager, origin/develop 73fd6199, frontend/src)
- `BoardView.tsx:1032`: `<h1 className="board-title">{board.name} <span className="board-task-count" title={t('boardView.totalTasksTitle')}>{items.length}</span></h1>`. A bare count in the board page title; the only explanation is the hover `title` ("Total tasks on this board", en.ts:888 / nl.ts:886). CSS: `App.css:1952`, 14px, secondary colour. No test references `board-task-count`.
- Live check: `/api/tasks/counts` sums to 504 for board 3 (Jengo Work (Task Manager)), matching the 501 seen about an hour earlier. Board 96 "Jengo Work Epics" has no count rows at all, so the ticket's "next to Jengo Work Epics" is the neighbouring row / title, not that board's own count. The ticket's surface is the board title either way.
- Other bare numbers of the same kind, NOT the one in the ticket (mention them, do not silently fold in): `TaskFilterBar.tsx:40/109` `.filter-count-badge` (per-project and per-lane counts in the filter popover, `App.css:1207`), and `AppSidebar.tsx:661` folder rows show `childCount` (boards + subfolders + links, NOT tasks) as a bare number - the least honest of the three because it is not even a task count.

## Triage reasoning
- E2: one JSX line (`t('boardView.taskCount', { count })` with `_one`/`_other`, like `epics.work.taskCount`), two locale strings (en + nl), one small test. Frontend only.
- V3 / U2: polish of a confusing label the owner tripped over; nothing depends on it, no deadline.
- IC82 (above the 80 hold threshold): surface proven by data + transcript; residual doubt = whether the filter bar and sidebar folder count are in scope, and the exact wording. The ticket lists three options (tooltip, labelled badge, hover-only); a visible "501 tasks" keeps the existing tooltip and satisfies the second.

## Mechanics seen again
- Dispatch prompt was the generic TODO template while live status was `prioritize backlog`; the lane description wins (see [[taskmanager-5975-board-move-to-project-menu-missing-server-supports-it-project-half-is-sibling-5972-triaged-v5-e3-u3-ic75-no-hold]] and [[taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944]]).
- `PUT status=prioritized` is a 400 ("does not exist on this list"; nothing is written). The lane is `prioritize ready`, and the response already shows `schedule backlog` (ready lane hops on). I sent scores + status in one PUT and all four scores echoed back non-null.
- The meeting transcript (`get_transcript` on the live code) resolved which screen a ticket meant when the ticket text and the code disagreed; `search_transcript` only covers ended meetings and returned nothing for a live one.
