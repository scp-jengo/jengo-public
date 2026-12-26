# TaskManager 5984: task detail scrolls back while reading comments (triaged V21 / E8 / U8 / IC80)

Prioritize-phase run, 2026-10-20. No code written. Task sat in `prioritize backlog` although the dispatch prompt was the TODO template; followed the lane description (score + rationale + move). Exit lane name is `prioritize ready` (see taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md); the server hopped it on to `schedule backlog`, no hold.

## Symptom
the owner, meeting A8NAKO: scrolling down in the task detail view snaps back, the end of the comment thread is unreachable. A second comment (arrived DURING this session, so re-fetch comments right before posting) adds: too many comments, consider pagination / collapse older / jump to latest. Scored as bug fix only; the UX ideas are a separate feature.

## What the code says (origin/develop 73fd6199, frontend/src/TaskDetailPanel.tsx)
Not confirmed in a browser. Two suspects, nothing periodic found that remounts the panel:
1. `useEffect(() => { commentListRef.current.scrollTop = scrollHeight }, [comments, activityTab])` (~line 609). Runs on every new `comments` array identity (every `sideRefresh`, i.e. after each autosave/refetch). `.comment-list` is its own 220px scroller (`max-height:220px; overflow-y:auto`, App.css ~1571) nested in the host scroller (`.task-editor-detail` / `.batch-body` / slide-over body), so two scrollers fight.
2. The 96px `.pinned-comment` is mounted/unmounted inside the in-flow sticky `.task-detail-bottom-bar` from an IntersectionObserver result (`setNewestInList`, ~line 637). Showing/hiding it changes the host's scroll extent while the user is scrolling; near the bottom this can clamp scrollTop and flip the observer again.
Ruled out by reading: the 15s lane check (`LANE_CHECK_MS`) only calls `setDetail` when the lane/board changed; the presence heartbeat sets no state; no board-level polling or SignalR/EventSource in frontend/src; `key={itemId}` host remounts only on task switch.
Hosts: board editor `TaskEditor.tsx` (the URL the owner uses, /board/<id>/task/<id>), `TaskSlideOver.tsx`, `BatchReview.tsx`. Below the small-screen breakpoint the list is no longer a scroller (App.css ~6336), so check desktop width first.

## For the implementer
Reproduce first with Playwright on a task with 30+ comments at desktop width (scroll the host with the wheel, watch scrollTop over a 30s window, also toggle an autosave). Existing tests only cover the observer wiring and `revealNewestComment` (TaskDetailPanel.test.tsx ~1179-1280), none assert scroll position stability, so add one.

## Scores and reasoning
V21 (daily owner-facing review surface), E8 (hours: repro + small fix + test), U8 (within days: newest comment stays readable via the pinned copy), IC80 (symptom clear, trigger and host screen unknown).
