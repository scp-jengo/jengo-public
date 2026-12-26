# TaskManager 6006: "task detail shows stale/cached content" is a no-refresh gap, not a cache (code map + triage)

Task 6006 (prioritize backlog -> scored V5 / E3 / U3, intent confidence 60, PUT `prioritize ready` hopped on to schedule backlog on 2026-10-20, comment 30299).
Source: live meeting A8NAKO 08:05, the owner reading a task's comments: "...rechecked why is here again the automatic fire retry displayed the old fields to do. Ah, so this was a problem in the program..." The meeting bot turned that into a ticket whose "likely cause" is a cache. There is none.

## What the code does (<github-org>/taskmanager origin/develop 28aa8a2a, frontend/src/TaskDetailPanel.tsx)
- No query/cache layer in the frontend (no react-query/SWR; the only module cache is the user list in MarkdownEditor). No SignalR/SSE/WebSocket either.
- The panel loads the task on open and on `detailRefresh`, which is bumped only after a local board move. By design it never repopulates editable fields after a save (a slow PUT must not clobber what the user is typing).
- Task 5418 poll (`LANE_CHECK_MS` 15 s + focus/visibility) patches ONLY lane-owned fields: swimlane, transitions, executionMode, handler banner, advance hold. Scores, effort, description, assignees are not re-read.
- Comments/attachments/activity refetch on `itemId` or `sideRefresh` (local actions) only; nothing polls them.
- So a change made by an agent or colleague while the panel is open (scores, effort, description, a new comment) stays invisible until a page reload. Same no-refresh family as the board lane-move ticket (6014) and 5970.

## Second reading (why IC is only 60)
The 08:05 remark may instead be about the fire-retry dispatch header: `TransitionEventService.RetryAsync` rebuilds the contract with the task as it is now but takes From/To lane from the OLD log row and sets MovedBy = "Automatic fire retry (task 5524)", so the header names stale lanes and the wrong mover (see the 5447 note: the real mover was a human). That is task 5974 (stale fire replay, refined V5/E5/U5/IC70). I scored the literal ticket text and named 5974 as the duplicate candidate in the comment.

## Sizing
- E3: guarded refresh in one component (patch fields the user has not touched, or a "this task changed - reload" banner when the server updated-stamp moved; refetch comments/activity) + tests.
- V5: people approve/decide from the numbers on this panel. U3: the lane badge already self-corrects, so weeks not days.

## Mechanics
- Dispatch arrived in the generic TODO template while live status was `prioritize backlog`; lane text wins. `PUT status=prioritize ready` (not "prioritized", which 400s with an empty body) and the response already showed `schedule backlog`. No hold at IC60 in this run; scores PUT in a separate call before the status move all echoed back non-null.
- Board title scan first found 6014 (sibling symptom) and 5974 (retry replay); transcript read second, code third: ~15 calls.
- Related: [[taskmanager-5981-board-title-task-count-badge-is-bare-number-hover-title-only-v3-e2-u2-ic82]].
